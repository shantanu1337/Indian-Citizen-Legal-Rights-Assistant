import os
import hashlib
from pathlib import Path
from typing import Optional, Tuple
import httpx
from app.config.settings import settings

class LegalDocumentDownloader:
    def __init__(self, raw_dir: Optional[Path] = None):
        self.raw_dir = raw_dir or settings.RAW_DATA_PATH
        self.raw_dir.mkdir(parents=True, exist_ok=True)
        
    def download(self, url: str, filename: Optional[str] = None, force: bool = False) -> Tuple[Path, str]:
        if not filename:
            url_hash = hashlib.sha256(url.encode('utf-8')).hexdigest()[:12]
            ext = ".pdf" if ".pdf" in url.lower() else ".html"
            filename = f"doc_{url_hash}{ext}"
            
        file_path = self.raw_dir / filename
        if file_path.exists() and not force:
            with open(file_path, "rb") as f:
                content = f.read()
            content_hash = hashlib.sha256(content).hexdigest()
            return file_path, content_hash
            
        headers = {
            "User-Agent": "IndianCitizenLegalRightsAssistant/1.0 (Government Research Bot; +https://github.com/)"
        }
        with httpx.Client(timeout=30.0, follow_redirects=True) as client:
            resp = client.get(url, headers=headers)
            resp.raise_for_status()
            content = resp.content
            
        with open(file_path, "wb") as f:
            f.write(content)
            
        content_hash = hashlib.sha256(content).hexdigest()
        return file_path, content_hash
