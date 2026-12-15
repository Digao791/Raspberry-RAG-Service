import json
from pathlib import Path
import numpy as np
from fastembed import TextEmbedding

MODEL_NAME = "BAAI/bge-small-en-v1.5"
INDEX_DIR = Path(__file__).resolve().parent.parent / "index"

def get_model() -> TextEmbedding:
    return TextEmbedding(model_name=MODEL_NAME)

def embedding_text(chunk: dict) -> str:
    return f"{chunk['section']}\n{chunk['text']}"

def build_index(chunks: list[dict], model: TextEmbedding) -> np.ndarray:
    vectors = np.array(list(model.embed([embedding_text(c) for c in chunks])))
    return vectors / np.linalg.norm(vectors, axis=1, keepdims=True)

def save_index(chunks: list[dict], vectors: np.ndarray) -> None:
    INDEX_DIR.mkdir(exist_ok=True)
    np.save(INDEX_DIR / "vectors.npy", vectors)
    (INDEX_DIR / "chunks.json").write_text(json.dumps(chunks, ensure_ascii=False), encoding="utf-8")