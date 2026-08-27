import sys
from pathlib import Path
from app.database.connection import get_db, create_tables
from app.ingestion.pipeline import IngestionPipeline
from app.config.settings import settings

def main():
    print("=== Ingesting Authoritative Legal Sources ===")
    create_tables()
    db = next(get_db())
    try:
        pipeline = IngestionPipeline(db)
        raw_files = [
            (settings.RAW_DATA_PATH / "motor_vehicles_act_1988.txt", "Motor Vehicles Act, 1988", "59 of 1988", 1988, "Ministry of Road Transport and Highways"),
            (settings.RAW_DATA_PATH / "code_of_criminal_procedure_arrest_rights.txt", "Code of Criminal Procedure / BNSS", "2 of 1974", 1974, "Ministry of Home Affairs"),
            (settings.RAW_DATA_PATH / "indian_penal_code_bns_crimes.txt", "Bharatiya Nyaya Sanhita & IPC", "45 of 2023", 2023, "Ministry of Home Affairs"),
            (settings.RAW_DATA_PATH / "information_technology_act_2000.txt", "Information Technology Act, 2000", "21 of 2000", 2000, "Ministry of Electronics and Information Technology"),
            (settings.RAW_DATA_PATH / "consumer_protection_act_2019.txt", "Consumer Protection Act, 2019", "35 of 2019", 2019, "Ministry of Consumer Affairs, Food and Public Distribution"),
            (settings.RAW_DATA_PATH / "citizen_specialized_rights.txt", "Citizen Specialized Rights (RTI, Housing, POSH, Anti-Corruption)", "22 of 2005", 2005, "Ministry of Law and Justice")
        ]
        
        total_sections = 0
        for file_path, title, act_no, year, ministry in raw_files:
            if file_path.exists():
                res = pipeline.ingest_from_file(
                    file_path=file_path,
                    act_title=title,
                    source_name="India Code",
                    source_url="https://www.indiacode.nic.in",
                    act_number=act_no,
                    act_year=year,
                    ministry=ministry
                )
                print(f"[OK] Ingested '{title}' -> Status: {res['status']}, Sections: {res['sections_count']}")
                total_sections += res.get('sections_count', 0)
            else:
                print(f"[WARN] File not found: {file_path}")
        print(f"Ingestion completed successfully. Total active sections: {total_sections}")
    finally:
        db.close()

if __name__ == "__main__":
    main()
