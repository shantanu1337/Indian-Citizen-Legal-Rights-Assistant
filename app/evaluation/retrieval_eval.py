import math
from typing import List, Dict, Any, Optional
from app.retrieval.bm25 import BM25Retriever
from app.retrieval.dense import DenseRetriever
from app.retrieval.hybrid import HybridRetriever
from app.retrieval.reranker import LegalCrossEncoderReranker
from app.evaluation.dataset import BENCHMARK_DATASET

class RetrievalEvaluator:
    """
    Computes rigorous information retrieval metrics:
    - Recall@K
    - Precision@K
    - Mean Reciprocal Rank (MRR)
    - Hit Rate
    - Normalized Discounted Cumulative Gain (nDCG@K)
    """
    def __init__(
        self,
        bm25: Optional[BM25Retriever] = None,
        dense: Optional[DenseRetriever] = None,
        hybrid: Optional[HybridRetriever] = None,
        reranker: Optional[LegalCrossEncoderReranker] = None
    ):
        self.bm25 = bm25 or BM25Retriever()
        self.dense = dense or DenseRetriever()
        self.hybrid = hybrid or HybridRetriever(self.bm25, self.dense)
        self.reranker = reranker or LegalCrossEncoderReranker()

    @staticmethod
    def calculate_metrics(results: List[Dict[str, Any]], expected_sections: List[str], k: int = 5) -> Dict[str, float]:
        top_k = results[:k]
        retrieved_sections = [
            str(item.get("document", item).get("section_number", "")).upper().strip()
            for item in top_k
        ]
        expected_set = set(str(s).upper().strip() for s in expected_sections)
        
        # Hit Rate @ K
        hits = [sec for sec in retrieved_sections if sec in expected_set]
        hit_rate = 1.0 if len(hits) > 0 else 0.0
        
        # Recall @ K
        recall = len(set(hits)) / len(expected_set) if expected_set else 0.0
        
        # Precision @ K
        precision = len(hits) / k if k > 0 else 0.0
        
        # MRR (Mean Reciprocal Rank)
        rr = 0.0
        for rank_idx, sec in enumerate(retrieved_sections):
            if sec in expected_set:
                rr = 1.0 / (rank_idx + 1)
                break
                
        # nDCG @ K
        dcg = 0.0
        for rank_idx, sec in enumerate(retrieved_sections):
            rel = 1.0 if sec in expected_set else 0.0
            dcg += (2**rel - 1) / math.log2(rank_idx + 2)
            
        # Ideal DCG
        idcg = 0.0
        for rank_idx in range(min(k, len(expected_set))):
            idcg += (2**1.0 - 1) / math.log2(rank_idx + 2)
        ndcg = (dcg / idcg) if idcg > 0 else 0.0
        
        return {
            "hit_rate": hit_rate,
            "recall": recall,
            "precision": precision,
            "mrr": rr,
            "ndcg": ndcg
        }

    def evaluate_pipeline(self, mode: str = "hybrid_rerank", k: int = 5) -> Dict[str, Any]:
        """
        Evaluates a specified pipeline mode across benchmark dataset:
        Modes: 'dense_only', 'bm25_only', 'hybrid', 'hybrid_rerank'
        """
        all_metrics = []
        total_queries = len(BENCHMARK_DATASET)
        
        for item in BENCHMARK_DATASET:
            q = item["question"]
            expected = item["expected_sections"]
            
            if mode == "dense_only":
                res = self.dense.search(q, top_k=k)
            elif mode == "bm25_only":
                res = self.bm25.search(q, top_k=k)
            elif mode == "hybrid":
                search_res = self.hybrid.search(q, top_k=k)
                res = search_res["candidates"]
            elif mode == "hybrid_rerank":
                search_res = self.hybrid.search(q, top_k=20)
                reranked_res = self.reranker.rerank(q, search_res["candidates"], top_k=k)
                res = reranked_res["reranked_candidates"]
            else:
                res = []
                
            m = self.calculate_metrics(res, expected, k=k)
            all_metrics.append(m)
            
        avg_hit_rate = sum(m["hit_rate"] for m in all_metrics) / total_queries
        avg_recall = sum(m["recall"] for m in all_metrics) / total_queries
        avg_precision = sum(m["precision"] for m in all_metrics) / total_queries
        avg_mrr = sum(m["mrr"] for m in all_metrics) / total_queries
        avg_ndcg = sum(m["ndcg"] for m in all_metrics) / total_queries
        
        return {
            "mode": mode,
            "k": k,
            "total_queries": total_queries,
            "recall_at_k": round(avg_recall, 4),
            "precision_at_k": round(avg_precision, 4),
            "hit_rate_at_k": round(avg_hit_rate, 4),
            "mrr": round(avg_mrr, 4),
            "ndcg_at_k": round(avg_ndcg, 4)
        }

    def run_all_baselines(self, k: int = 5) -> Dict[str, Any]:
        """Runs comparative benchmark across all architectural stages."""
        modes = ["dense_only", "bm25_only", "hybrid", "hybrid_rerank"]
        results = {}
        for m in modes:
            results[m] = self.evaluate_pipeline(mode=m, k=k)
        return results
