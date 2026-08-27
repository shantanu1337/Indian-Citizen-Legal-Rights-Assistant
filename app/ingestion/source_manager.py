from typing import Dict, Any, List, Optional
import datetime

AUTHORITATIVE_SOURCES = {
    "india_code": {
        "name": "India Code",
        "authority": "Legislative Department, Ministry of Law and Justice",
        "jurisdiction": "India",
        "document_type": "Central Legislation",
        "base_url": "https://www.indiacode.nic.in",
        "description": "Official digital repository of all Central and State legislation in India."
    },
    "egazette": {
        "name": "e-Gazette of India",
        "authority": "Department of Publication, Ministry of Housing and Urban Affairs",
        "jurisdiction": "India",
        "document_type": "Official Gazette",
        "base_url": "https://egazette.gov.in",
        "description": "Official gazette notifications for enactments, amendments, and rules."
    },
    "law_ministry": {
        "name": "Ministry of Law and Justice",
        "authority": "Ministry of Law and Justice, Government of India",
        "jurisdiction": "India",
        "document_type": "Ministry Portal",
        "base_url": "https://lawmin.gov.in",
        "description": "Official portal for legislative drafting and statutory law."
    }
}

class SourceRegistry:
    def __init__(self):
        self._sources = AUTHORITATIVE_SOURCES
        
    def get_source(self, key: str) -> Optional[Dict[str, Any]]:
        return self._sources.get(key)
        
    def list_sources(self) -> List[Dict[str, Any]]:
        return list(self._sources.values())
        
    def is_authoritative(self, source_name_or_url: str) -> bool:
        if not source_name_or_url:
            return False
        src_lower = str(source_name_or_url).lower()
        if any(gov_domain in src_lower for gov_domain in [".gov.in", ".nic.in", "indiacode", "egazette"]):
            return True
        for src in self._sources.values():
            if src["name"].lower() in src_lower:
                return True
        return False
