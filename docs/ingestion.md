# Legal Document Ingestion & Extraction Engine

## Format-Aware Extraction
Indian legislation contains varied structures (e.g. `1. Short title...`, `2A. Definitions...`, `Section 3. Necessity for licence...`).

### Key Ingestion Features
1. **Table of Contents (TOC) Bypass**: Distinguishes preliminary "ARRANGEMENT OF SECTIONS" from actual Act body text to prevent indexing duplicate preliminary tables.
2. **Regression Fix for Chapterless Acts**: Does not assume `CHAPTER I` exists; acts without explicit chapter headers parse seamlessly.
3. **Subsection Preservation**: Subsections `(1)`, `(2)` and clauses `(a)`, `(b)`, `(i)` are preserved within the parent section body rather than being split into separate standalone sections.
4. **Multiline Title Merging**: Correctly merges multi-line section headings common in gazette publications.
5. **Deduplication & Provenance**: Calculates SHA-256 content hashes to prevent duplicate entries and maintain version auditability.
