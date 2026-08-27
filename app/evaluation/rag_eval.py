import time
from typing import Dict, Any, List
from app.rag.answer_generator import LegalAnswerGenerator
from app.retrieval.hybrid import HybridRetriever
from app.retrieval.reranker import LegalCrossEncoderReranker
from app.evaluation.dataset import BENCHMARK_DATASET

class RAGEvaluator:
    """Evaluates full end-to-end RAG system quality, faithfulness, and latency."""
    def __init__(
        self,
        hybrid_retriever: HybridRetriever,
        reranker: LegalCrossEncoderReranker,
        answer_generator: LegalAnswerGenerator
    ):
        self.hybrid = hybrid_retriever
        self.reranker = reranker
        self.generator = answer_generator

    def benchmark_latency_and_faithfulness(self, sample_size: int = 10) -> Dict[str, Any]:
        items = BENCHMARK_DATASET[:sample_size]
        
        latencies_bm25 = []
        latencies_dense = []
        latencies_rerank = []
        latencies_llm = []
        latencies_total = []
        
        citations_found = 0
        disclaimers_present = 0
        grounded_answers = 0
        
        for item in items:
            q = item["question"]
            start_total = time.perf_counter()
            
            # Hybrid search
            h_res = self.hybrid.search(q, top_k=20)
            latencies_bm25.append(h_res["metrics"]["bm25_latency_ms"])
            latencies_dense.append(h_res["metrics"]["dense_latency_ms"])
            
            # Rerank
            r_res = self.reranker.rerank(q, h_res["candidates"], top_k=5)
            latencies_rerank.append(r_res["reranking_latency_ms"])
            
            # Generate
            ans_res = self.generator.generate_answer(q, r_res["reranked_candidates"])
            latencies_llm.append(ans_res["llm_latency_ms"])
            
            tot_ms = (time.perf_counter() - start_total) * 1000.0
            latencies_total.append(tot_ms)
            
            ans_text = ans_res["answer"]
            if ans_res["citations"]:
                citations_found += 1
            if "Disclaimer" in ans_text or "professional legal advice" in ans_text:
                disclaimers_present += 1
            if ans_res["status"] == "success":
                grounded_answers += 1
                
        n = len(items)
        return {
            "sample_size": n,
            "faithfulness_score": round(grounded_answers / n, 4),
            "citation_coverage": round(citations_found / n, 4),
            "disclaimer_compliance": round(disclaimers_present / n, 4),
            "avg_latency_breakdown_ms": {
                "bm25_ms": round(sum(latencies_bm25) / n, 2),
                "dense_ms": round(sum(latencies_dense) / n, 2),
                "reranker_ms": round(sum(latencies_rerank) / n, 2),
                "llm_ms": round(sum(latencies_llm) / n, 2),
                "total_e2e_ms": round(sum(latencies_total) / n, 2)
            }
        }
