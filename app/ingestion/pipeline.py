import os
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session

from app.ingestion.source_manager import SourceRegistry
from app.ingestion.downloader import LegalDocumentDownloader
from app.ingestion.parser import LegalDocumentParser
from app.ingestion.legal_extractor import LegalStructureExtractor
from app.ingestion.validator import LegalDataValidator
from app.database.repository import LegalRepository

logger = logging.getLogger(__name__)

class IngestionPipeline:
    def __init__(self, db: Session):
        self.db = db
        self.repo = LegalRepository(db)
        self.source_registry = SourceRegistry()
        self.downloader = LegalDocumentDownloader()
        self.parser = LegalDocumentParser()
        self.extractor = LegalStructureExtractor()
        self.validator = LegalDataValidator()
        
    def ingest_from_text(
        self,
        text: str,
        act_title: str,
        source_name: str = "India Code",
        source_url: str = "https://www.indiacode.nic.in",
        act_number: Optional[str] = None,
        act_year: Optional[int] = None,
        ministry: Optional[str] = "Ministry of Road Transport and Highways"
    ) -> Dict[str, Any]:
        metadata = {"title": act_title, "act_number": act_number, "act_year": act_year}
        extracted = self.extractor.extract_from_text(text, metadata)
        
        doc_payload = {
            "source_name": source_name,
            "source_url": source_url,
            "act_title": extracted["act_title"],
            "sections": extracted["sections"]
        }
        
        is_valid, errors = self.validator.validate_document(doc_payload)
        if not is_valid:
            return {
                "status": "rejected",
                "act_title": act_title,
                "errors": errors,
                "sections_count": 0
            }
            
        source = self.repo.get_or_create_source(
            name=source_name,
            base_url=source_url
        )
        
        act = self.repo.create_or_update_act({
            "source_id": source.id,
            "title": extracted["act_title"],
            "act_number": act_number,
            "act_year": act_year,
            "ministry": ministry,
            "source_url": source_url,
            "status": "active"
        })
        
        stored_sections = 0
        for sec in extracted["sections"]:
            self.repo.create_or_update_section({
                "act_id": act.id,
                "section_number": sec["section_number"],
                "section_title": sec["section_title"],
                "section_text": sec["section_text"],
                "chapter": sec["chapter"],
                "chapter_title": sec["chapter_title"],
                "status": "active",
                "source_url": source_url,
                "penalties_summary": sec.get("penalties_summary")
            })
            stored_sections += 1
            
        return {
            "status": "success",
            "act_id": act.id,
            "act_title": act.title,
            "sections_count": stored_sections,
            "errors": []
        }

    def ingest_from_file(
        self,
        file_path: Path,
        act_title: str,
        source_name: str = "India Code",
        source_url: str = "https://www.indiacode.nic.in",
        act_number: Optional[str] = None,
        act_year: Optional[int] = None,
        ministry: Optional[str] = None
    ) -> Dict[str, Any]:
        parsed_data = self.parser.parse(file_path)
        metadata = {"title": act_title, "act_number": act_number, "act_year": act_year}
        
        if isinstance(parsed_data, list):
            extracted = self.extractor.extract_from_pages(parsed_data, metadata)
        else:
            extracted = self.extractor.extract_from_text(parsed_data, metadata)
            
        doc_payload = {
            "source_name": source_name,
            "source_url": source_url,
            "act_title": extracted["act_title"],
            "sections": extracted["sections"]
        }
        
        is_valid, errors = self.validator.validate_document(doc_payload)
        if not is_valid:
            return {
                "status": "rejected",
                "act_title": act_title,
                "errors": errors,
                "sections_count": 0
            }
            
        source = self.repo.get_or_create_source(name=source_name, base_url=source_url)
        act = self.repo.create_or_update_act({
            "source_id": source.id,
            "title": extracted["act_title"],
            "act_number": act_number,
            "act_year": act_year,
            "ministry": ministry,
            "source_url": source_url,
            "status": "active"
        })
        
        stored_sections = 0
        for sec in extracted["sections"]:
            self.repo.create_or_update_section({
                "act_id": act.id,
                "section_number": sec["section_number"],
                "section_title": sec["section_title"],
                "section_text": sec["section_text"],
                "chapter": sec["chapter"],
                "chapter_title": sec["chapter_title"],
                "status": "active",
                "source_url": source_url,
                "penalties_summary": sec.get("penalties_summary")
            })
            stored_sections += 1
            
        return {
            "status": "success",
            "act_id": act.id,
            "act_title": act.title,
            "sections_count": stored_sections,
            "errors": []
        }
