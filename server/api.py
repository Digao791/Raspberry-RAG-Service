from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from groq import Groq
from pydantic import BaseModel, Field

from rag.answer import ask
from rag.embeddings import get_model
from rag.search import load_index, search

state = {}

class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)


class Source(BaseModel):
    section: str
    page: int
    part: int
    score: float


class AskResponse(BaseModel):
    found: bool
    answer: str
    sources: list[Source]

@asynccontextmanager
async def lifespan(app: FastAPI):
    state["model"] = get_model()
    state["chunks"], state["vectors"] = load_index()
    state["client"] = Groq()
    yield
    state.clear()

app = FastAPI(title="Raspberry RAG Service", lifespan=lifespan)

@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "chunks": len(state["chunks"])}


@app.post("/api/ask")
def ask_question(req: AskRequest) -> AskResponse:
    results = search(req.question, state["model"], state["chunks"], state["vectors"])
    try:
        answer = ask(req.question, results, state["client"])
    except Exception as exc:
        raise HTTPException(status_code=502, detail="LLM provider error") from exc

    found = not answer.strip().startswith("NOT_FOUND")
    if not found:
        answer = "The documentation doesn't cover this question."
    return AskResponse(found=found, answer=answer, sources=[Source(**r) for r in results])