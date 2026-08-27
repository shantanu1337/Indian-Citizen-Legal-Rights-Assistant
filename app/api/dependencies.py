from typing import Generator
from sqlalchemy.orm import Session
from app.database.connection import SessionLocal, get_db
from app.database.repository import LegalRepository
from app.retrieval.bm25 import BM25Retriever
from app.retrieval.dense import DenseRetriever
from app.retrieval.hybrid import HybridRetriever
from app.retrieval.reranker import LegalCrossEncoderReranker
from app.rag.answer_generator import LegalAnswerGenerator
from app.safety.pii import PIIGuard
from app.safety.prompt_injection import PromptInjectionGuard

# Singletons for memory efficiency
_bm25 = None
_dense = None
_hybrid = None
_reranker = None
_generator = None
_pii_guard = None
_injection_guard = None

def get_pii_guard() -> PIIGuard:
    global _pii_guard
    if _pii_guard is None:
        _pii_guard = PIIGuard()
    return _pii_guard

def get_injection_guard() -> PromptInjectionGuard:
    global _injection_guard
    if _injection_guard is None:
        _injection_guard = PromptInjectionGuard()
    return _injection_guard

def get_retrieval_system(db: Session = None):
    global _bm25, _dense, _hybrid, _reranker
    if _hybrid is None:
        _bm25 = BM25Retriever()
        _dense = DenseRetriever()
        
        # Load or initialize from DB
        session = db or SessionLocal()
        try:
            repo = LegalRepository(session)
            sections = repo.get_all_sections()
            docs = [
                {
                    "id": s.id,
                    "act_id": s.act_id,
                    "act_title": s.act.title if s.act else "Indian Law",
                    "section_number": s.section_number,
                    "section_title": s.section_title,
                    "section_text": s.section_text,
                    "chapter": s.chapter,
                    "chapter_title": s.chapter_title,
                    "source_url": s.source_url or "https://www.indiacode.nic.in",
                    "penalties_summary": s.penalties_summary
                }
                for s in sections
            ]
            _bm25.fit(docs)
            _dense.fit(docs)
            _hybrid = HybridRetriever(_bm25, _dense)
            _reranker = LegalCrossEncoderReranker()
        finally:
            if db is None:
                session.close()
                
    return _hybrid, _reranker

def get_answer_generator() -> LegalAnswerGenerator:
    global _generator
    if _generator is None:
        _generator = LegalAnswerGenerator()
    return _generator
