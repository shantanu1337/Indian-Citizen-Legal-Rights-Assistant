import sys
from pathlib import Path
from app.ingestion.parser import LegalDocumentParser
from app.ingestion.legal_extractor import LegalStructureExtractor
from app.config.settings import settings

def main():
    doc_path = sys.argv[1] if len(sys.argv) > 1 else str(settings.RAW_DATA_PATH / "motor_vehicles_act_1988.txt")
    print(f"=== Inspecting Document Structure: {doc_path} ===")
    
    parser = LegalDocumentParser()
    extractor = LegalStructureExtractor()
    
    parsed = parser.parse(doc_path)
    if isinstance(parsed, list):
        print(f"Total Pages Parsed: {len(parsed)}")
        extracted = extractor.extract_from_pages(parsed)
    else:
        print(f"Total Characters Parsed: {len(parsed)}")
        extracted = extractor.extract_from_text(parsed)
        
    print(f"Act Title Detected: {extracted['act_title']}")
    print(f"Sections Detected: {len(extracted['sections'])}")
    print("\nSample Sections:")
    for s in extracted["sections"][:5]:
        print(f" - Section {s['section_number']}: {s['section_title']} (Chapter: {s['chapter']})")

if __name__ == "__main__":
    main()
