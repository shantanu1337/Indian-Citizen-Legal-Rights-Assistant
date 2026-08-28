# Indian Citizen Legal Rights Assistant
## Complete Study Guide and Manager Presentation Notes

**Project:** Indian Citizen Legal Rights Assistant (ICLR Lawyer)  
**Purpose:** Explain the project from source data to user response, including search, RAG, safety, frontend, evaluation, testing, and deployment.  
**Audience:** Project manager, reviewer, developer, or presenter who needs a complete technical and functional understanding.

---

## 1. Executive Summary

The Indian Citizen Legal Rights Assistant is a web application that helps Indian citizens ask legal-information questions in ordinary language. It retrieves relevant legal sections from a local database and uses those sections as evidence for a structured response.

The core architecture is:

```text
Curated legal text files
        |
        v
Parser and legal-section extractor
        |
        v
Validation and SQLite database
        |
        v
BM25 keyword search + dense semantic search
        |
        v
Hybrid score fusion
        |
        v
Cross-encoder or heuristic reranking
        |
        v
Evidence context and citations
        |
        v
Gemini API or deterministic local fallback
        |
        v
Structured answer, citations, disclaimer, safety audit
```

The project contains five major capabilities:

1. **Legal question answering:** A citizen submits a question and receives a grounded, formatted answer.
2. **Legal search:** Users or developers can search acts and sections through BM25, dense, or hybrid retrieval.
3. **Safety protection:** The application redacts common PII and blocks common prompt-injection attempts.
4. **Evaluation:** The system compares search strategies using standard information-retrieval metrics.
5. **PWA frontend:** The browser interface supports installation, speech input, text-to-speech, and responsive phone layouts.

### The most important provenance fact

The rules are not fetched live from India Code every time a user asks a question. The application normally reads legal sections that have already been ingested into `legal_rights.db`. The raw source material is stored in `data/raw/`, and the ingestion scripts convert it into database records.

The configured government repositories are intended sources, including India Code, the e-Gazette, and relevant ministry websites. However, the current local text files are curated text and summaries. They should be verified against the exact current government documents before the product is presented as an authoritative legal source.

Gemini is not the legal source of truth. It is an optional language-generation service that receives retrieved evidence and turns it into a readable answer. If Gemini is unavailable, the application uses a local deterministic fallback.

---

## 2. What the User Sees

The user opens the web application and sees:

- A branded header
- A citizen legal assistant chat tab
- An Evaluation & Search Testing tab
- An Install App button
- A welcome message and example questions
- A privacy guard status
- A text input area
- A microphone button for speech-to-text
- A Send button

After submitting a question, the interface displays:

- The original user question
- A loading indicator
- A formatted legal assessment
- Applicable laws and sections
- Suggested words to say in the situation
- A step-by-step action plan
- Warnings about what not to do
- Emergency or official helplines
- A source reference
- A legal disclaimer
- Copy and listen-aloud actions

The frontend is static HTML, CSS, and JavaScript. It does not contain the legal database itself. It calls the FastAPI backend through HTTP requests.

---

## 3. Repository Map

### Root files

- `README.md`: Installation, usage, feature claims, and basic architecture.
- `requirements.txt`: Python dependencies.
- `pytest.ini`: Pytest configuration.
- `Dockerfile`: Container build and startup instructions.
- `Procfile`: Process command used by some hosting platforms.
- `render.yaml`: Render deployment configuration.
- `.env.example`: Example environment variables.
- `.gitignore`: Excludes secrets, virtual environments, and database files.

### `app/`

The main Python application package.

- `app/main.py`: FastAPI application entry point.
- `app/api/`: HTTP routes and dependency construction.
- `app/config/`: Environment-based configuration.
- `app/database/`: SQLAlchemy engine, models, and repository.
- `app/ingestion/`: Downloading, parsing, extracting, validating, and storing legal text.
- `app/retrieval/`: BM25, dense, hybrid, reranking, and query rewriting.
- `app/rag/`: Evidence context, prompts, and answer generation.
- `app/safety/`: PII, prompt injection, and legal disclaimer logic.
- `app/evaluation/`: Benchmark dataset and evaluation metrics.
- `app/static/`: Browser interface and PWA files.

### `data/`

- `data/raw/`: Local source text files used for ingestion.
- `data/indexes/`: Saved dense index embeddings and metadata.
- `data/processed/`: Reserved for processed data; it may not be populated in the current workflow.

### `scripts/`

Operational command-line tools:

- `scripts/ingest_sources.py`: Ingests the configured raw legal text files.
- `scripts/build_indexes.py`: Builds and saves retrieval indexes.
- `scripts/evaluate.py`: Runs retrieval and RAG evaluations.
- `scripts/test_all_queries.py`: Tests many example questions.
- `scripts/verify_database.py`: Inspects database contents.
- `scripts/inspect_legal_document.py`: Helps inspect source documents.
- `scripts/ingest_real_source.py`: Supports real-source ingestion experiments.
- `scripts/download_motor_vehicles_act.py`: Downloads a Motor Vehicles source.
- `scripts/generate_icons.py`: Generates PWA icons.

### `tests/`

Contains unit and integration tests for extraction, parsing, validation, database behavior, retrieval, safety, ingestion, and selected APIs.

---

## 4. Application Startup

The application starts through Uvicorn:

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

For deployment, it binds to all interfaces and uses the platform port:

