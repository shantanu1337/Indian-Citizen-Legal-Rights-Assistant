import re
import math
import pickle
from pathlib import Path
from typing import List, Dict, Any, Optional
from rank_bm25 import BM25Okapi
from app.config.settings import settings

class BM25Retriever:
    """
    BM25 lexical retrieval engine optimized for Indian legal terminology,
    exact section numbers ("Section 3", "Section 185"), and statutory identifiers.
    """
    def __init__(self, index_dir: Optional[Path] = None):
        self.index_dir = index_dir or settings.INDEX_PATH
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self.bm25: Optional[BM25Okapi] = None
        self.documents: List[Dict[str, Any]] = []
        self.corpus_tokens: List[List[str]] = []
        
    @staticmethod
    def tokenize(text: str) -> List[str]:
        if not text:
            return []
        text = text.lower()
        # Preserve section numbers like "185", "2a", "sec 3"
        tokens = re.findall(r'[a-z0-9]+', text)
        return tokens

    def fit(self, documents: List[Dict[str, Any]]):
        """Indexes legal section documents."""
        self.documents = documents
        self.corpus_tokens = []
        for doc in documents:
            # Boost title and section number in searchable text
            combined_text = f"Section {doc.get('section_number', '')} {doc.get('section_title', '')} {doc.get('section_title', '')} {doc.get('chapter', '')} {doc.get('section_text', '')}"
            self.corpus_tokens.append(self.tokenize(combined_text))
            
        if self.corpus_tokens:
            self.bm25 = BM25Okapi(self.corpus_tokens)
        else:
            self.bm25 = None

    def search(self, query: str, top_k: int = 10, filter_act_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """Searches BM25 index with exact section boosts and filters."""
        if not self.bm25 or not self.documents:
            return []
            
        query_tokens = self.tokenize(query)
        if not query_tokens:
            return []
            
        raw_scores = self.bm25.get_scores(query_tokens)
        
        # Check for explicit section mention in query (e.g. "section 185" or "sec 3")
        sec_num_match = re.search(r'(?:section|sec\.?)\s*([0-9]+[A-Z]?)', query, re.IGNORECASE)
        target_sec = sec_num_match.group(1).upper() if sec_num_match else None
        
        results = []
        for idx, score in enumerate(raw_scores):
            doc = self.documents[idx]
            
            if filter_act_id is not None and doc.get("act_id") != filter_act_id:
                continue
                
            adjusted_score = float(score)
            
            # Boost for exact section number match
            if target_sec and str(doc.get("section_number", "")).upper() == target_sec:
                adjusted_score += 15.0
                
            if adjusted_score > 0.0:
                results.append({
                    "document": doc,
                    "bm25_score": adjusted_score
                })
                
        # Sort descending
        results.sort(key=lambda x: x["bm25_score"], reverse=True)
        return results[:top_k]

    def save(self, filepath: Optional[Path] = None):
        target = filepath or (self.index_dir / "bm25_index.pkl")
        with open(target, "wb") as f:
            pickle.dump({"documents": self.documents, "corpus_tokens": self.corpus_tokens}, f)

    def load(self, filepath: Optional[Path] = None):
        target = filepath or (self.index_dir / "bm25_index.pkl")
        if target.exists():
            with open(target, "rb") as f:
                data = pickle.load(f)
                self.documents = data["documents"]
                self.corpus_tokens = data["corpus_tokens"]
                if self.corpus_tokens:
                    self.bm25 = BM25Okapi(self.corpus_tokens)
