import time
from typing import List, Dict, Any, Optional
from app.config.settings import settings
from app.retrieval.bm25 import BM25Retriever
from app.retrieval.dense import DenseRetriever

class HybridRetriever:
    """
    Hybrid Search combining normalized BM25 keyword scores and Dense semantic similarity scores:
    hybrid_score = (BM25_WEIGHT * norm_bm25) + (DENSE_WEIGHT * norm_dense)
    """
    def __init__(
        self,
        bm25_retriever: Optional[BM25Retriever] = None,
        dense_retriever: Optional[DenseRetriever] = None,
        bm25_weight: Optional[float] = None,
        dense_weight: Optional[float] = None
    ):
        self.bm25 = bm25_retriever or BM25Retriever()
        self.dense = dense_retriever or DenseRetriever()
        self.bm25_weight = bm25_weight if bm25_weight is not None else settings.BM25_WEIGHT
        self.dense_weight = dense_weight if dense_weight is not None else settings.DENSE_WEIGHT

    def fit(self, documents: List[Dict[str, Any]]):
        self.bm25.fit(documents)
        self.dense.fit(documents)

    @staticmethod
    def _normalize_scores(candidates: List[Dict[str, Any]], score_key: str) -> Dict[int, float]:
        if not candidates:
            return {}
        scores = [c[score_key] for c in candidates]
        min_s = min(scores)
        max_s = max(scores)
        
        normalized = {}
        for c in candidates:
            doc_id = c["document"]["id"]
            if max_s == min_s:
                normalized[doc_id] = 1.0 if max_s > 0 else 0.0
            else:
                normalized[doc_id] = (c[score_key] - min_s) / (max_s - min_s)
        return normalized

    def search(
        self,
        query: str,
        top_k: int = 10,
        filter_act_id: Optional[int] = None,
        bm25_top_k: Optional[int] = None,
        dense_top_k: Optional[int] = None
    ) -> Dict[str, Any]:
        start_time = time.perf_counter()
        
        b_k = bm25_top_k or settings.BM25_TOP_K
        d_k = dense_top_k or settings.DENSE_TOP_K
        
        # 1. Run BM25 search
        t0 = time.perf_counter()
        bm25_results = self.bm25.search(query, top_k=b_k, filter_act_id=filter_act_id)
        bm25_latency_ms = (time.perf_counter() - t0) * 1000.0
        
        # 2. Run Dense search
        t1 = time.perf_counter()
        dense_results = self.dense.search(query, top_k=d_k, filter_act_id=filter_act_id)
        dense_latency_ms = (time.perf_counter() - t1) * 1000.0
        
        # 3. Min-Max Normalization
        norm_bm25 = self._normalize_scores(bm25_results, "bm25_score")
        norm_dense = self._normalize_scores(dense_results, "dense_score")
        
        # Map all documents by ID
        doc_map = {}
        for res in bm25_results:
            doc_map[res["document"]["id"]] = res["document"]
        for res in dense_results:
            doc_map[res["document"]["id"]] = res["document"]
            
        # 4. Fuse scores
        fused = []
        for doc_id, doc in doc_map.items():
            b_score = norm_bm25.get(doc_id, 0.0)
            d_score = norm_dense.get(doc_id, 0.0)
            
            hybrid_score = (self.bm25_weight * b_score) + (self.dense_weight * d_score)
            fused.append({
                "document": doc,
                "hybrid_score": float(hybrid_score),
                "norm_bm25_score": float(b_score),
                "norm_dense_score": float(d_score)
            })
            
        fused.sort(key=lambda x: x["hybrid_score"], reverse=True)
        top_candidates = fused[:top_k]
        
        total_latency_ms = (time.perf_counter() - start_time) * 1000.0
        
        return {
            "candidates": top_candidates,
            "metrics": {
                "bm25_candidates_count": len(bm25_results),
                "dense_candidates_count": len(dense_results),
                "hybrid_candidates_count": len(top_candidates),
                "bm25_latency_ms": round(bm25_latency_ms, 2),
                "dense_latency_ms": round(dense_latency_ms, 2),
                "total_hybrid_latency_ms": round(total_latency_ms, 2)
            }
        }