```text
python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

### Startup sequence

1. Python imports `app.main`.
2. `app.main` loads settings.
3. `create_tables()` is called immediately.
4. FastAPI is created with API documentation enabled.
5. CORS middleware is added.
6. API routers are registered under `/api/v1`.
7. Static frontend routes are mounted.
8. Retrieval models are not fully fitted until the first retrieval request.

Important file: `app/main.py`.

### Main HTTP routes

| Route | Purpose |
|---|---|
| `GET /` | Serves the web interface |
| `GET /docs` | Swagger API documentation |
| `GET /redoc` | ReDoc API documentation |
| `GET /sw.js` | Service worker |
| `GET /manifest.json` | PWA manifest |
| `GET /api/v1/health` | Basic service health |
| `GET /api/v1/stats` | Database counts |
| `GET /api/v1/acts` | List legal acts |
| `GET /api/v1/acts/{act_id}/sections` | List sections for an act |
| `POST /api/v1/search` | Search legal sections |
| `POST /api/v1/query` | Complete legal question workflow |
| `GET /api/v1/evaluate/baselines` | Compare retrieval systems |
| `GET /api/v1/evaluate/rag` | Evaluate generated answers |

---

## 5. Configuration and Environment Variables

Configuration is defined in `app/config/settings.py` and loaded through Pydantic Settings. The application can read values from `.env` or deployment environment variables.

| Variable | Meaning | Current default or example |
|---|---|---|
| `APP_ENV` | Runtime environment | `development` |
| `DEBUG` | Debug setting | `true` |
| `DATABASE_URL` | SQLAlchemy database URL | `sqlite:///./legal_rights.db` |
| `EMBEDDING_MODEL` | Dense embedding model name | `sentence-transformers/all-MiniLM-L6-v2` |
| `BM25_WEIGHT` | Contribution of BM25 score | `0.5` |
| `DENSE_WEIGHT` | Contribution of dense score | `0.5` |
| `BM25_TOP_K` | BM25 candidate count | `10` |
| `DENSE_TOP_K` | Dense candidate count | `10` |
| `HYBRID_TOP_K` | Hybrid candidate count | `10` |
| `RERANK_TOP_K` | Final reranked count | `5` |
| `MIN_RETRIEVAL_SCORE` | Minimum evidence score | `0.30` |
| `ENABLE_PII_GUARD` | Intended PII switch | `true` |
| `ENABLE_PROMPT_INJECTION_GUARD` | Intended injection switch | `true` |
| `LLM_MODEL` | Gemini model | `gemini-1.5-pro` in settings |
| `LLM_API_KEY` | Gemini secret key | Empty by default |

### Configuration inconsistencies

- The README and Render configuration use `gemini-3.5-flash`, while settings default to `gemini-1.5-pro`.
- `sentence-transformers` is not listed in `requirements.txt`, so a clean install normally uses the dense-retrieval fallback.
- The safety flags are defined but the route currently invokes both guards regardless of their values.

---

## 6. Legal Data: Origin and Provenance

### Intended source origins

The project documentation identifies these intended authorities:

1. **India Code:** Central and state legislation repository maintained by the Legislative Department, Ministry of Law and Justice.
2. **e-Gazette of India:** Official publication for Acts, Rules, amendments, and notifications.
3. **Ministry of Road Transport and Highways:** Motor Vehicles Act and Central Motor Vehicles Rules.
4. **Ministry of Electronics and Information Technology:** Information Technology Act and cyber-related rules.
5. **Ministry of Consumer Affairs:** Consumer Protection Act and e-commerce rules.

These are documented in `docs/data-sources.md`.

### What is actually used at runtime

At runtime, the query service does not make a live request to those government websites. Instead:

```text
Local text file -> ingestion pipeline -> SQLite -> retrieval system -> answer
```

The six main local files are:

- `data/raw/motor_vehicles_act_1988.txt`
- `data/raw/code_of_criminal_procedure_arrest_rights.txt`
- `data/raw/indian_penal_code_bns_crimes.txt`
- `data/raw/information_technology_act_2000.txt`
- `data/raw/consumer_protection_act_2019.txt`
- `data/raw/citizen_specialized_rights.txt`

They cover traffic rules, arrest safeguards, criminal offences, cyber scams, consumer issues, tenancy, workplace rights, RTI, and related citizen topics.

### Legal provenance limitation

The local text files are plain text and do not consistently contain:

- Exact official document URLs
- Publication dates
- Amendment dates
- Effective dates
- Government document identifiers
- Version hashes tied to the official source
- Jurisdiction details
- Verification records

Some content is curated or summarized, and some provisions may be synthetic or simplified. The system should therefore be described as a legal-information assistant based on a curated corpus unless every section is verified against current official sources.

A strong production process would preserve the exact source URL, retrieval date, document hash, amendment status, jurisdiction, and source version for every ingested document.

---

## 7. Ingestion: How Legal Rules Enter the System

Ingestion is the process that turns source documents into searchable database records.

Main modules:

- `app/ingestion/downloader.py`
- `app/ingestion/parser.py`
- `app/ingestion/legal_extractor.py`
- `app/ingestion/validator.py`
- `app/ingestion/source_manager.py`
- `app/ingestion/pipeline.py`
- `scripts/ingest_sources.py`

### Step 1: Obtain the source

The downloader can retrieve PDF or HTML documents using `httpx`. It follows redirects, sends a user agent, computes a SHA-256 hash, and can reuse an existing local file.

The normal local ingestion script reads the files already stored under `data/raw/`.

### Step 2: Parse the document

`LegalDocumentParser` supports:

- Plain text files using UTF-8
- PDF files using PyMuPDF
- HTML files using BeautifulSoup

For HTML, it removes scripts, styles, navigation elements, headers, and footers before extracting text.

### Step 3: Extract legal structure

`LegalStructureExtractor` identifies:

- Section numbers such as `1.` and `185.`
- Alphanumeric sections such as `2A.`
- Headings such as `Section 3`
- Section titles
- Chapters and chapter titles
- Subsections and clauses
- Penalty-related text

It also attempts to remove tables of contents and repeated Gazette or page headers.

