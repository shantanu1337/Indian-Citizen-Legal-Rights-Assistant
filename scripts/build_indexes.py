import time
from app.database.connection import get_db, create_tables
from app.database.repository import LegalRepository
from app.retrieval.bm25 import BM25Retriever
from app.retrieval.dense import DenseRetriever
from app.config.settings import settings

def main():
    print("=== Building BM25 and Dense Retrieval Indexes ===")
    create_tables()
    db = next(get_db())
    try:
        repo = LegalRepository(db)
        sections = repo.get_all_sections()
        print(f"Found {len(sections)} sections in database to index.")
        
        docs = []
        for s in sections:
            act_title = s.act.title if s.act else "Indian Law"
            docs.append({
                "id": s.id,
                "act_id": s.act_id,
                "act_title": act_title,
                "section_number": s.section_number,
                "section_title": s.section_title,
                "section_text": s.section_text,
                "chapter": s.chapter,
                "chapter_title": s.chapter_title,
                "source_url": s.source_url or "https://www.indiacode.nic.in",
                "penalties_summary": s.penalties_summary
            })
            
        t0 = time.perf_counter()
        bm25 = BM25Retriever()
        bm25.fit(docs)
        bm25.save()
        t_bm25 = (time.perf_counter() - t0) * 1000.0
        print(f"[OK] BM25 Index built and persisted in {t_bm25:.2f} ms")
        
        t1 = time.perf_counter()
        dense = DenseRetriever()
        dense.fit(docs)
        dense.save()
        t_dense = (time.perf_counter() - t1) * 1000.0
        print(f"[OK] Dense Vector Index built and persisted in {t_dense:.2f} ms")
        
        print("All search indexes are fully built and ready.")
    finally:
        db.close()

if __name__ == "__main__":
    main()
