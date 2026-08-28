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

router = APIRouter(prefix="/query", tags=["RAG Assistant"])
query_rewriter = LegalQueryRewriter()

class QueryRequest(BaseModel):
    question: Optional[str] = Field(None, description="Citizen question regarding Indian law")
    query: Optional[str] = Field(None, description="Alternative field for citizen query")
    top_k: int = Field(5, ge=1, le=20)
    act_id: Optional[int] = None
    mode: Optional[str] = Field("hybrid", description="Search mode: hybrid, bm25, or dense")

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
    
    pii_guard = get_pii_guard()
    injection_guard = get_injection_guard()
    hybrid, reranker = get_retrieval_system(db)
    generator = get_answer_generator()
    
    # 1. Prompt Injection Safety Check
    is_safe, injection_reason = injection_guard.check_query(raw_text)
    if not is_safe:
        raise HTTPException(status_code=400, detail=injection_reason)
        
    # 2. PII Detection & Redaction
    sanitized_query, pii_info = pii_guard.sanitize(raw_text)
    
    # 3. Query Understanding & Expansion (Phase 6 Advanced RAG)
    retrieval_query = query_rewriter.rewrite(sanitized_query)
    
    # 4. Hybrid Retrieval (Top 20 candidates)
    search_res = hybrid.search(retrieval_query, top_k=20, filter_act_id=req.act_id)
    
    # 5. Cross-Encoder Re-ranking (Top 5)
    rerank_res = reranker.rerank(sanitized_query, search_res["candidates"], top_k=req.top_k)
    
    # 6. Grounded RAG Answer Generation
    answer_res = generator.generate_answer(sanitized_query, rerank_res["reranked_candidates"])
    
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
        question=req.question,
        sanitized_question=sanitized_query,
        answer=answer_res["answer"],
        citations=[CitationItem(**c) for c in answer_res["citations"]],
        confidence_score=answer_res["confidence_score"],
        status=answer_res["status"],
        safety_audit=pii_info,
        latency_breakdown_ms=latency_breakdown
    )
