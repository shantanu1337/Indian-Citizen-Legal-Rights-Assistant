import re
import logging
from typing import Dict, Any, List, Tuple
from app.ingestion.source_manager import SourceRegistry

logger = logging.getLogger(__name__)

class LegalDataValidator:
    def __init__(self):
        self.source_registry = SourceRegistry()

    def validate_document(self, doc_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        errors = []
        
        source_name = doc_data.get("source_name", "")
        source_url = doc_data.get("source_url", "")
        if not self.source_registry.is_authoritative(source_name) and not self.source_registry.is_authoritative(source_url):
            errors.append(f"Source '{source_name}' ({source_url}) is not recognized as an authoritative government source.")
            
        act_title = doc_data.get("act_title")
        if not act_title or len(str(act_title).strip()) < 3:
            errors.append("Document missing valid Act title.")
            
        sections = doc_data.get("sections", [])
        if not sections or len(sections) == 0:
            errors.append("No legal sections detected in extracted document.")
            
        seen_section_numbers = set()
        for idx, sec in enumerate(sections):
            sec_num = str(sec.get("section_number", "")).strip()
            sec_text = str(sec.get("section_text", "")).strip()
            
            if not sec_num:
                errors.append(f"Section at index {idx} has missing section number.")
                
            if sec_num in seen_section_numbers:
                errors.append(f"Duplicate section number detected: Section {sec_num}")
            seen_section_numbers.add(sec_num)
            
            if len(sec_text) < 10:
                errors.append(f"Section {sec_num} has suspiciously short or empty text.")
                
        is_valid = len(errors) == 0
        if not is_valid:
            logger.warning(f"Document validation failed with {len(errors)} issues: {errors}")
            
        return is_valid, errors
