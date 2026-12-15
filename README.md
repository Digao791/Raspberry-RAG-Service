# Raspberry RAG Service

A local retrieval pipeline that converts a PDF documentation source into searchable semantic chunks and serves it through a FastAPI backend and React web interface.

## Overview

The project extracts text from `data/HomeLab-Raspberry-Pi-Documentation.pdf`, splits it into section-based chunks, embeds each chunk with FastEmbed, and stores the vectors and chunk metadata locally. Searches use cosine similarity to rank the most relevant chunks.

The implementation requires Python 3.13.

## Interfaces

The project provides three ways to use the same retrieval implementation:

| Interface | Entry point | Purpose |
| --- | --- | --- |
| Web UI | `web/` | Submit questions and display a Markdown answer with source metadata |
| HTTP API | `server/api.py` | Health check and retrieval-augmented question answering |
| Terminal | `rag/search.py` and `rag/answer.py` | Inspect ranked chunks or answer a question through the Groq client |

FastAPI loads the embedding model, generated index, and Groq client during application startup. The React UI calls `POST /api/ask`; in development Vite proxies `/api` to port 8000, while the production Nginx configuration proxies it to the API container.

## System Flow

```mermaid
flowchart LR
    PDF["PDF: data/HomeLab-Raspberry-Pi-Documentation.pdf"]
    Pages["PdfReader pages"]
    Sections["chunk_by_section"]
    Parts["split_large"]
    Embeddings["BAAI/bge-small-en-v1.5 embeddings"]
    Index["index/vectors.npy<br/>index/chunks.json"]
    Query["CLI query"]
    Search["Cosine-similarity search"]

    PDF --> Pages
    Pages --> Sections
    Sections --> Parts
    Parts -->|"section and text"| Embeddings
    Embeddings --> Index
    Query -->|"query embedding"| Search
    Index --> Search
    Search -->|"top 4 chunks"| Query
```

## Installation

Create a virtual environment and install the dependencies:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

The dependencies are:

| Package | Purpose |
| --- | --- |
| `pypdf` | Read and extract text from the PDF |
| `fastembed` | Download and run the embedding model |
| `numpy` | Normalize vectors and calculate similarity scores |
| `groq` | Send questions and retrieved excerpts to the hosted generation model |
| `fastapi` / `uvicorn` | Expose the RAG pipeline over HTTP |

## Build the Index

Run the ingestion entry point from the repository root:

```bash
python -m rag.ingest
```

Ingestion performs the following operations:

1. Extracts page text with `PdfReader`.
2. Removes the document title from the first line and `"Page N of M"` from the last line when those patterns match.
3. Finds section headings matching the project heading pattern, such as `1. Introduction` or `3.1 Configuration`.
4. Splits sections longer than 1,500 characters into overlapping parts of up to two lines.
5. Embeds section text with its heading.
6. L2-normalizes the vectors and saves the generated index under `index/`.

The main implementation is in [`rag/ingest.py`](rag/ingest.py):

```python
results = split_large(chunk_by_section(pages))

model = get_model()
vectors = build_index(results, model)
save_index(results, vectors)
```

After a successful run, the entry point prints the vector matrix shape and example normalized values.

## Search from the Terminal

After building the index, start the interactive search interface:

```bash
python -m rag.search
```

Enter a question or keyword at the prompt. The search loop exits when an empty input is submitted.

Example output:

```text
Ask (enter to leave): renewing the certificate
0.841  p.15  15.2 Renewing the certificate (part 1)
0.462  p.8  8.4 Issuing the certificate (part 1)
```

The output includes:

- Cosine similarity score.
- PDF page number.
- Section heading.
- Section part number.

## Embedding and Ranking

The embedding model is `BAAI/bge-small-en-v1.5`. [`rag/embeddings.py`](rag/embeddings.py) combines each chunk's heading and text before embedding:

```python
def embedding_text(chunk: dict) -> str:
    return f"{chunk['section']}\n{chunk['text']}"
```

Both document vectors and query vectors are normalized to unit length. [`rag/search.py`](rag/search.py) ranks chunks with a NumPy matrix product:

```python
q = np.array(next(iter(model.query_embed(query))))
q = q / np.linalg.norm(q)
scores = vectors @ q
top = np.argsort(-scores)[:k]
```

For normalized vectors, cosine similarity reduces to the dot product:

```math
\cos(a,b) = \frac{a \cdot b}{\lVert a \rVert \lVert b \rVert}
\approx a \cdot b
```

Here, `a` is the normalized query vector and `b` is a normalized chunk vector. The implementation requests the top four matches by default.

## Chunking Behavior

[`rag/chunking.py`](rag/chunking.py) recognizes headings with the regular expression `\d+(\.|\.\d+) [A-Z].*[^.\s]`. Text before the first recognized heading is discarded.

For a section longer than 1,500 characters, `split_large` creates parts limited by character count. It carries forward the previous two lines as overlap when a new part begins.

Each stored chunk has this effective structure:

| Field | Description |
| --- | --- |
| `section` | The recognized PDF section heading |
| `page` | Page number where the section begins |
| `text` | Extracted text for the section or split part |
| `part` | One-based split part number |

## Generated Index

The index is created in `index/` and is ignored by Git:

- `index/vectors.npy`: normalized embedding matrix, with one vector per chunk.
- `index/chunks.json`: chunk text and source metadata in JSON format.

The JSON and NumPy files must be kept together because loading the search index depends on matching row positions in `vectors.npy` and entries in `chunks.json`.

## Run the Web Application

Set a Groq API key and start the API and web containers:

```bash
printf 'GROQ_API_KEY=<your-key>\n' > .env
docker compose up --build
```

The API is exposed on port 8000 and the web UI on port 8080. The API image runs `python -m rag.ingest` during its build, so the index is generated from `data/HomeLab-Raspberry-Pi-Documentation.pdf` without requiring a pre-generated index in the repository.

For local frontend development:

```bash
cd web
npm ci
npm run dev
```

Keep the FastAPI service available at `http://localhost:8000`; `web/vite.config.ts` proxies `/api` requests to it.

## Evaluate Retrieval

Run the source-section retrieval evaluation after building the index:

```bash
python -m rag.evaluate
```

It reports hit@1, hit@4, and MRR for the questions in `data/eval.json`. These metrics describe retrieval ranking only; they do not exercise the Groq generation response.

## Project Structure

```text
data/
  HomeLab-Raspberry-Pi-Documentation.pdf
  eval.json
rag/
  chunking.py
  embeddings.py
  ingest.py
  search.py
  answer.py
  evaluate.py
server/
  api.py
web/
  src/
  public/
infra/
  Dockerfile.api
  Dockerfile.web
docs/
index/
  vectors.npy
  chunks.json
```

## Limitations

- Search quality depends on PDF text extraction and the recognized heading pattern.
- The model and package downloads require network access on first use.
- No relevance threshold is applied: the search always returns up to the requested number of matches, or fewer if fewer chunks exist.
- Groq generation requires `GROQ_API_KEY`; provider/network failures are returned as HTTP 502 responses.