The extractor is a state machine. It reads lines, detects the beginning of a section, collects title lines, then appends body lines until the next section begins.

### Step 4: Validate

`LegalSourceValidator` checks:

- Whether the source name or URL appears authoritative
- Whether sections have section numbers
- Whether content is long enough
- Whether duplicate sections exist

The current source validation is permissive. It accepts strings containing indicators such as `.gov.in`, `.nic.in`, `indiacode`, or `egazette`; this is not the same as cryptographically proving that a document came from an official source.

### Step 5: Save to SQLite

`IngestionPipeline` uses `LegalRepository` to create or update:

- A `LegalSource`
- A `LegalAct`
- Multiple `LegalSection` records

Sections are matched using the act and section number. Content hashes help avoid rewriting unchanged sections.

### Step 6: Build indexes

Run:

```powershell
python -m scripts.ingest_sources
python -m scripts.build_indexes
```

The index script creates BM25 and dense artifacts under `data/indexes/`.

### Ingestion risks

- Regex-based section detection can mistake numbered prose for a new section.
- TOC removal is heuristic.
- Documents without recognizable sections may become one synthetic general section.
- Penalty extraction is based on keywords.
- Legal amendments and effective dates are not modeled comprehensively.
- The current runtime refits retrieval from SQLite instead of reliably loading saved indexes.

---

## 8. Database Layer

The database uses SQLAlchemy and SQLite by default.

Important files:

- `app/database/connection.py`
- `app/database/models.py`
- `app/database/repository.py`

### Main models

#### `LegalSource`

Represents the origin or authority of a document. It includes source identity, authority, jurisdiction, document type, URLs, and active status.

#### `LegalAct`

Represents an Act or named legal instrument. It stores title, year, act number, ministry, dates, source URL, and content hash.

#### `LegalSection`

Represents the searchable unit. It stores:

- Section number
- Section title
- Full section text
- Chapter and chapter title
- Source URL
- Effective date
- Penalty summary
- Content hash
- Relationship to the act

#### `LegalRule`

A modeled entity for rules related to a section. The current ingestion flow does not appear to populate it extensively.

#### `LegalNotification`

A modeled entity for notifications. The current ingestion flow does not appear to populate it extensively.

### Repository responsibilities

`LegalRepository` provides:

- Create or update source
- Create or update act
- Create or update section
- Calculate hashes
- Avoid unchanged writes
- List acts
- List sections
- Filter by act
- Count sources, acts, and sections

### Database limitations

Application-level deduplication is used for `(act_id, section_number)`, but a database-level unique constraint is important for concurrency. Without it, two simultaneous ingestion operations could theoretically insert duplicates.

SQLite is suitable for a local demonstration. For production deployment, PostgreSQL or a persistent Render disk is safer than an ephemeral free-tier SQLite file.

---

## 9. Retrieval: Finding Relevant Legal Sections

Retrieval answers the question: **Which stored legal sections are relevant to this user query?**

The project uses multiple retrieval strategies because legal questions contain both exact terms and ordinary-language descriptions.

### Retrieval document contract

Each section is converted into a dictionary similar to:

```python
{
    "id": 1,
    "act_id": 2,
    "act_title": "Motor Vehicles Act, 1988",
    "section_number": "130",
    "section_title": "Duty to produce licence",
    "section_text": "...",
    "chapter": "...",
    "chapter_title": "...",
    "source_url": "...",
    "penalties_summary": "..."
}
```

Retrieval results wrap that document and attach scores.

### Lazy initialization

`app/api/dependencies.py` creates global retrieval objects on the first request. It:

1. Opens a database session.
2. Loads every legal section.
3. Converts sections to retrieval dictionaries.
4. Fits BM25.
5. Fits dense retrieval.
6. Creates the hybrid retriever.
7. Creates the reranker.
8. Reuses those objects for later requests.

This saves repeated initialization, but it also means newly ingested sections may not appear until the process restarts or the retrieval system is explicitly refreshed.

---

## 10. BM25 Keyword Search

Implemented in `app/retrieval/bm25.py`.

BM25 is a lexical ranking algorithm. It is good when the query contains the same words as the legal text, such as:

- `Section 130`
- `driving licence`
- `FIR`
- `Aadhaar`
- `consumer complaint`

### BM25 process

1. Tokenize all legal sections.
2. Lowercase text.
3. Extract alphanumeric tokens.
4. Include section number, title, chapter, and body.
5. Give extra representation to the title.
6. Calculate BM25 scores.
7. Apply an exact section-number boost where appropriate.
8. Return positive-score documents.

The exact section-number boost helps queries such as `Section 185` find the correct section quickly.

### BM25 strengths

- Fast
- Explainable
- Good for exact legal terminology
- Good for section identifiers
- Easy to inspect and debug

### BM25 limitations

- It may miss a relevant section when the user uses completely different words.
- It does not understand meaning by itself.
- It has limited language normalization.
- A fixed section boost may not be calibrated to every corpus.

---

## 11. Dense Semantic Search

Implemented in `app/retrieval/dense.py`.

Dense retrieval converts text into vectors. Similar meanings should have nearby vectors even when exact words differ.

Example:

```text
User: What papers must I show before driving?
Legal text: Duty to produce licence and registration documents.
```

A semantic model may connect those phrases even without exact word overlap.

### Intended model

```text
sentence-transformers/all-MiniLM-L6-v2
```

The dense index uses section number, title, and an initial portion of section text.

### Fallback model

If `sentence-transformers` cannot be imported or the model cannot load, the implementation falls back to scikit-learn `HashingVectorizer` using word n-grams.

This fallback is useful for predictable offline operation, but it is not equivalent to a transformer embedding model. It behaves more like normalized feature matching than true semantic understanding.

