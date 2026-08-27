from pathlib import Path
from typing import List, Dict, Any, Union
import pymupdf  # Upgraded from fitz to pymupdf per specification
from bs4 import BeautifulSoup

class LegalDocumentParser:
    @staticmethod
    def parse_pdf(pdf_path: Union[str, Path]) -> List[Dict[str, Any]]:
        doc = pymupdf.open(str(pdf_path))
        pages_data = []
        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text("text")
            pages_data.append({
                "page_number": page_num + 1,
                "text": text
            })
        doc.close()
        return pages_data

    @staticmethod
    def parse_html(html_content: str) -> str:
        soup = BeautifulSoup(html_content, "html.parser")
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.decompose()
        text = soup.get_text(separator="\n")
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        return "\n".join(lines)

    @staticmethod
    def parse_txt(txt_path: Union[str, Path]) -> str:
        with open(txt_path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()

    def parse(self, file_path: Union[str, Path]) -> Union[List[Dict[str, Any]], str]:
        path = Path(file_path)
        ext = path.suffix.lower()
        if ext == ".pdf":
            return self.parse_pdf(path)
        elif ext in [".html", ".htm"]:
            raw_html = path.read_text(encoding="utf-8", errors="ignore")
            return self.parse_html(raw_html)
        else:
            return self.parse_txt(path)
