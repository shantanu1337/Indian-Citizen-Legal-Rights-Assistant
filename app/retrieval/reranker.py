import time
import re
import numpy as np
from typing import List, Dict, Any, Optional
from app.config.settings import settings

try:
    from sentence_transformers import CrossEncoder
    HAS_CROSS_ENCODER = True
except Exception:
    HAS_CROSS_ENCODER = False

class LegalCrossEncoderReranker:
    """
    Re-ranks top candidate passages using a cross-encoder model:
    (query, candidate passage) -> relevance score.
    Uses calibrated score normalization to preserve strong hybrid matches.
    """
    def __init__(self, model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"):
        self.model_name = model_name
        self.model = None
        self._init_model()

    def _init_model(self):
        if HAS_CROSS_ENCODER:
            try:
                self.model = CrossEncoder(self.model_name)
            except Exception as e:
                self.model = None
        else:
            self.model = None

    def _heuristic_rerank(self, query: str, passage: str) -> float:
        q_tokens = set(re.findall(r'[a-z0-9]+', query.lower()))
        if not q_tokens:
            return 0.5
        p_tokens = re.findall(r'[a-z0-9]+', passage.lower())
        if not p_tokens:
            return 0.5
            
        p_set = set(p_tokens)
        overlap = len(q_tokens.intersection(p_set)) / len(q_tokens)
        exact_bonus = 0.3 if query.lower().strip() in passage.lower() else 0.0
        sec_match = re.search(r'section\s*([0-9]+[a-z]?)', query, re.IGNORECASE)
        sec_bonus = 0.4 if sec_match and sec_match.group(0).lower() in passage.lower() else 0.0
        
        return min(1.0, (overlap * 0.5) + exact_bonus + sec_bonus)

    def rerank(self, query: str, candidates: List[Dict[str, Any]], top_k: int = 5) -> Dict[str, Any]:
        start_time = time.perf_counter()
        
        if not candidates:
            return {
                "reranked_candidates": [],
                "reranking_latency_ms": 0.0
            }
            
        passages = [
            f"Section {c['document'].get('section_number', '')} {c['document'].get('section_title', '')}: {c['document'].get('section_text', '')[:1200]}"
            for c in candidates
        ]
        
        if self.model is not None:
            pairs = [[query, p] for p in passages]
            raw_scores = self.model.predict(pairs)
            
            # Min-Max Normalization of cross-encoder logits across the candidate batch
            min_s = float(np.min(raw_scores))
            max_s = float(np.max(raw_scores))
            
            if max_s > min_s:
                norm_scores = [(float(s) - min_s) / (max_s - min_s) for s in raw_scores]
            else:
                norm_scores = [0.5 for _ in raw_scores]
        else:
            norm_scores = [self._heuristic_rerank(query, p) for p in passages]
            
        reranked = []
        for idx, score in enumerate(norm_scores):
            item = dict(candidates[idx])
            hybrid_score = item.get("hybrid_score", 0.5)
            item["reranker_score"] = round(float(score), 4)
            
            # Calibrated combination: Cross-encoder reorders top candidates while preserving hybrid confidence floor
            final_score = (0.5 * hybrid_score) + (0.5 * float(score))
            # Ensure high initial hybrid match does not fall below its own baseline
            final_score = max(final_score, hybrid_score * 0.85)
            item["final_evidence_score"] = round(float(final_score), 4)
            reranked.append(item)
            
        reranked.sort(key=lambda x: x["final_evidence_score"], reverse=True)
        top_reranked = reranked[:top_k]
        
        latency_ms = (time.perf_counter() - start_time) * 1000.0
        
        return {
            "reranked_candidates": top_reranked,
            "reranking_latency_ms": round(latency_ms, 2)
        }