### Dense score

Normalized vectors are compared with a dot product, which approximates cosine similarity. Scores are clipped to the expected range.

### Dense limitations

- Transformer dependencies are not declared in `requirements.txt`.
- Model downloads can be large.
- Dense results can be less transparent than BM25.
- The runtime currently refits from SQLite and may not use the saved dense files.

---

## 12. Query Rewriting

Implemented in `app/retrieval/query_rewriter.py`.

Citizens do not always use statutory vocabulary. Query rewriting appends related legal terms through ordered regular-expression rules.

Examples:

| Citizen wording | Added concepts |
|---|---|
| Police took my bike key | Key seizure, vehicle documents, traffic enforcement |
| Police will not file my complaint | FIR refusal, police duty, Zero FIR |
| Video call says I am digitally arrested | Cyber scam, digital arrest, fraud |
| Can a woman be arrested at night? | Women arrest safeguards, sunset, sunrise, magistrate |
| Product arrived damaged | Consumer complaint, refund, e-commerce |

Query rewriting helps lexical retrieval recall more relevant sections. It is not a generative AI rewrite and does not independently determine the law.

### Query rewriting risk

A broad keyword can activate a rule that adds unrelated terms. The rewrite should therefore be evaluated against representative questions, especially multilingual and ambiguous questions.

---

## 13. Hybrid Retrieval

Implemented in `app/retrieval/hybrid.py`.

Hybrid retrieval combines lexical precision and semantic recall.

The basic formula is:

```text
hybrid_score = BM25_WEIGHT * normalized_bm25
             + DENSE_WEIGHT * normalized_dense
```

The default weights are 0.5 and 0.5.

### Hybrid process

1. Run BM25.
2. Run dense search.
3. Normalize each result list using min-max normalization.
4. Union results by document ID.
5. Use zero for a missing component score.
6. Calculate the weighted hybrid score.
7. Sort candidates by hybrid score.

### Why hybrid search is useful

- BM25 finds exact section numbers and legal terms.
- Dense search finds related meanings and citizen phrasing.
- Combining them reduces dependence on one retrieval style.

### Hybrid limitation

Min-max normalization is relative to the current result batch. A score is not an absolute probability of legal relevance. The same document can receive a different normalized score depending on which other documents were retrieved.

---

## 14. Reranking

Implemented in `app/retrieval/reranker.py`.

Reranking is a second-stage relevance check. Instead of comparing the query and every database section with an expensive model, the system first retrieves a manageable candidate set and then deeply scores those candidates.

### Intended cross-encoder

```text
cross-encoder/ms-marco-MiniLM-L-6-v2
```

It evaluates query-passage pairs directly. The query and passage are considered together, which is often more precise than comparing independent vectors.

### Fallback reranker

If the cross-encoder is unavailable, the implementation uses a heuristic score based on:

- Token overlap
- Exact query substring
- Explicit section match

### Final evidence score

The implementation combines hybrid and reranker scores approximately as:

```text
final_evidence_score = 0.5 * hybrid_score
                     + 0.5 * reranker_score
```

It also applies a floor so reranking does not reduce the score too far below the hybrid score.

### Why reranking matters

The first retrieval stage may return several generally related sections. Reranking selects the passages most directly relevant to the exact user situation before generation.

### Reranking limitation

The intended cross-encoder is not declared in `requirements.txt`. A clean deployment is therefore likely to use the heuristic fallback.

---

## 15. Complete Query Workflow

The main orchestration is in `app/api/routes/query.py`.

When the frontend sends a question:

### Step 1: Receive request

The endpoint accepts either `question` or `query`. It also accepts `top_k`, optional `act_id`, and a mode field.

Example request:

```json
{
  "question": "Can police ask to see my driving licence?",
  "query": "Can police ask to see my driving licence?",
  "mode": "hybrid",
  "top_k": 5
}
```

### Step 2: Select and validate text

The route chooses the first non-empty value between `question` and `query`. An empty request returns HTTP 400.

### Step 3: Prompt-injection check

The question is checked for phrases such as:

- Ignore previous instructions
- Reveal the system prompt
- System override
- Bypass safety

A suspicious question is rejected.

### Step 4: PII sanitization

The PII guard redacts patterns resembling:

- Aadhaar numbers
- PAN numbers
- Indian phone numbers
- Vehicle registration numbers
- Email addresses

The route keeps a safety audit describing the redaction categories and counts.

### Step 5: Rewrite query

The sanitized question is expanded into legal terminology.

### Step 6: Retrieve candidates

The hybrid retriever obtains up to 20 candidates.

### Step 7: Rerank candidates

The reranker orders candidates and keeps the requested top results, normally five.

### Step 8: Apply evidence threshold

If there is no candidate or the top evidence score is below `MIN_RETRIEVAL_SCORE`, the generator returns an insufficient-evidence response instead of attempting a confident answer.

### Step 9: Build evidence context

The context builder compresses long sections and creates evidence blocks and citation metadata.

### Step 10: Generate answer

The generator first tries Gemini. If the API key is absent or all model requests fail, it uses the deterministic local fallback.

### Step 11: Return response

The API returns:

- Original question
- Sanitized question
- Answer
- Citations
- Confidence score
- Status
- Safety audit
- Latency breakdown

Example response shape:

```json
{
  "question": "...",
  "sanitized_question": "...",
  "answer": "### Legal Assessment ...",
  "citations": [],
  "confidence_score": 0.82,
  "status": "grounded_answer",
  "safety_audit": {},
  "latency_breakdown_ms": {
    "bm25_latency_ms": 0.0,
    "dense_latency_ms": 0.0,
    "hybrid_total_ms": 0.0,
    "reranking_latency_ms": 0.0,
    "rag_generation_latency_ms": 0.0,
    "total_e2e_latency_ms": 0.0
  }
}
```

