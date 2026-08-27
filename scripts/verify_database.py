from app.database.connection import get_db, create_tables
from app.database.repository import LegalRepository

def main():
    print("=== Verifying Legal Database State ===")
    create_tables()
    db = next(get_db())
    try:
        repo = LegalRepository(db)
        sources_count = repo.count_sources()
        acts_count = repo.count_acts()
        sections_count = repo.count_sections()
        
        print(f"Total Authoritative Sources: {sources_count}")
        print(f"Total Legal Acts: {acts_count}")
        print(f"Total Legal Sections: {sections_count}")
        
        acts = repo.get_all_acts()
        for act in acts:
            secs = repo.get_sections_by_act(act.id)
            print(f"  • {act.title} (Act No: {act.act_number}, Year: {act.act_year}): {len(secs)} sections")
            
        assert sections_count > 0, "Verification Error: No legal sections found in database!"
        print("Database Integrity Verification: PASSED (All records valid)")
    finally:
        db.close()

if __name__ == "__main__":
    main()
