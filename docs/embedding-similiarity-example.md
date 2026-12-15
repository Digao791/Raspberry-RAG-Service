# Embedding similarity: worked example

## Model and dimensions

| Item | Value |
|---|---|
| Model | `BAAI/bge-small-en-v1.5` (via `fastembed`) |
| Architecture | BERT encoder, 12 layers, 12 attention heads |
| Vector size | 384 (`hidden_size` in the model config) |
| Max input | 512 tokens per text (longer text is truncated) |
| Index shape | `(87, 384)`: 87 chunks (from chunking) × 384 dims (from the model) |

## Logic

1. Each chunk is tokenized; inside the model every token has a 384-dim vector.
2. After 12 attention layers, only the `[CLS]` token vector is kept (pooling): **one 384-dim vector per chunk**.
3. Every vector is L2-normalized (length = 1).
4. The query goes through the same steps and becomes one 384-dim vector `q`.
5. `scores = vectors @ q` computes one dot product per chunk. Because all vectors have length 1, each dot product **is** the cosine similarity.
6. `np.argsort(-scores)[:k]` returns the indices of the top-k chunks.

## Formulas

```
dot(a, b)  = a1*b1 + a2*b2 + ... + a384*b384
norm(a)    = sqrt(dot(a, a))
cosine     = dot(a, b) / (norm(a) * norm(b))
if norm(a) = norm(b) = 1  ->  cosine = dot(a, b)
```

## Toy example (2 dimensions)

```
a = (3, 4)    b = (4, 3)
dot   = 3*4 + 4*3 = 24
norms = sqrt(9 + 16) = 5 for both
cos   = 24 / (5 * 5) = 0.96   (~16 degrees apart)
```

## Real example (first 8 of 384 dims)

Query stand-in: chunk `15.2 Renewing the server certificate`. Candidate: chunk `8.4 Issuing the server certificate`.

| dim | q (15.2) | c (8.4) | q × c |
|---|---|---|---|
| 1 | -0.044 | 0.009 | -0.0004 |
| 2 | -0.084 | -0.030 | 0.0025 |
| 3 | -0.020 | -0.032 | 0.0006 |
| 4 | -0.049 | -0.084 | 0.0041 |
| 5 | -0.070 | -0.019 | 0.0013 |
| 6 | -0.084 | -0.067 | 0.0056 |
| 7 | -0.036 | -0.038 | 0.0014 |
| 8 | 0.022 | -0.011 | -0.0002 |
| **sum (8 dims)** | | | **0.0150** |

Summing all 384 terms gives **0.841** (about 32.8 degrees). The same chunk against `3.1 Why a powered USB hub is required` gives **0.462** (about 62.5 degrees).

## Note on score values

Across all 87 chunks, pairwise cosines range from 0.446 to 0.904. Scores never get close to 0, so rank and the gap between the top results matter more than the absolute value.

## Note on score values

Across all 87 chunks, pairwise cosines range from 0.446 to 0.904. Scores never get ...

This is known as anisotropy: embedding models place vectors in a narrow cone instead of
spreading them over the whole sphere, because contrastive training only rewards ranking the
positive above the negatives. Example: "How do I install Kubernetes on the Pi?" (not covered
by the docs) still scored 0.729 for its top chunk. A fixed score threshold cannot detect
missing answers; the system prompt's "say so instead of guessing" rule handles that.