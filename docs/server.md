# Backend (`server/`)

FastAPI service that exposes the RAG pipeline over HTTP.

## Stack

- Python 3.13, FastAPI, Uvicorn
- Retrieval: `fastembed` (`BAAI/bge-small-en-v1.5`, 384 dims) + NumPy cosine search (`rag/`)
- Generation: Groq API, model `openai/gpt-oss-120b` (`rag/answer.py`)

## Startup

`lifespan` loads the embedding model, the index (`index/chunks.json` + `index/vectors.npy`) and the Groq client once, before the first request.

The startup sequence is implemented in [`server/api.py`](../server/api.py):

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    state["model"] = get_model()
    state["chunks"], state["vectors"] = load_index()
    state["client"] = Groq()
    yield
    state.clear()
```

`GROQ_API_KEY` must be present for `Groq()` to authenticate provider requests. The index must exist before startup; Docker builds create it automatically with `python -m rag.ingest`.

```mermaid
flowchart LR
    UI["React UI"] -->|"POST /api/ask"| API["FastAPI"]
    API --> Retrieve["rag.search.search"]
    Retrieve --> Index["index vectors and chunks"]
    Retrieve --> Generate["rag.answer.ask"]
    Generate -->|"Groq API"| LLM["openai/gpt-oss-120b"]
    LLM --> Generate
    Generate --> API
    API -->|"JSON"| UI
```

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

```bash
python -m rag.ingest
export GROQ_API_KEY="<your-key>"  # never commit the key
uvicorn server.api:app --reload --host 0.0.0.0 --port 8000
```

Interactive docs: http://localhost:8000/docs

## Container deployment

The root [`compose.yml`](../compose.yml) builds the API and web containers locally:

- `api`: builds `infra/Dockerfile.api`, runs ingestion, and exposes port 8000.
- `web`: builds `infra/Dockerfile.web`, exposes port 8080, and depends on the API.
- Nginx forwards `/api/` requests to `http://api:8000` in the local compose network.

The deployment compose file in `infra/deploy/compose.yml` uses prebuilt GHCR images and an external `proxy` network. The API container requires `GROQ_API_KEY` in the deployment environment.
