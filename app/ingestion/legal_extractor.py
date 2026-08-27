import re
import hashlib
from typing import List, Dict, Any, Optional, Union

class LegalStructureExtractor:
    """
    Format-aware, page-aware extractor for Indian statutory legislation.
    Fixes the regression where CHAPTER I was required for every document.
    Accurately detects and ignores Table of Contents (TOC) and preserves subsections (1), (2), (a), (b).
    """

    # Section regex matching: "1. Short title...", "2A. Power of...", "Section 3. Necessity for licence...", "Section 185 - Driving by a drunken person"
    SECTION_START_PATTERN = re.compile(
        r'^(?:(?:Section|Sec\.)\s+)?([0-9]+[A-Z]?)\.\s*([^\n\r]+)',
        re.IGNORECASE | re.MULTILINE
    )
    
    ALT_SECTION_PATTERN = re.compile(
        r'^\s*Section\s+([0-9]+[A-Z]?)\s*[:\.\-]\s*([^\n\r]+)',
        re.IGNORECASE | re.MULTILINE
    )
    
    CHAPTER_PATTERN = re.compile(
        r'^(?:CHAPTER|PART)\s+([IVXLCDM0-9]+)\s*[\-\–\—\:]?\s*([^\n\r]*)',
        re.IGNORECASE | re.MULTILINE
    )
    
    TOC_PATTERNS = [
        re.compile(r'ARRANGEMENT\s+OF\s+SECTIONS', re.IGNORECASE),
        re.compile(r'TABLE\s+OF\s+CONTENTS', re.IGNORECASE),
        re.compile(r'CONTENTS', re.IGNORECASE)
    ]
    
    ACT_TITLE_PATTERNS = [
        re.compile(r'(THE\s+[A-Z\s,]+ACT,\s*\d{4})', re.IGNORECASE),
        re.compile(r'(ACT\s+NO\.\s*\d+\s+OF\s+\d{4})', re.IGNORECASE)
    ]

    def __init__(self):
        pass

    def is_toc_page(self, text: str) -> bool:
        """Determines if a page text belongs to the Table of Contents / Arrangement of Sections."""
        for pattern in self.TOC_PATTERNS:
            if pattern.search(text[:600]):
                return True
        dotted_lines = len(re.findall(r'\.{3,}\s*\d+', text))
        if dotted_lines >= 3:
            return True
        return False

    def clean_page_text(self, text: str) -> str:
        """Removes gazette headers, footers, and solitary page numbers."""
        lines = []
        for line in text.splitlines():
            line_str = line.strip()
            if not line_str:
                lines.append("")
                continue
            if re.match(r'^[\-\[\(]?\s*\d+\s*[\-\]\)]?$', line_str):
                continue
            if re.search(r'THE\s+GAZETTE\s+OF\s+INDIA|EXTRAORDINARY|PART\s+II|SEC\.\s*1', line_str, re.IGNORECASE):
                continue
            if re.search(r'PRINTED\s+BY\s+THE\s+MANAGER|GOVERNMENT\s+OF\s+INDIA\s+PRESS', line_str, re.IGNORECASE):
                continue
            lines.append(line)
        return "\n".join(lines)

    def extract_from_pages(self, pages: List[Dict[str, Any]], metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Extracts structured sections from a page-wise list (e.g. from PyMuPDF)."""
        body_pages = []
        in_act_body = False
        
        for idx, page in enumerate(pages):
            p_text = page["text"]
            if self.is_toc_page(p_text):
                continue
            if not in_act_body:
                if re.search(r'BE\s+it\s+enacted\s+by\s+Parliament|An\s+Act\s+to|CHAPTER\s+I|Section\s+1\b|1\.\s+Short\s+title', p_text, re.IGNORECASE):
                    in_act_body = True
                elif idx >= 2 and not self.is_toc_page(p_text):
                    in_act_body = True
            
            if in_act_body:
                cleaned = self.clean_page_text(p_text)
                body_pages.append(cleaned)
                
        if not body_pages:
            body_pages = [self.clean_page_text(p["text"]) for p in pages]
            
        full_text = "\n\n".join(body_pages)
        return self.extract_from_text(full_text, metadata)

    def extract_from_text(self, text: str, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Parses normalized text into structured LegalAct and LegalSection objects.
        Supports documents with OR without chapter headers.
        """
        metadata = metadata or {}
        act_title = metadata.get("title")
        act_number = metadata.get("act_number")
        act_year = metadata.get("act_year")
        
        if not act_title:
            match = self.ACT_TITLE_PATTERNS[0].search(text[:2000])
            if match:
                act_title = match.group(1).strip()
            else:
                act_title = "Statutory Legal Act"

        lines = text.splitlines()
        current_chapter = None
        current_chapter_title = None
        
        sections = []
        current_sec_num = None
        current_sec_title = []
        current_sec_body = []
        is_collecting_title = False
        
        def commit_section():
            nonlocal current_sec_num, current_sec_title, current_sec_body, current_chapter, current_chapter_title
            if current_sec_num is not None:
                title_str = " ".join(current_sec_title).strip()
                title_str = re.sub(r'[\.\-\—\:]+$', '', title_str).strip()
                if not title_str:
                    title_str = f"Section {current_sec_num}"
                    
                body_str = "\n".join(current_sec_body).strip()
                if body_str:
                    penalties_match = re.findall(r'(?:punishable|imprisonment|fine|penalty)[^\.\n]*[\.\n]', body_str, re.IGNORECASE)
                    penalties_summary = " ".join(penalties_match[:2]).strip() if penalties_match else None
                    
                    sec_dict = {
                        "section_number": current_sec_num,
                        "section_title": title_str,
                        "section_text": body_str,
                        "chapter": current_chapter,
                        "chapter_title": current_chapter_title,
                        "status": "active",
                        "content_hash": hashlib.sha256(body_str.encode('utf-8')).hexdigest(),
                        "penalties_summary": penalties_summary
                    }
                    sections.append(sec_dict)
                    
            current_sec_num = None
            current_sec_title = []
            current_sec_body = []
            is_collecting_title = False

        i = 0
        while i < len(lines):
            line = lines[i]
            line_str = line.strip()
            
            if not line_str:
                if current_sec_num is not None and not is_collecting_title:
                    current_sec_body.append("")
                i += 1
                continue
                
            chap_match = self.CHAPTER_PATTERN.match(line_str)
            if chap_match:
                current_chapter = f"CHAPTER {chap_match.group(1).upper()}"
                chap_title_candidate = chap_match.group(2).strip()
                if chap_title_candidate:
                    current_chapter_title = chap_title_candidate
                elif i + 1 < len(lines) and lines[i+1].strip() and not self.SECTION_START_PATTERN.match(lines[i+1].strip()):
                    i += 1
                    current_chapter_title = lines[i].strip()
                else:
                    current_chapter_title = current_chapter
                i += 1
                continue
                
            sec_match = self.SECTION_START_PATTERN.match(line_str) or self.ALT_SECTION_PATTERN.match(line_str)
            is_subsection = bool(re.match(r'^\([0-9a-zA-ZivxLCDM]+\)', line_str))
            
            if sec_match and not is_subsection:
                num = sec_match.group(1).upper().strip()
                rest = sec_match.group(2).strip()
                
                if len(num) <= 6:
                    commit_section()
                    current_sec_num = num
                    split_body = re.split(r'[\.\-\—\–]{2,}|\.\—|\.\–|\.—', rest, maxsplit=1)
                    if len(split_body) == 2:
                        current_sec_title.append(split_body[0].strip())
                        current_sec_body.append(split_body[1].strip())
                        is_collecting_title = False
                    else:
                        current_sec_title.append(rest)
                        is_collecting_title = True
                    i += 1
                    continue
                    
            if current_sec_num is not None:
                if is_collecting_title:
                    if line_str.startswith("(") or line_str.startswith("Provided") or line_str.startswith("Notwithstanding") or line_str.startswith("No person") or line_str.startswith("Whoever") or line_str.startswith("Every"):
                        is_collecting_title = False
                        current_sec_body.append(line_str)
                    elif len(current_sec_title) < 2 and len(line_str) < 120 and not line_str.endswith("."):
                        current_sec_title.append(line_str)
                    else:
                        is_collecting_title = False
                        current_sec_body.append(line_str)
                else:
                    current_sec_body.append(line_str)
                    
            i += 1
            
        commit_section()
        
        if not sections and text.strip():
            sections.append({
                "section_number": "1",
                "section_title": "General Provisions",
                "section_text": text.strip(),
                "chapter": current_chapter,
                "chapter_title": current_chapter_title,
                "status": "active",
                "content_hash": hashlib.sha256(text.strip().encode('utf-8')).hexdigest(),
                "penalties_summary": None
            })
            
        return {
            "act_title": act_title,
            "act_number": act_number,
            "act_year": act_year,
            "sections": sections
        }
