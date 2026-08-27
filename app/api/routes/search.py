from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from app.database.connection import get_db
from app.api.dependencies import get_retrieval_system

router = APIRouter(prefix="/search", tags=["Legal Search"])

class SearchRequest(BaseModel):
    query: str = Field(..., example="Section 185 drunken driving penalties")
    mode: str = Field("hybrid", example="hybrid", description="Options: 'hybrid', 'bm25', 'dense'")
    top_k: int = Field(5, ge=1, le=50)
    act_id: Optional[int] = None

@router.post("")
def search_provisions(req: SearchRequest, db: Session = Depends(get_db)):
    hybrid, reranker = get_retrieval_system(db)
    
    if req.mode == "bm25":
        results = hybrid.bm25.search(req.query, top_k=req.top_k, filter_act_id=req.act_id)
        return {"query": req.query, "mode": "bm25", "results": results}
    elif req.mode == "dense":
        results = hybrid.dense.search(req.query, top_k=req.top_k, filter_act_id=req.act_id)
        return {"query": req.query, "mode": "dense", "results": results}
    else:
        search_res = hybrid.search(req.query, top_k=req.top_k * 2, filter_act_id=req.act_id)
        rerank_res = reranker.rerank(req.query, search_res["candidates"], top_k=req.top_k)
        return {
            "query": req.query,
            "mode": "hybrid_rerank",
            "results": rerank_res["reranked_candidates"],
            "metrics": {
                **search_res["metrics"],
                "reranking_latency_ms": rerank_res["reranking_latency_ms"]
            }
        }
