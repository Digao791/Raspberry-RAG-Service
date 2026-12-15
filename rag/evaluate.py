import json
from pathlib import Path
from rag.embeddings import get_model
from rag.search import load_index, search

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

def rank_of(results: list[dict], expected: list[str]) -> int | None:
    for pos, r in enumerate(results, start=1):
        if any(r["section"].startswith(e) for e in expected):
            return pos
    return None


def main():
    model = get_model()
    chunks, vectors = load_index()
    items = json.loads((DATA_DIR / "eval.json").read_text(encoding="utf-8"))

    k = 4
    ranks, all_results = [], []
    for item in items:
        results = search(item["q"], model, chunks, vectors, k=k)
        all_results.append(results)
        ranks.append(rank_of(results, item["expected"]))

    n = len(ranks)
    hit1 = sum(r == 1 for r in ranks) / n
    hitk = sum(r is not None for r in ranks) / n
    mrr = sum(1 / r for r in ranks if r) / n

    print(f"hit@1: {hit1:.0%}   hit@{k}: {hitk:.0%}   MRR: {mrr:.2f}   ({n} questions)")

    for item, rank, results in zip(items, ranks, all_results):
        if rank != 1:
            print(f"\n[{'outside from top-' + str(k) if rank is None else f'{rank}º place'}] {item['q']}")
            print(f"  expected: {item['expected']}")
            for r in results:
                print(f"  {r['score']:.3f}  {r['section']}")

if __name__ == "__main__":
    main()  