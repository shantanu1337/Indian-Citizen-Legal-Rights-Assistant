from app.database.connection import create_tables, get_db
from app.database.repository import LegalRepository

def init_database():
    create_tables()
    db = next(get_db())
    try:
        repo = LegalRepository(db)
        # Seed default authoritative source: India Code
        repo.get_or_create_source(
            name="India Code",
            authority="Legislative Department, Ministry of Law & Justice, Government of India",
            jurisdiction="India",
            document_type="Central Legislation Portal",
            base_url="https://www.indiacode.nic.in"
        )
        print("Database initialized successfully with default sources.")
    finally:
        db.close()

if __name__ == "__main__":
    init_database()
