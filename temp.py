import math
import numpy as np
import json

def norm(a):
    return math.sqrt(dot(a, a))


def dot(a, b):
    result = 0
    for x, y in zip(a, b, strict=True):
        result += x * y
    return result

def cosine(a, b):
    return dot(a, b) / (norm(a) * norm(b))

def find_chunk(chunks: list[dict], prefix: str) -> int:
    return next(i for i, c in enumerate(chunks) if c["section"].startswith(prefix))

def main():
    a = [3, 4]
    b = [4, 3]

    print(cosine(a, b))

    v = np.load("index/vectors.npy")
    chunks = json.load(open("index/chunks.json", encoding="utf-8"))

    i = find_chunk(chunks, "15.2")
    j = find_chunk(chunks, "8.4")
    print(cosine(v[i].tolist(), v[j].tolist()))   # 0.841
    
if __name__ == "__main__":
    main()