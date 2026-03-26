# Document Ingestion + Document Generation Backend

FastAPI backend for local document ingestion and RAG-style `.docx` report generation with a clean, modular structure.

## Overview

Primary APIs:

- `POST /upload/`
- `POST /generate-doc/`

Supporting APIs:

- `GET /jobs/{job_id}`
- `GET /documents/`

Upload flow:

1. Save files to `app/data/raw/`
2. Start FastAPI background ingestion
3. Parse, chunk, embed, and store in ChromaDB
4. Track job status in JSON

Generation flow:

1. Retrieve relevant chunks
2. Build a strict RAG prompt
3. Generate strict JSON through a swappable LLM adapter
4. Validate with Pydantic v2
5. Build `.docx` with text, tables, and charts

## Architecture

- `api/`: thin routes and dependency wiring
- `core/`: config, logging, exceptions
- `schemas/`: explicit request/response models
- `services/`: business workflows
- `adapters/`: pluggable LLM, embedding, and vector store implementations
- `utils/`: focused helpers
- `data/`: local persistence for uploads, jobs, generated docs, and Chroma

The default local-first setup uses:

- `sentence-transformers` for embeddings
- `mock` LLM adapter for offline generation
- `ChromaDB` for persistent vector search

If `OPENAI_API_KEY` is configured, you can switch to OpenAI adapters via `.env`.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```

## Environment Variables

- `OPENAI_API_KEY`: optional
- `EMBEDDING_PROVIDER`: `sentence_transformer` or `openai`
- `LLM_PROVIDER`: `mock` or `openai`
- `SENTENCE_TRANSFORMER_MODEL`: local embedding model
- `OPENAI_EMBEDDING_MODEL`: OpenAI embedding model
- `OPENAI_CHAT_MODEL`: OpenAI chat model
- `CHROMA_COLLECTION_NAME`: Chroma collection name
- `CORS_ORIGINS`: JSON array

## Upload

`POST /upload/` accepts multiple `.pdf`, `.docx`, and `.txt` files. It returns immediately with `job_id`.

If `job_id` is sent to the same endpoint as form-data, it returns job status instead of uploading new files.

Example:

```bash
curl -X POST "http://127.0.0.1:8000/upload/" ^
  -F "files=@sample.txt" ^
  -F "files=@report.pdf"
```

Job check through `/upload/`:

```bash
curl -X POST "http://127.0.0.1:8000/upload/" ^
  -F "job_id=YOUR_JOB_ID"
```

Dedicated job endpoint:

```bash
curl "http://127.0.0.1:8000/jobs/YOUR_JOB_ID"
```

## Generate Document

Example:

```bash
curl -X POST "http://127.0.0.1:8000/generate-doc/" ^
  -H "Content-Type: application/json" ^
  -d "{\"prompt\":\"Generate a quarterly sales report with one summary table and one line chart.\",\"top_k\":5}"
```

## Assumptions

- Local disk persistence is acceptable
- FastAPI background tasks are enough for local execution
- Offline-safe behavior is preferred by default

## Limitations

- Background jobs are process-local
- JSON job storage is lightweight, not multi-node safe
- Mock generation is simpler than a real hosted LLM

## Future Improvements

- S3 storage
- Postgres-backed job/document registry
- Authentication
- More parsers and deletion/re-indexing flows
- Dedicated async worker later if scale grows
