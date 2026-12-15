import json
import numpy as np
from rag.embeddings import INDEX_DIR

def load_index() -> tuple[list[dict], np.ndarray]:
    chunks = json.loads((INDEX_DIR / "chunks.json").read_text(encoding="utf-8"))
    vectors = np.load(INDEX_DIR / "vectors.npy")
    return chunks, vectors

def search(query: str, model, chunks: list[dict], vectors: np.ndarray, k: int = 4) -> list[dict]:
    q = np.array(next(iter(model.query_embed(query))))
    q = q / np.linalg.norm(q)
    scores = vectors @ q
    top = np.argsort(-scores)[:k]
    return [{**chunks[i], "score": float(scores[i])} for i in top]

if __name__ == "__main__":
    from rag.embeddings import get_model
    model = get_model()
    chunks, vectors = load_index()
    while (query := input("\nAsk (enter to leave): ").strip()):
        for r in search(query, model, chunks, vectors):
            print(f"{r['score']:.3f}  p.{r['page']}  {r['section']} (parte {r['part']})")