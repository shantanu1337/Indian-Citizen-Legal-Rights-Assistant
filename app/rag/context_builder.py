import re
from urllib.parse import quote_plus
from typing import List, Dict, Any, Tuple

OFFICIAL_ACT_URLS = [
    ("motor vehicles", "https://www.indiacode.nic.in/handle/123456789/1798"),
    ("information technology", "https://www.indiacode.nic.in/handle/123456789/1999"),
    ("consumer protection", "https://www.indiacode.nic.in/handle/123456789/15256"),
    ("indian contract", "https://www.indiacode.nic.in/handle/123456789/2187"),
    ("right to information", "https://www.indiacode.nic.in/handle/123456789/2065"),
    ("bharatiya nagarik suraksha", "https://www.indiacode.nic.in/handle/123456789/20062"),
    ("bnss", "https://www.indiacode.nic.in/handle/123456789/20062"),
    ("code of criminal procedure", "https://www.indiacode.nic.in/handle/123456789/16225"),
    ("bharatiya nyaya sanhita", "https://www.indiacode.nic.in/handle/123456789/20063"),
    ("indian penal code", "https://www.indiacode.nic.in/handle/123456789/2263"),
    ("constitution", "https://legislative.gov.in/constitution-of-india/"),
]


def _resolve_official_url(act_title: str, section_num: str, raw_url: str) -> str:
    """Return a specific official IndiaCode / Govt law URL instead of a bare homepage."""
    cleaned = (raw_url or "").strip().rstrip("/")
    if cleaned and cleaned not in ("https://www.indiacode.nic.in", "http://www.indiacode.nic.in"):
        return raw_url

    act_lower = (act_title or "").lower()
    for keyword, url in OFFICIAL_ACT_URLS:
        if keyword in act_lower:
            return url

    query_str = f"{act_title} Section {section_num}".strip()
    return f"https://www.indiacode.nic.in/simple-search?query={quote_plus(query_str)}"

class LegalContextBuilder:
    """
    Constructs compressed, clean context from retrieved legal sections
    while strictly preserving section numbers, subsections, penalties, conditions, and provenance.
    """
    
    @staticmethod
    def compress_section_text(text: str, max_chars: int = 1500) -> str:
        """
        Compresses section text if excessively long, prioritizing opening definitions,
        provisos, exceptions, and penalty clauses.
        """
        if len(text) <= max_chars:
            return text.strip()
            
        paragraphs = [p.strip() for p in text.split("\n") if p.strip()]
        selected = []
        char_count = 0
        
        for p in paragraphs:
            # Always preserve penalty and exception clauses
            is_priority = bool(re.search(r'punish|fine|imprison|provided that|except|shall be liable|unless', p, re.IGNORECASE))
            if char_count + len(p) <= max_chars or is_priority:
                selected.append(p)
                char_count += len(p)
                
        if not selected:
            selected = paragraphs[:3]
            
        return "\n".join(selected)

    def build_context(self, candidates: List[Dict[str, Any]]) -> Tuple[str, List[Dict[str, Any]]]:
        """
        Builds XML formatted legal evidence block and structured citation metadata list.
        """
        context_blocks = []
        citations = []
        
        for idx, item in enumerate(candidates):
            doc = item.get("document", item)
            sec_num = doc.get("section_number", "Unknown")
            sec_title = doc.get("section_title", f"Section {sec_num}")
            act_title = doc.get("act_title") or (doc.get("act").title if hasattr(doc.get("act"), "title") else "Indian Law")
            raw_text = doc.get("section_text", "")
            chapter = doc.get("chapter", "")
            chapter_title = doc.get("chapter_title", "")
            raw_source_url = doc.get("source_url", "https://www.indiacode.nic.in")
            source_url = _resolve_official_url(act_title, str(sec_num), raw_source_url)
            
            compressed_text = self.compress_section_text(raw_text)
            
            evidence_tag = f"""<evidence id="{idx+1}">
  <act>{act_title}</act>
  <chapter>{chapter or 'N/A'}: {chapter_title or 'General'}</chapter>
  <section_number>{sec_num}</section_number>
  <section_title>{sec_title}</section_title>
  <legal_text>
{compressed_text}
  </legal_text>
  <source_url>{source_url}</source_url>
</evidence>"""
            context_blocks.append(evidence_tag)
            
            citations.append({
                "citation_tag": f"[{act_title} — Section {sec_num}]",
                "act": act_title,
                "section": sec_num,
                "title": sec_title,
                "chapter": chapter,
                "source_url": source_url,
                "score": item.get("final_evidence_score", item.get("hybrid_score", 1.0))
            })
            
        full_context = "\n\n".join(context_blocks)
        return full_context, citations
