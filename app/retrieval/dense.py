import json
import numpy as np
from pathlib import Path
from typing import List, Dict, Any, Optional
from app.config.settings import settings

try:
    from sentence_transformers import SentenceTransformer
    HAS_SENTENCE_TRANSFORMERS = True
except Exception:
    HAS_SENTENCE_TRANSFORMERS = False

class DenseRetriever:
    """
    Dense semantic embedding retrieval using sentence-transformers/all-MiniLM-L6-v2
    with fixed-dimension HashingVectorizer fallback.
    """
    def __init__(self, model_name: Optional[str] = None, index_dir: Optional[Path] = None):
        self.model_name = model_name or settings.EMBEDDING_MODEL
        self.index_dir = index_dir or settings.INDEX_PATH
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self.model = None
        self.embeddings: Optional[np.ndarray] = None
        self.documents: List[Dict[str, Any]] = []
        self._init_model()

    def _init_model(self):
        if HAS_SENTENCE_TRANSFORMERS:
            try:
                self.model = SentenceTransformer(self.model_name)
            except Exception as e:
                self.model = None
        else:
            self.model = None

    def encode(self, texts: List[str]) -> np.ndarray:
        if self.model is not None:
            try:
                embs = self.model.encode(texts, convert_to_numpy=True, normalize_embeddings=True)
                return np.array(embs, dtype=np.float32)
            except Exception:
                pass
        from sklearn.feature_extraction.text import HashingVectorizer
        vectorizer = HashingVectorizer(ngram_range=(1, 2), n_features=384, norm="l2")
        matrix = vectorizer.transform(texts).toarray()
        return matrix.astype(np.float32)

    def fit(self, documents: List[Dict[str, Any]]):
        self.documents = documents
        if not documents:
            self.embeddings = None
            return
            
        texts = [
            f"Section {d.get('section_number', '')} {d.get('section_title', '')}. {d.get('section_text', '')[:1000]}"
            for d in documents
        ]
        self.embeddings = self.encode(texts)

    def search(self, query: str, top_k: int = 10, filter_act_id: Optional[int] = None) -> List[Dict[str, Any]]:
        if self.embeddings is None or not self.documents:
            return []
            
        query_emb = self.encode([query])[0]
        # Cosine similarity (since embeddings are normalized, dot product = cosine similarity)
        scores = np.dot(self.embeddings, query_emb)
        
        results = []
        for idx, score in enumerate(scores):
            doc = self.documents[idx]
            if filter_act_id is not None and doc.get("act_id") != filter_act_id:
                continue
                
            sim = float(score)
            # Clip between 0 and 1
            sim = max(0.0, min(1.0, (sim + 1.0) / 2.0 if sim < 0 else sim))
            results.append({
                "document": doc,
                "dense_score": sim
            })
            
        results.sort(key=lambda x: x["dense_score"], reverse=True)
        return results[:top_k]

    def save(self, prefix: str = "dense_index"):
        if self.embeddings is not None and self.documents:
            np.save(self.index_dir / f"{prefix}_emb.npy", self.embeddings)
            with open(self.index_dir / f"{prefix}_meta.json", "w", encoding="utf-8") as f:
                json.dump(self.documents, f, ensure_ascii=False)

    def load(self, prefix: str = "dense_index"):
        emb_path = self.index_dir / f"{prefix}_emb.npy"
        meta_path = self.index_dir / f"{prefix}_meta.json"
        if emb_path.exists() and meta_path.exists():
            self.embeddings = np.load(emb_path)
            with open(meta_path, "r", encoding="utf-8") as f:
                self.documents = json.load(f)
