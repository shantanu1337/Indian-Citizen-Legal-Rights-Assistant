# 🛂 Indian Citizen Legal Rights Assistant (ICLR Lawyer)

An authoritative, AI-powered citizen defense and legal guidance assistant built for India. Powered by **Google Gemini 3.5 Flash**, **Hybrid Vector & BM25 Search**, **Cross-Encoder Re-ranking**, and strict anti-hallucination guardrails.

---

## 🌟 Features
- **Empathetic ICLR Lawyer Persona**: Delivers immediate legality assessments (Legal vs. Illegal), exact statutory section citations, step-by-step action plans (scripts to say to officers, evidence to collect, helplines 112/1930/1064), and practical warnings.
- **Comprehensive Indian Statutory Knowledge Base**: Covers 59+ statutory provisions across:
  - *Motor Vehicles Act, 1988* (traffic stops, key snatching illegality, DigiLocker validity, challan rules).
  - *Bharatiya Nyaya Sanhita (BNS) / IPC* (assault, hurt, extortion, self-defense).
  - *Bharatiya Nagarik Suraksha Sanhita (BNSS) / CrPC* (arrest safeguards, D.K. Basu guidelines, Zero FIR, hospital MLC).
  - *Information Technology Act, 2000* (cyber fraud, digital arrest scams, UPI fraud, RBI zero-liability).
  - *Consumer Protection Act, 2019 & Contract Act* (landlord illegal eviction, tenant utility rights, void non-competes).
- **Hybrid Retrieval-Augmented Generation (RAG)**: Dense semantic embeddings (`all-MiniLM-L6-v2`) + BM25 keyword matching + Cross-Encoder re-ranker (`ms-marco-MiniLM-L-6-v2`).
- **Privacy & Safety Guardrails**: Real-time redaction of Aadhaar, PAN, phone numbers, and vehicle registration plates, plus prompt injection protection.
- **Dual-Tab Web Interface**: Orange & White theme with an interactive chat interface and a dedicated Evaluation & IR Benchmark testing dashboard.
- **Interactive Swagger OpenAPI**: Live API exploration at `/docs`.

---

## 📋 Prerequisites
Before setting up on another PC/laptop, ensure you have:
1. **Python 3.10, 3.11, or 3.12** installed.
   - *Windows*: Ensure you check **"Add Python to PATH"** during installation.
2. **Git** (optional, for cloning the repository).
3. An active internet connection for initial model downloads and Gemini API calls.

---

## 🚀 Step-by-Step Installation Guide

### Step 1: Copy or Clone the Project
Transfer the project folder `Indian_Citizen_Legal_Rights_Assistant` to your new computer, or clone it:
```bash
cd Indian_Citizen_Legal_Rights_Assistant
```

---

### Step 2: Create and Activate a Python Virtual Environment

#### On Windows (PowerShell or Command Prompt):
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```
*(If you see an execution policy error in PowerShell, run: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` then activate again).*

#### On macOS / Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```

---

### Step 3: Install Required Dependencies
Install all required Python packages from `requirements.txt`:
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

### Step 4: Configure the Environment Variables (`.env`)
Create or edit the `.env` file in the root folder (`Indian_Citizen_Legal_Rights_Assistant/.env`):

```ini
APP_ENV=development
DEBUG=true
DATABASE_URL=sqlite:///./legal_rights.db

# Retrieval Models & Weights
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
BM25_WEIGHT=0.5
DENSE_WEIGHT=0.5
BM25_TOP_K=10
DENSE_TOP_K=10
HYBRID_TOP_K=10
RERANK_TOP_K=5
MIN_RETRIEVAL_SCORE=0.30

# Safety Guardrails
ENABLE_PII_GUARD=true
ENABLE_PROMPT_INJECTION_GUARD=true

# Google Gemini LLM Settings
LLM_MODEL=gemini-3.5-flash
LLM_API_KEY=your_gemini_api_key_here
```

---

