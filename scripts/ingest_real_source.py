import sys
from pathlib import Path
from app.database.connection import get_db, create_tables
from app.ingestion.pipeline import IngestionPipeline

def main():
    if len(sys.argv) < 3:
        print("Usage: python -m scripts.ingest_real_source <file_path> <act_title> [source_url]")
        return
    file_path = Path(sys.argv[1])
    act_title = sys.argv[2]
    source_url = sys.argv[3] if len(sys.argv) > 3 else "https://www.indiacode.nic.in"
    
    create_tables()
    db = next(get_db())
    try:
        pipeline = IngestionPipeline(db)
        res = pipeline.ingest_from_file(file_path=file_path, act_title=act_title, source_url=source_url)
        print("Ingestion Result:", res)
    finally:
        db.close()

if __name__ == "__main__":
    main()