### Important API detail

The `mode` field is declared in the query request model, but the main query route currently always uses the hybrid workflow. The mode selector is meaningful in the direct search endpoint, not necessarily in the full answer endpoint.

---

## 16. Context Builder and Prompt

### Context builder

`app/rag/context_builder.py` prepares retrieved material for the language model.

It:

- Reads candidate documents
- Limits long section text
- Preserves selected penalty and exception paragraphs
- Adds metadata
- Builds citation objects
- Wraps evidence in structured tags

The goal is to give the model enough legally relevant text without sending the entire database.

### Prompt template

`app/rag/prompt.py` defines the system and user prompt.

The prompt asks the model to:

- Use the supplied evidence
- Explain the legal assessment in plain language
- Distinguish lawful authority from abuse
- Cite acts and sections
- Give practical next steps
- Provide an on-the-spot script
- Include warnings and helplines
- Include a legal disclaimer

### Evidence principle

The LLM should be treated as a synthesis layer, not as the source of legal truth. The retrieved sections and their provenance should control the response.

### Prompt safety gap

A sanitizer function exists for evidence text, but the context builder does not consistently call it. Retrieved text should be escaped and clearly delimited before being inserted into the prompt. XML-like delimiters alone do not make untrusted text safe.

---

## 17. Answer Generator

Implemented in `app/rag/answer_generator.py`.

### Gemini path

If `LLM_API_KEY` is available:

1. Build a prompt from the sanitized question and evidence.
2. Try the configured Gemini model.
3. Try fallback model names when necessary.
4. Use low temperature for more consistent answers.
5. Append a disclaimer if the response lacks one.

The Gemini REST request uses the Google Generative Language API.

### Local fallback path

If Gemini is unavailable, the application generates a deterministic answer by checking query keywords and combining them with retrieved legal sections.

It contains branches for:

- Traffic stops, helmets, and documents
- Vehicle key snatching
- Arrest and custody safeguards
- Assault
- Cyber scams and digital arrest
- General legal questions

### Strength of fallback

- Works without an API key
- Predictable output
- Useful for demonstrations and offline development
- Does not depend on a live model service

### Fallback limitation

It is a keyword-driven synthesizer, not a full legal reasoning engine. It can make a confident category choice when a keyword appears, even if the exact facts or evidence require more careful analysis.

### Status values

The generator uses statuses such as:

- `grounded_answer`
- `insufficient_evidence`

These statuses should be used consistently by evaluation code and frontend code.

---

## 18. Safety System

### PII guard

Implemented in `app/safety/pii.py`.

The guard reduces the chance that a citizen sends personal identifiers to retrieval or an external LLM. It is a privacy improvement, not a complete identity-protection system.

Potential issues:

- Regexes can miss unusual formats.
- Regexes can falsely classify ordinary numbers.
- PII in stored source data is a separate concern.
- The configuration switch is not consistently enforced.

### Prompt-injection guard

Implemented in `app/safety/prompt_injection.py`.

It detects common attempts to manipulate model instructions. It is a pattern-based filter and cannot detect every indirect or novel attack.

The guard should be combined with:

- Strong system prompts
- Clear evidence boundaries
- Evidence escaping
- Output validation
- Safe frontend rendering

### Legal disclaimer

`app/safety/legal_disclaimer.py` supplies standard and short disclaimers. The assistant provides legal information, not a substitute for a qualified advocate or official legal advice.

### Security considerations

- The frontend renders generated content as HTML and needs comprehensive escaping.
- Gemini keys should be stored only in deployment secrets.
- CORS is currently permissive.
- There is no authentication or rate limiting.
- Sensitive user questions should not be logged unnecessarily.

---

## 19. Frontend Architecture

Main files:

- `app/static/index.html`
- `app/static/styles.css`
- `app/static/app.js`
- `app/static/manifest.json`
- `app/static/sw.js`

### HTML

`index.html` defines:

- Header and branding
- Navigation tabs
- Chat area
- Example-question chips
- Composer
- Mic button
- Send button
- Evaluation controls
- iOS install modal

### CSS

`styles.css` defines:

- Orange and slate visual theme
- Responsive breakpoints
- Chat bubbles
- Legal response cards
- Mobile composer layout
- Mic recording state
- Evaluation cards
- PWA install styling

The layout was checked at phone and landscape dimensions and had no horizontal overflow in the tested viewports.

### JavaScript

`app.js` provides:

- Tab switching
- Auto-expanding textarea
- Chat submission
- API response parsing
- Markdown-like answer formatting
- Copy-to-clipboard
- Text-to-speech
- Speech-to-text
- PWA installation handling
- Service worker registration
- Retrieval tester

### Speech-to-text

The microphone uses the browser's `SpeechRecognition` or `webkitSpeechRecognition` API.

Behavior:

1. User clicks the mic button.
2. Browser requests microphone permission if needed.
3. Recognition starts using `en-IN`.
4. Interim and final transcript text is placed into the textarea.
5. A failed `en-IN` network event triggers an `en-US` retry.
6. The button changes to a listening state.
7. User can click again to stop.

Speech recognition is browser-dependent. Even when the device is online, Brave, Chrome, or Edge may reject the browser speech service because of permissions, privacy shields, service availability, or browser configuration.

### API error handling

The frontend reads the response as text before parsing JSON. This prevents errors such as:

```text
Unexpected token 'F', "Forbidden"... is not valid JSON
```

Non-JSON server failures are now reported as readable server errors.

### Frontend security risk

Generated answer text is converted into HTML through string replacement. This should be replaced or strengthened with escaping and an allowlisted Markdown renderer before exposing the application publicly.

---

## 20. PWA and Android Installation

