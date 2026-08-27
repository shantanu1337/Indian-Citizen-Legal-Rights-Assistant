# System Architecture: Indian Citizen Legal Rights Assistant

## 1. Overview
The Indian Citizen Legal Rights Assistant is an authoritative, zero-hallucination retrieval-augmented generation (RAG) system engineered to help Indian citizens query their legal rights, statutory obligations, and official procedures in plain language.

```
AUTHORITATIVE SOURCE (India Code)
       ↓
STRUCTURED LEGAL DATABASE (SQLite / PostgreSQL ready)
       ↓
HYBRID RETRIEVAL (BM25 + all-MiniLM-L6-v2)
       ↓
CROSS-ENCODER RE-RANKING (Top 20 → Top 5)
       ↓
CONTEXTUAL COMPRESSION & CITATION EXTRACTION
       ↓
LLM / DETERMINISTIC GROUNDED GENERATION (Anti-Hallucination Threshold)
       ↓
CITED PLAIN-LANGUAGE RESPONSE + LEGAL DISCLAIMER
```

## 2. Core Components
- **Ingestion & Parser**: Page-aware PDF and HTML parser (`pymupdf`, `BeautifulSoup`) with Table of Contents (TOC) bypass and subsection preservation `(1)`, `(a)`, `(i)`.
- **Database Layer**: SQLAlchemy models representing `LegalSource`, `LegalAct`, `LegalSection`, `LegalRule`, and `LegalNotification`.
- **Hybrid Retrieval**: Linear combination of min-max normalized BM25 keyword score and dense cosine similarity score (`BM25_WEIGHT * norm_bm25 + DENSE_WEIGHT * norm_dense`).
- **Cross-Encoder Re-ranker**: Deep scoring of `(query, passage)` pairs to select the top 5 most legally salient provisions.
- **Safety Engine**: Real-time regex and pattern detection for citizen PII (Aadhaar, PAN, Phone, Vehicle Plates) and prompt injection sanitization.
- **Evaluation Engine**: Standardized computation of Recall@K, Precision@K, MRR, Hit Rate, and nDCG across 50+ benchmark scenarios.
