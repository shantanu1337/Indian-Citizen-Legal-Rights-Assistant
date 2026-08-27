import json
from app.database.connection import get_db, create_tables
from app.database.repository import LegalRepository
from app.retrieval.bm25 import BM25Retriever
from app.retrieval.dense import DenseRetriever
from app.retrieval.hybrid import HybridRetriever
from app.retrieval.reranker import LegalCrossEncoderReranker
from app.rag.answer_generator import LegalAnswerGenerator
from app.evaluation.retrieval_eval import RetrievalEvaluator
from app.evaluation.rag_eval import RAGEvaluator

def main():
    print("=== Running Evaluation & Baseline Comparison ===")
    create_tables()
    db = next(get_db())
    try:
        repo = LegalRepository(db)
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
        
        bm25 = BM25Retriever()
        bm25.fit(docs)
        
        dense = DenseRetriever()
        dense.fit(docs)
        
        hybrid = HybridRetriever(bm25, dense)
        reranker = LegalCrossEncoderReranker()
        generator = LegalAnswerGenerator()
        
        retrieval_eval = RetrievalEvaluator(bm25, dense, hybrid, reranker)
        print("\n1. Comparative Retrieval Baselines (Recall@5, Precision@5, MRR, Hit Rate):")
        baselines = retrieval_eval.run_all_baselines(k=5)
        for mode, m in baselines.items():
            print(f"  • {mode.upper():<16} | Hit Rate: {m['hit_rate_at_k']*100:.1f}% | Recall@5: {m['recall_at_k']*100:.1f}% | Precision@5: {m['precision_at_k']*100:.1f}% | MRR: {m['mrr']:.3f} | nDCG@5: {m['ndcg_at_k']:.3f}")
            
        print("\n2. End-to-End RAG Faithfulness & Latency Benchmarks:")
        rag_eval = RAGEvaluator(hybrid, reranker, generator)
        rag_metrics = rag_eval.benchmark_latency_and_faithfulness(sample_size=10)
        print(f"  • Faithfulness Score: {rag_metrics['faithfulness_score']*100:.1f}%")
        print(f"  • Citation Coverage:  {rag_metrics['citation_coverage']*100:.1f}%")
        print(f"  • Disclaimer Present: {rag_metrics['disclaimer_compliance']*100:.1f}%")
        print("  • Latency Breakdown:")
        for k, v in rag_metrics["avg_latency_breakdown_ms"].items():
            print(f"      - {k:<15}: {v} ms")
            
        print("\nEvaluation completed successfully.")
    finally:
        db.close()

if __name__ == "__main__":
    main()
