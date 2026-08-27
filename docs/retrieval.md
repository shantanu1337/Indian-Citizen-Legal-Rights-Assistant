# Hybrid Retrieval & Re-ranking

## 1. BM25 Lexical Search
Handles exact queries, specific section numbers (`Section 185`, `Section 3`, `194D`), and legal identifiers.

## 2. Dense Semantic Search
Uses `sentence-transformers/all-MiniLM-L6-v2` to capture semantic queries (e.g., *"What documents do I need before driving?"* matching Section 3 and Section 39).

## 3. Score Normalization & Hybrid Fusion
Normalized scores combine dynamically:
$$\text{hybrid\_score} = 0.5 \cdot \text{norm\_bm25} + 0.5 \cdot \text{norm\_dense}$$

## 4. Cross-Encoder Re-ranking
Evaluates `(query, passage)` pairs on the top 20 hybrid candidates to rank the top 5 most relevant legal sections.
