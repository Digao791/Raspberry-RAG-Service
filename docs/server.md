# Backend (`server/`)

FastAPI service that exposes the RAG pipeline over HTTP.

## Stack

- Python 3.13, FastAPI, Uvicorn
- Retrieval: `fastembed` (`BAAI/bge-small-en-v1.5`, 384 dims) + NumPy cosine search (`rag/`)
- Generation: Groq API, model `openai/gpt-oss-120b` (`rag/answer.py`)

## Startup

`lifespan` loads the embedding model, the index (`index/chunks.json` + `index/vectors.npy`) and the Groq client once, before the first request.

## Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/api/health` | `{"status": "ok", "chunks": <n>}` |
| POST | `/api/ask` | Answers a question from the docs |

`POST /api/ask`

```json
// request
{ "question": "How do I renew the server certificate?" }

// response
{
  "found": true,
  "answer": "markdown text",
  "sources": [{ "section": "15.2 Renewing the server certificate", "page": 48, "part": 1, "score": 0.754 }]
}
```

- `question`: 3 to 500 characters, otherwise `422`.
- `found`: `false` when the LLM replies `NOT_FOUND` (the excerpts don't cover the question); `answer` is then a fixed message.
- `sources`: the top-4 retrieved chunks (no text, only metadata).
- `502` when the LLM provider fails.

## Run locally

```powershell
python -m rag.ingest                      # build index/ (once, or after chunking changes)
$env:GROQ_API_KEY = "gsk_..."             # never commit the key
uvicorn server.api:app --reload --port 8000
```

Interactive docs: http://localhost:8000/docs