### Step 5: Ingest Legal Sources into SQLite Database
Run the ingestion script to parse and validate the statutory acts into `legal_rights.db`:
```bash
python -m scripts.ingest_sources
```
*Expected Output:*
```text
=== Ingesting Authoritative Legal Sources ===
[OK] Ingested 'Motor Vehicles Act, 1988' -> Status: success, Sections: 23
[OK] Ingested 'Consumer Protection Act, 2019' -> Status: success, Sections: 5
[OK] Ingested 'Information Technology Act, 2000' -> Status: success, Sections: 6
[OK] Ingested 'Code of Criminal Procedure / BNSS' -> Status: success, Sections: 20
Ingestion completed successfully.
```

---

### Step 6: Build BM25 & Dense Search Indexes
Build and serialize the search indexes for instant local retrieval:
```bash
python -m scripts.build_indexes
```
*Expected Output:*
```text
=== Building BM25 and Dense Retrieval Indexes ===
Found 59 sections in database to index.
[OK] BM25 Index built and persisted in 2 ms
[OK] Dense Vector Index built and persisted
All search indexes are fully built and ready.
```

---

### Step 7: Launch the Application Server
Start the FastAPI server:
```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

---

## 🌐 How to Access the Application

Once the server is running, open your web browser:

| Interface | URL | Description |
| :--- | :--- | :--- |
| **💬 Citizen Web App** | [http://127.0.0.1:8000/](http://127.0.0.1:8000/) | Full interactive ICLR Lawyer Chatbot & Evaluation Dashboard |
| **⚡ Swagger API Docs** | [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) | Interactive Swagger UI for testing all REST endpoints |
| **📖 ReDoc Documentation** | [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc) | Clean API reference manual |

---

## 🧪 Testing & Evaluation

### 1. Run Unit & Integration Tests (100% Pass Rate)
```bash
python -m pytest tests/ -v
```

### 2. Run Retrieval & RAG Benchmark Evaluation
Evaluate Hit Rate@5, Recall@5, MRR, nDCG, and Faithfulness across 50+ benchmark scenarios:
```bash
python -m scripts.evaluate
```

---

## 📁 Project Structure
```text
Indian_Citizen_Legal_Rights_Assistant/
├── app/
│   ├── api/                  # FastAPI router endpoints (/query, /search, /acts, /health)
│   ├── config/               # Settings, environment configuration
│   ├── database/             # SQLAlchemy ORM models, repository, DB connection
│   ├── evaluation/           # 50+ benchmark dataset and metrics calculation
│   ├── ingestion/            # Legal extractors, TOC bypass, format parsers
│   ├── rag/                  # Context builder, ICLR Lawyer prompt, Gemini generator
│   ├── retrieval/            # BM25, Dense Vector, Hybrid fusion, Cross-Encoder reranker, Query rewriter
│   ├── safety/               # PII regex redaction, prompt injection detector, disclaimers
│   ├── static/               # Orange & White UI (index.html, styles.css, app.js)
│   └── main.py               # Application entry point
├── data/
│   ├── raw/                  # Official raw statutory legal texts
│   ├── processed/            # Structured JSON files
│   └── indexes/              # Serialized BM25 and vector embeddings
├── scripts/                  # CLI utilities (ingest_sources, build_indexes, evaluate, etc.)
├── tests/                    # Unit and integration pytest test suite
├── .env                      # Environment configuration
├── requirements.txt          # Python dependencies
└── README.md                 # Setup and user guide
```

---

## ❓ Troubleshooting & FAQs

- **Port 8000 already in use:**
  Run on a different port:
  ```bash
  python -m uvicorn app.main:app --host 127.0.0.1 --port 8080
  ```
  Then visit `http://127.0.0.1:8080/`.

- **First-time HuggingFace model download:**
  On first run, `sentence-transformers` downloads `all-MiniLM-L6-v2` and `ms-marco-MiniLM-L-6-v2` (~150MB total). Once cached locally, subsequent searches run with zero latency.

- **Offline Mode:**
  If no internet connection or API key is available, the system automatically uses its local deterministic legal synthesizer, ensuring the assistant always provides answers based on the statutory database.