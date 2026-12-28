# FinTech Customer Support Assistant

A document-grounded customer support assistant built with **Retrieval-Augmented Generation (RAG)**. It searches a knowledge base of six supplied financial policy PDFs, retrieves relevant passages with semantic vector search, and either presents the source passages or uses an LLM to draft an answer grounded in those passages.

> **Project status:** Assignment prototype. The project is not connected to real customer accounts, banking systems, or payment rails. Do not enter personal, account, card, password, or other sensitive information.
> 
>Poject Explanation URL : https://drive.google.com/drive/folders/11KLDFE_dTGFfiStwSGjMCPiUHNOQ46IB?usp=sharing
> ## 🚀 Live Demo

Try the FinTech Customer Support Assistant:

[Open Live Application](https://fintech-customer-support-assistant.onrender.com)

## 📌 Project Overview

A FinTech Customer Support Assistant built using
Python, Streamlit, and Retrieval-Augmented Generation (RAG).

## Key features

- **PDF ingestion:** Extracts text page by page from the six included policy PDFs.
- **Page-aware chunking:** Splits extracted text into 220-word chunks with a 40-word overlap while retaining source and page metadata.
- **Semantic retrieval:** Uses Sentence Transformers embeddings and ChromaDB cosine-distance search to retrieve the top matching chunks.
- **Grounded answer generation:** When an OpenAI-compatible API key is configured, an LLM answers using retrieved context and is instructed not to invent policy details.
- **Safe retrieval-only mode:** Without an API key, the application displays retrieved passages and their citations rather than pretending an LLM generated an answer.
- **Unsupported-question handling:** Applies a configurable relevance threshold and returns an abstention response when the best match is too weak.
- **Source transparency:** Displays source filename, page number, section, and retrieval score.
- **Retrieval logging:** Records query and retrieved-chunk metadata in a local JSONL log.
- **Two interfaces:** Streamlit chat UI and FastAPI endpoints.
- **Starter evaluation:** Includes eight golden questions and retrieval diagnostics for source hit@5 and expected-term coverage@5.

## RAG architecture

```mermaid
flowchart TD
    A[Six financial policy PDFs] --> B[PyMuPDF text extraction]
    B --> C[Text cleaning + page metadata]
    C --> D[220-word chunks / 40-word overlap]
    D --> E[Sentence Transformer embeddings]
    E --> F[(ChromaDB vector collection)]
    G[Customer question] --> H[Question embedding]
    H --> I[Cosine similarity search - top 5]
    F --> I
    I --> J{Best match meets threshold?}
    J -->|No| K[Abstain with unsupported response]
    J -->|Yes| L{LLM API configured?}
    L -->|Yes| M[Grounded prompt + retrieved context]
    M --> N[OpenAI-compatible chat model]
    N --> O[Answer with source citations]
    L -->|No| P[Return retrieved source passages]
    P --> O
    K --> Q[Streamlit UI / FastAPI]
    O --> Q
```

### Request flow

1. The ingestion module reads each PDF page and extracts its text.
2. Text is cleaned and split into chunks. Each chunk retains its source filename, page number, section label, and citation string.
3. The embedding model converts each chunk into a vector, which is stored in a persistent ChromaDB collection.
4. A customer question is embedded with the same model. ChromaDB retrieves the top-k passages using cosine distance.
5. If the best retrieval score is below the configured threshold, the assistant abstains.
6. If an LLM API key is configured, retrieved passages are sent as context to the chat model. Otherwise, the app returns the retrieved passages directly.
7. The UI/API response includes source details, and retrieval metadata is appended to the local log when logging is enabled.

## Technology choices

| Component | Technology | Purpose |
|---|---|---|
| Language | Python | Application and RAG pipeline |
| PDF extraction | PyMuPDF | Extract text page by page |
| Embeddings | `sentence-transformers/all-MiniLM-L6-v2` | Convert document chunks and questions into vectors |
| Vector database | ChromaDB | Persist embeddings and perform cosine-distance retrieval |
| LLM integration | OpenAI Python SDK | Optional grounded answer synthesis through an OpenAI-compatible endpoint |
| Web interface | Streamlit | Customer-facing chat experience and source display |
| API | FastAPI | Programmatic access to the assistant |
| Testing | pytest | Run unit tests for text cleanup and citation metadata |

### Why this embedding model?

`sentence-transformers/all-MiniLM-L6-v2` is a compact sentence-embedding model that is practical for a local assignment prototype. It allows document chunks and user questions to be represented in the same vector space without requiring a paid embedding API. It is a general-purpose model, not a finance-specific model; domain-specific alternatives should be compared before production use.

### Why ChromaDB?

ChromaDB provides a straightforward persistent vector store for a local Python project. It supports storing chunk text, embeddings, and metadata together, and querying by vector similarity. The collection is configured to use cosine distance. For larger production workloads, database operations, scaling, backups, and access controls would need further design.

### Chunking strategy

The current implementation creates chunks of **220 words** with a **40-word overlap**, within individual PDF pages. Page-bounded chunks make source citations easier to trace. The overlap helps preserve context when a relevant passage falls near a chunk boundary. This is the initial strategy; chunk size and overlap should be tested against a labelled evaluation set rather than assumed to be optimal.

## Repository structure

```text
FinTech-Customer-Support-Assistant/
├── app/
│   ├── __init__.py
│   ├── api.py                 # FastAPI application and endpoints
│   ├── config.py              # Environment-based configuration
│   ├── generation.py          # Grounded generation and abstention
│   ├── ingest.py              # PDF extraction, cleaning, and chunking
│   ├── retrieval.py           # Embeddings and ChromaDB retrieval
│   └── service.py             # RAG orchestration and retrieval logging
├── data/
│   ├── raw/                   # Six supplied source PDFs
│   └── processed/             # Extracted chunk data
├── evaluation/
│   ├── golden_questions.json  # Starter evaluation questions
│   └── evaluate.py            # Retrieval evaluation script
├── tests/
│   └── test_ingest.py         # Unit tests
├── .env.example               # Example environment configuration
├── .gitignore
├── Dockerfile
├── README.md
├── render.yaml
├── requirements.txt
└── streamlit_app.py            # Streamlit user interface
```

## Getting started

### 1. Prerequisites

- Python **3.10–3.12** recommended.
- Internet access on the first run to download the embedding model, unless it is already cached.
- An OpenAI-compatible API key only if you want LLM-generated answers. Retrieval-only mode does not require one.

### 2. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd FinTech-Customer-Support-Assistant
```

Replace `<YOUR_GITHUB_REPOSITORY_URL>` with the URL of your GitHub repository.

### 3. Create and activate a virtual environment

**Windows PowerShell**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 4. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Configure environment variables

Copy `.env.example` to `.env`.

**Windows PowerShell**

```powershell
Copy-Item .env.example .env
```

**macOS / Linux**

```bash
cp .env.example .env
```

Open `.env` and set `OPENAI_API_KEY` if you want the LLM to synthesize answers. Leave it empty to use retrieval-only mode. Never commit `.env` or expose API keys in source code.

### 6. Build the vector index

```bash
python -c "from app.retrieval import build_index; print(build_index(force=True))"
```

This reads the PDFs in `data/raw/`, creates embeddings, and stores them in the local ChromaDB directory. The first build may take some time because the embedding model must be downloaded and loaded.

### 7. Run the Streamlit application

```bash
streamlit run streamlit_app.py
```

Open the local URL printed in the terminal by Streamlit. You can ask questions about the included policy documents and expand the source panel to inspect retrieved passages.

### 8. Run the FastAPI service (optional)

In a separate terminal, with the virtual environment activated:

```bash
uvicorn app.api:app --reload --port 8000
```

API documentation is available at `http://localhost:8000/docs`.

## API endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Health check |
| `POST` | `/ask` | Ask a question and receive an answer with source metadata |
| `POST` | `/admin/reindex` | Rebuild the document index |

Example request:

```bash
curl -X POST "http://localhost:8000/ask" \
  -H "Content-Type: application/json" \
  -d '{"question":"What is the foreclosure charge?","top_k":5}'
```

The `top_k` value must be between 1 and 10. The response includes the answer, support/mode information, and retrieved source details.

## Evaluation and tests

Run the starter retrieval evaluation after building the index:

```bash
python -m evaluation.evaluate
```

The script evaluates the eight questions in `evaluation/golden_questions.json` and reports:

- **Source hit@5:** whether the expected source document appears among the five retrieved results.
- **Expected-term coverage@5:** the proportion of configured expected terms found in the retrieved text.

These are basic retrieval diagnostics, not measures of answer correctness, faithfulness, or user satisfaction. Run the command and record the actual output before adding numerical performance claims to a report or GitHub README.

Run unit tests:

```bash
pytest -q
```

## Configuration

The application reads settings from environment variables and the optional `.env` file.

| Variable | Default | Description |
|---|---|---|
| `OPENAI_API_KEY` | Empty | API key for LLM answer synthesis; empty enables retrieval-only mode |
| `OPENAI_MODEL` | `gpt-4o-mini` | Chat model name |
| `OPENAI_BASE_URL` | Empty | Optional base URL for an OpenAI-compatible API |
| `EMBEDDING_MODEL` | `sentence-transformers/all-MiniLM-L6-v2` | Sentence Transformer model identifier |
| `CHROMA_DIR` | `./data/chroma` | Persistent ChromaDB directory |
| `COLLECTION_NAME` | `finbase_knowledge` | ChromaDB collection name |
| `TOP_K` | `5` | Default number of retrieved chunks |
| `MIN_RELEVANCE` | `0.22` | Minimum top-result relevance score used by the abstention check |
| `LOG_RETRIEVALS` | `true` | Enables local retrieval logging when set to `true` |

The retrieval score is derived from ChromaDB cosine distance (`1 - distance`) and is **not** a calibrated probability that a passage is correct.

## Hallucination mitigation and limitations

Current safeguards include:

- The generation prompt instructs the model to answer only from retrieved context.
- The model is instructed to preserve exact amounts, percentages, dates, and conditions.
- The assistant is instructed to abstain when the answer is absent or evidence is weak or ambiguous.
- A configurable threshold blocks questions whose best retrieved result is below the threshold.
- Source filename and page references are included with retrieved passages and requested in generated answers.
- No personalized financial, legal, or investment advice is provided.

These controls reduce risk but do not guarantee that every generated answer is correct. The current prototype uses dense retrieval only; it does not yet include BM25 hybrid search, a cross-encoder reranker, OCR for scanned PDFs, or a comprehensive answer-quality evaluation suite.

## Retrieval logging and privacy

When `LOG_RETRIEVALS=true`, requests are appended to `logs/retrievals.jsonl`. Each record contains a UTC timestamp, a SHA-256 hash of the query, the query text, and retrieved chunk IDs, source filenames, page numbers, and scores.

The log currently stores the raw query text. Do not use this prototype with real customer data. A production system would require PII detection/redaction, access controls, encryption, retention policies, secure secret management, and audit procedures. Set `LOG_RETRIEVALS=false` to disable this local logging.

## Known limitations and future improvements

- Add hybrid retrieval (BM25 + dense vector search).
- Evaluate a finance-domain embedding model against the current MiniLM baseline.
- Add cross-encoder reranking and experiment with chunk sizes and top-k values.
- Expand the labelled evaluation set and measure Precision@k, Recall@k, MRR, and nDCG.
- Evaluate answer correctness, faithfulness, context relevance, and citation accuracy separately from retrieval.
- Add tests for unsupported, ambiguous, conflicting, and misleading questions.
- Add OCR and layout-aware extraction for scanned documents and complex tables.
- Add PII filtering, authentication, rate limiting, monitoring, and secure production deployment controls.

## Disclaimer

This repository is an educational assignment prototype for demonstrating a basic RAG pipeline. It is not a bank, financial institution, or source of official financial advice. Always verify financial terms against the original institution's official documents.
