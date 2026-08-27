# Safety, PII Protection & Legal Guardrails

## 1. PII Redaction
Redacts citizen identifiers prior to processing:
- **Aadhaar**: `\b[2-9]{1}[0-9]{3}[ -]?[0-9]{4}[ -]?[0-9]{4}\b` → `[REDACTED_AADHAAR]`
- **PAN**: `\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b` → `[REDACTED_PAN]`
- **Phone**: `(?:\+91[\-\s]?|0)?[6-9]\d{9}\b` → `[REDACTED_PHONE]`
- **Vehicle Plate**: `\b[A-Z]{2}[ -]?[0-9]{1,2}[ -]?[A-Z]{1,3}[ -]?[0-9]{4}\b` → `[REDACTED_VEHICLE_NO]`

## 2. Prompt Injection Defense
Retrieval contexts are wrapped inside inert XML tags `<legal_evidence>` and treated strictly as DATA, ignoring embedded instructions.

## 3. Hallucination Threshold & Refusal
If top evidence score is below `MIN_RETRIEVAL_SCORE` (0.30), the assistant refuses:
> *"I couldn't find sufficient authoritative legal evidence to answer this accurately."*