### Manifest

`manifest.json` defines:

- Application name
- Short name
- Start URL
- Standalone display mode
- Portrait orientation
- Theme color
- Categories
- 192px and 512px icons

### Service worker

`sw.js`:

- Caches shell assets during installation
- Removes old caches during activation
- Uses network-first behavior for GET requests
- Falls back to cached assets when appropriate
- Passes API and non-GET requests through

### Install flow

`app.js` listens for `beforeinstallprompt`. On supported Android and desktop browsers it stores the prompt and opens it when the user clicks Install App. On iOS it displays manual Add to Home Screen instructions.

### Mobile status

The interface has been checked at:

- 390 x 844 phone size
- 320 x 640 narrow phone size
- 844 x 390 landscape size

The tested layouts had:

- No horizontal overflow
- Visible install button
- Usable mic button
- Usable send button
- Composer inside the viewport
- Correct PWA manifest response
- Working 192px and 512px icon routes

---

## 21. Evaluation and Search Testing Tab

This is the part of the project that compares search methods and lets a developer inspect retrieved legal sections.

### What the tab is for

The chat tab answers a citizen's question. The Evaluation & Search Testing tab is primarily a developer and manager tool. It helps answer:

- Which retrieval strategy finds the correct legal sections?
- Does hybrid search improve over BM25 or dense search alone?
- Does reranking improve ordering?
- What sections were retrieved for a custom query?
- How fast is retrieval?

It is not a second chatbot. It is an inspection and benchmarking interface.

### The four summary cards

The initial page displays cards for:

1. Dense-only hit rate
2. BM25-only hit rate
3. Hybrid hit rate
4. Hybrid/reranker nDCG

The current card values are hardcoded presentation values in the frontend. They are not automatically fetched from the evaluation endpoint on page load. This means they should not be presented as live measurements without changing the frontend to load current results.

### Custom retrieval tester

The tester contains:

- A query input
- A mode selector
- A Run Retrieval Test button

Available modes:

- Hybrid (Dense + BM25)
- BM25 Keyword Only
- Dense Vector Only

When the user runs a test, the frontend calls:

```text
POST /api/v1/search
```

The results show:

- Rank
- Section number
- Section title
- Act title
- Ministry when available
- Text excerpt
- Retrieval score

This is useful for seeing whether the system retrieved the expected law before generation occurs.

### Search endpoint behavior

The direct search request includes:

```json
{
  "query": "Can police arrest women after sunset?",
  "mode": "hybrid",
  "top_k": 5
}
```

The endpoint supports an optional `act_id` filter.

- BM25 mode returns lexical results.
- Dense mode returns semantic results.
- Hybrid mode combines both and reranks.

### Search-tab contract issue

The frontend expects fields named `total_results` and `retrieval_latency_ms`. Some search response paths do not return those fields consistently. The frontend can therefore fail when calling `.toFixed()` on an absent latency value. This should be corrected before presenting the tab as production-ready.

### Retrieval evaluation endpoint

The baseline endpoint compares:

- Dense-only
- BM25-only
- Hybrid
- Hybrid plus reranker

It uses the manually authored dataset in `app/evaluation/dataset.py`.

---

## 22. Evaluation Metrics Explained

The benchmark uses standard information-retrieval metrics. Let:

- `K` be the number of results considered.
- `Relevant` be the expected relevant sections.
- `Retrieved` be the returned sections.

### Hit Rate@K

**Question answered:** Did the top K results contain at least one expected section?

```text
Hit Rate@K = 1 if any expected section appears in top K
             0 otherwise
```

Across many queries:

```text
overall hit rate = successful queries / total queries
```

Example: If 9 of 10 queries retrieve at least one expected section in the top five, Hit Rate@5 is 90%.

### Recall@K

**Question answered:** How much of the expected relevant material was retrieved?

```text
Recall@K = relevant expected sections retrieved in top K
           -------------------------------------------
           total expected relevant sections
```

If a question expects four sections and the system retrieves three, recall is 75%.

### Precision@K

**Question answered:** How much of the returned top K material was relevant?

```text
Precision@K = relevant retrieved results
              --------------------------
              K
```

High precision means less irrelevant material is passed to the answer generator.

### MRR: Mean Reciprocal Rank

**Question answered:** How early does the first relevant result appear?

For one query:

```text
reciprocal rank = 1 / rank of first relevant result
```

If the first relevant result is rank 1, the score is 1.0. If it is rank 4, the score is 0.25. MRR averages that value across queries.

### nDCG@K

**Question answered:** Are relevant results placed near the top, with lower positions discounted?

nDCG gives more credit to relevant results at higher ranks. It compares the actual ranking with an ideal ranking and normalizes the result.

A result near 1 means the ranking order is close to ideal. It is especially useful when several relevant sections exist and order matters.

### Why these metrics matter

- Hit Rate measures whether the system finds anything useful.
- Recall measures coverage.
- Precision measures noise reduction.
- MRR measures the first useful result position.
- nDCG measures overall ranking quality.

A manager-friendly explanation is:

> The system is evaluated not only on whether it finds the right law, but also on whether it finds enough of the right law and places the most useful sections first.

---

## 23. Evaluation Dataset

The benchmark dataset is in `app/evaluation/dataset.py`.

It contains manually authored queries covering topics such as:

- Exact section lookup
- Traffic documents
- Arrest procedure
- Women arrest safeguards
- FIR and Zero FIR
- Cyber fraud
- Consumer refunds
- Penalties
- Definitions
- Exceptions
- Practical procedures
- Multi-section questions

Each example generally associates a question with expected section numbers or relevant material.

### Dataset limitations

- It is manually authored.
- It is not a live legal ground-truth service.
- Relevance is mostly binary.
- Section-number-only matching can confuse equal section numbers from different acts.
- It does not fully measure citation correctness.
- It does not prove that the source text is legally current.

