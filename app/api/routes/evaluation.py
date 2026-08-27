from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.api.dependencies import get_retrieval_system, get_answer_generator
from app.evaluation.retrieval_eval import RetrievalEvaluator
from app.evaluation.rag_eval import RAGEvaluator

router = APIRouter(prefix="/evaluate", tags=["Evaluation & Benchmarks"])

@router.get("/baselines")
def get_retrieval_baselines(k: int = 5, db: Session = Depends(get_db)):
    hybrid, reranker = get_retrieval_system(db)
    evaluator = RetrievalEvaluator(hybrid.bm25, hybrid.dense, hybrid, reranker)
    baselines = evaluator.run_all_baselines(k=k)
    return {
        "k": k,
        "baselines": baselines
    }

@router.get("/rag")
def get_rag_evaluation(samples: int = 10, db: Session = Depends(get_db)):
    hybrid, reranker = get_retrieval_system(db)
    generator = get_answer_generator()
    evaluator = RAGEvaluator(hybrid, reranker, generator)
    return evaluator.benchmark_latency_and_faithfulness(sample_size=samples)
