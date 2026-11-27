import time
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

from app.database.connection import get_db
from app.retrieval.query_rewriter import LegalQueryRewriter
from app.api.dependencies import (
    get_retrieval_system,
    get_answer_generator,
    get_pii_guard,
    get_injection_guard
)
from app.translation.translator import (
    detect_language,
    translate_to_english,
    translate_from_english,
    SUPPORTED_LANGUAGES,
)

router = APIRouter(prefix="/query", tags=["RAG Assistant"])
query_rewriter = LegalQueryRewriter()

class QueryRequest(BaseModel):
    question: Optional[str] = Field(None, description="Citizen question regarding Indian law")
    query: Optional[str] = Field(None, description="Alternative field for citizen query")
    top_k: int = Field(5, ge=1, le=20)
    act_id: Optional[int] = None
    mode: Optional[str] = Field("hybrid", description="Search mode: hybrid, bm25, or dense")
    language: Optional[str] = Field(None, description="Target response language ISO code (default: en)")

class CitationItem(BaseModel):
    citation_tag: str
    act: str
    section: str
    title: str
    chapter: Optional[str] = None
    source_url: str
    score: float

class QueryResponse(BaseModel):
    question: str
    sanitized_question: str
    answer: str
    citations: List[CitationItem]
    confidence_score: float
    status: str
    safety_audit: Dict[str, Any]
    latency_breakdown_ms: Dict[str, float]

@router.post("", response_model=QueryResponse)
def ask_legal_question(req: QueryRequest, db: Session = Depends(get_db)):
    start_total = time.perf_counter()
    
    raw_text = (req.question or req.query or "").strip()
    if not raw_text:
        raise HTTPException(status_code=400, detail="A question or query must be provided.")
    
    # ── Multilingual: determine target language ──────────────────────────
    target_lang = (req.language or "en").strip().lower()
    if target_lang not in SUPPORTED_LANGUAGES:
        target_lang = "en"

    # Detect the actual language of the user's input text
    input_lang = detect_language(raw_text)

    # If dropdown is default English, honour the detected input language
    if target_lang == "en" and input_lang != "en":
        target_lang = input_lang

    # Only translate the query to English if the input text is actually non-English
    english_query = raw_text
    if input_lang not in ("en", "hinglish"):
        english_query = translate_to_english(raw_text, input_lang)
        print(f"[i18n] Translated query ({input_lang} -> en): {english_query[:120]}...")
    print(f"[i18n] req.language={req.language!r}, input_lang={input_lang!r}, target_lang={target_lang!r}")
    
    pii_guard = get_pii_guard()
    injection_guard = get_injection_guard()
    hybrid, reranker = get_retrieval_system(db)
    generator = get_answer_generator()
    
    # 1. Prompt Injection Safety Check (on English version)
    is_safe, injection_reason = injection_guard.check_query(english_query)
    if not is_safe:
        raise HTTPException(status_code=400, detail=injection_reason)
        
    # 2. PII Detection & Redaction
    sanitized_query, pii_info = pii_guard.sanitize(english_query)
    
    # 3. Query Understanding & Expansion (Phase 6 Advanced RAG)
    retrieval_query = query_rewriter.rewrite(sanitized_query)
    
    # 4. Hybrid Retrieval (Top 20 candidates)
    search_res = hybrid.search(retrieval_query, top_k=20, filter_act_id=req.act_id)
    
    # 5. Cross-Encoder Re-ranking (Top 5)
    rerank_res = reranker.rerank(sanitized_query, search_res["candidates"], top_k=req.top_k)
    
    # 6. Grounded RAG Answer Generation (always in English)
    answer_res = generator.generate_answer(sanitized_query, rerank_res["reranked_candidates"])
    
    # ── Multilingual: translate answer to target language ────────────────
    answer_text = answer_res["answer"]
    if target_lang != "en":
        translated_answer = translate_from_english(answer_text, target_lang)
        answer_text = translated_answer
        print(f"[i18n] Translated answer (en → {target_lang}): {answer_text[:120]}...")
    
    total_latency_ms = (time.perf_counter() - start_total) * 1000.0
    
    latency_breakdown = {
        "bm25_latency_ms": search_res["metrics"]["bm25_latency_ms"],
        "dense_latency_ms": search_res["metrics"]["dense_latency_ms"],
        "hybrid_total_ms": search_res["metrics"]["total_hybrid_latency_ms"],
        "reranking_latency_ms": rerank_res["reranking_latency_ms"],
        "rag_generation_latency_ms": answer_res["llm_latency_ms"],
        "total_e2e_latency_ms": round(total_latency_ms, 2)
    }
    
    return QueryResponse(
        question=raw_text,
        sanitized_question=sanitized_query,
        answer=answer_text,
        citations=[CitationItem(**c) for c in answer_res["citations"]],
        confidence_score=answer_res["confidence_score"],
        status=answer_res["status"],
        safety_audit=pii_info,
        latency_breakdown_ms=latency_breakdown
    )