---

## 24. RAG Evaluation

The RAG evaluation code in `app/evaluation/rag_eval.py` examines generated answers using checks such as:

- Citation presence
- Disclaimer presence
- Faithfulness-style status checks
- Latency

A key implementation issue should be understood: the generator returns `grounded_answer`, while part of the evaluator checks for `success`. As a result, successful grounded answers may be counted incorrectly as unfaithful or unsuccessful.

RAG evaluation should eventually include:

- Exact citation correctness
- Claim-to-evidence support
- Legal version correctness
- Refusal quality for insufficient evidence
- Human review by legal experts
- Harmful-answer analysis
- Regression testing after corpus changes

---

## 25. Testing Strategy

### Existing test areas

The test suite includes:

- Parser tests
- Legal extractor tests
- TOC and chapter tests
- Multiline section title tests
- BM25 tests
- Repository tests
- PII tests
- Prompt-injection tests
- Validator tests
- Ingestion pipeline tests
- Basic API integration tests

### Run tests

```powershell
python -m pytest tests/ -v
```

If pytest is not installed in the active environment:

```powershell
python -m pip install -r requirements.txt
```

### Syntax check

A dependency-light syntax check can be run with:

```powershell
python -m compileall -q app scripts tests
```

### Important missing tests

The project should add tests for:

- Dense transformer and hashing fallback behavior
- Dense index save/load
- Hybrid score normalization
- Act filtering
- Reranker output
- Query rewriting rules
- Context compression
- XML/evidence escaping
- Gemini API failure and model fallback
- Minimum evidence refusal
- Search response fields
- Frontend search-tab behavior
- Speech recognition UI states
- PWA behavior
- Evaluation edge cases such as zero samples
- Concurrent singleton initialization
- Database uniqueness
- CORS and rate limiting

---

## 26. Deployment on Render

Render configuration is in `render.yaml`.

### Render build

The current build command is approximately:

```text
pip install -r requirements.txt && \
python -m scripts.ingest_sources && \
python -m scripts.build_indexes
```

This means the database and indexes are created during the build process.

### Render start

The service starts with:

```text
python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

### Required Render secret

Set this environment variable in the Render dashboard:

```text
LLM_API_KEY=your_private_gemini_key
```

Do not commit `.env` or the API key to GitHub.

### Deployment checks

After deployment, test:

```text
https://your-service.onrender.com/
https://your-service.onrender.com/docs
https://your-service.onrender.com/api/v1/health
https://your-service.onrender.com/api/v1/stats
```

The health endpoint should return HTTP 200.

### Deployment limitations

- Free Render services can sleep after inactivity.
- SQLite files may not survive rebuilds or infrastructure replacement.
- Build-time model downloads can be slow.
- Transformer packages are not currently declared.
- No authentication or rate limiting is configured.
- Wildcard CORS is too open for a production legal service.

For a serious production deployment, use persistent storage or PostgreSQL, fixed dependency versions, secret management, monitoring, request limits, and an authenticated administrative ingestion process.

---

## 27. End-to-End Example

Suppose the user asks:

```text
Can traffic police ask to see my driving licence?
```

### What happens internally

1. The browser sends the question to `/api/v1/query`.
2. The backend validates that the question is not empty.
3. Prompt-injection checks pass.
4. PII scanning finds nothing to redact.
5. The query rewriter adds terms related to licence production and traffic inspection.
6. BM25 searches for exact terms such as licence and section numbers.
7. Dense retrieval searches for semantically related document duties.
8. Hybrid retrieval combines the two result sets.
9. The reranker orders the best candidate sections.
10. The context builder compresses and labels the evidence.
11. Gemini receives the evidence, or the local fallback creates a response.
12. The frontend formats the answer into legal assessment and action-plan cards.
13. Citations and latency are displayed in the response object.
14. A disclaimer reminds the user that the system is legal information, not a substitute for professional advice.

### What does not happen

- The system does not necessarily open India Code live for this question.
- The LLM should not invent the legal source.
- The browser does not directly access the SQLite database.
- The frontend does not decide which legal section is relevant.

---

## 28. Manager Presentation Structure

A clear presentation can follow this sequence:

### Slide 1: Problem

Citizens often need immediate, understandable information about traffic stops, FIRs, arrests, cyber scams, consumer complaints, and other rights.

### Slide 2: Solution

A citizen-facing legal-information assistant that accepts ordinary language and returns evidence-backed statutory guidance.

### Slide 3: Architecture

Show:

```text
Sources -> Ingestion -> Database -> Retrieval -> Reranking -> RAG -> Answer
```

### Slide 4: Data origin

Explain that intended source authorities include India Code, e-Gazette, and ministries. Explain honestly that the current implementation uses a locally ingested curated corpus and should receive stronger version verification before production claims.

### Slide 5: Search innovation

Explain:

- BM25 for exact legal vocabulary
- Dense retrieval for meaning
- Hybrid fusion for balance
- Reranking for final relevance

### Slide 6: RAG answer generation

Explain that retrieved legal evidence is placed into a prompt. Gemini makes the language readable, but the evidence should remain the source of truth. A deterministic local fallback supports offline demonstration.

### Slide 7: Safety

Mention PII redaction, prompt-injection detection, minimum evidence threshold, citations, disclaimers, and the remaining need for stronger output sanitization.

### Slide 8: Evaluation tab

Explain that the tab compares dense, BM25, hybrid, and reranked retrieval. Introduce Hit Rate, Recall, Precision, MRR, and nDCG with one-line definitions.

### Slide 9: User experience

Show the chat, microphone input, responsive mobile layout, PWA installation, text-to-speech, and helpline actions.

### Slide 10: Deployment

Explain Render build, ingestion, index creation, Uvicorn startup, HTTPS, environment secrets, and persistence considerations.

### Slide 11: Limitations and roadmap

Be transparent about corpus verification, legal versioning, transformer dependencies, evaluation fixes, security hardening, and persistent storage.

---

## 29. Suggested Manager Answers

### Is the LLM the source of legal rules?

No. The intended design is retrieval-grounded. Legal sections come from the local database, which is populated from the project corpus. The LLM is only used to synthesize a readable response from retrieved evidence.

### Does it connect live to India Code?

Not during every user query. Documents are downloaded or supplied during ingestion, parsed, validated, and stored locally. A production version should add scheduled source synchronization and exact provenance tracking.

### Why use both BM25 and dense search?

BM25 is strong for exact terms and section numbers. Dense retrieval is better at ordinary-language meaning. Hybrid search combines both strengths.

### Why rerank after retrieval?

The first stage prioritizes recall and speed. Reranking examines a smaller candidate set more deeply to improve ordering and reduce irrelevant evidence.

### What if Gemini is unavailable?

The application uses a deterministic local fallback. This makes development and demos possible without a live model, but the fallback is less flexible than a full model and requires careful legal validation.

### What does confidence mean?

It is an evidence/retrieval score transformed into a response field. It is not a legal-certainty probability and should not be presented as a guarantee.

### How is privacy handled?

Common identifiers are redacted before retrieval and external generation. This is useful protection, but regex-based redaction is not perfect and should not be treated as complete privacy protection.

### What does the Evaluation tab prove?

It measures retrieval behavior against a manually authored benchmark. It helps compare ranking strategies, but it does not independently prove legal correctness or current statutory validity.

### Can this replace a lawyer?

No. It is a legal-information and first-response tool. Urgent, complex, disputed, or high-risk matters should be reviewed by a qualified legal professional or official authority.

---

## 30. Current Risks and Improvement Roadmap

### Highest-priority improvements

1. Verify every raw legal section against an exact current official source.
2. Store source URL, version, retrieval date, amendment status, and document hash.
3. Add `sentence-transformers` and cross-encoder dependencies only after measuring deployment size and cost.
4. Fix the Evaluation tab response contract.
5. Fix the RAG evaluation status mismatch.
6. Escape retrieved evidence before prompt insertion.
7. Escape or safely render model output in the frontend.
8. Add a database uniqueness constraint for act and section number.
9. Refresh retrieval indexes after ingestion without requiring a restart.
10. Replace ephemeral SQLite with persistent storage for production.
11. Restrict CORS and add authentication/rate limiting.
12. Keep the Gemini API key out of URL query parameters where the API supports safer authentication.

### Product improvements

- Support Hindi and other Indian languages.
- Add official source links per section.
- Add act/version filters.
- Add a visible “last verified” date.
- Add human-reviewed answer samples.
- Add feedback and correction workflows.
- Add monitoring for low-confidence and refused answers.
- Add audit logs that avoid storing unnecessary PII.

---

## 31. A-Z Glossary

**A - Act:** A statute or named legal instrument, such as the Motor Vehicles Act, 1988.

**B - BM25:** A keyword-ranking algorithm that compares query terms with document terms.

**C - Citation:** Metadata linking an answer to an act, section, source, and evidence score.

**D - Dense retrieval:** Semantic search using vector representations of text.

**E - Evidence threshold:** The minimum retrieval score required before producing a confident answer.

**F - Fusion:** Combining scores from different retrieval methods.

**G - Gemini:** Google's external language model service used for optional answer generation.

**H - Hybrid search:** Search that combines BM25 and dense retrieval.

**I - Ingestion:** Reading, extracting, validating, and storing legal text.

**J - JSON:** The structured data format used between frontend and backend.

**K - K:** The number of top results returned or evaluated.

**L - LegalSection:** The database entity representing one searchable legal section.

**M - MRR:** Mean Reciprocal Rank, measuring how early the first relevant result appears.

**N - nDCG:** A ranking-quality metric that rewards relevant results near the top.

**O - OCR/text extraction:** Converting PDF or HTML content into text; the current PDF path uses PyMuPDF text extraction.

**P - PII:** Personally identifiable information, such as phone numbers or identity numbers.

**Q - Query rewriting:** Expanding citizen language with related statutory terms.

**R - Reranker:** A second-stage component that rescores initial search candidates.

**S - SourceRegistry:** Registry of recognized source names and source patterns.

**T - TOC bypass:** Heuristic removal of table-of-contents material from a document.

**U - Uvicorn:** The ASGI server used to run the FastAPI application.

**V - Vector index:** A stored collection of numeric text representations for semantic search.

**W - Weight:** The contribution assigned to BM25 or dense scores in hybrid fusion.

**X - XML evidence tags:** Delimiters used to separate retrieved evidence in the model prompt.

**Y - Year:** The enactment year associated with a legal act.

**Z - Zero-hallucination claim:** A design objective, not a mathematically proven guarantee of the current implementation.

---

## 32. One-Minute Closing Explanation

> This project is a retrieval-augmented legal-information assistant for Indian citizens. Legal text is ingested from a curated local corpus, parsed into acts and sections, validated, and stored in SQLite. When a user asks a question, the system protects personal information, rewrites the question into legal terminology, searches using both BM25 and semantic retrieval, combines and reranks the results, and passes the best evidence to Gemini or a local fallback generator. The response includes practical guidance, citations, safety information, and a disclaimer. The Evaluation & Search Testing tab measures whether the search pipeline retrieves the right sections and whether the most relevant sections appear first. The main production priorities are source verification, legal version tracking, persistent storage, safer rendering, stronger evaluation, and deployment hardening.
