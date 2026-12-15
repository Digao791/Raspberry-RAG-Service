from groq import Groq

from rag.embeddings import get_model
from rag.search import load_index, search

MODEL = "openai/gpt-oss-120b"
SYSTEM = (
    "You answer questions about a Raspberry Pi homelab using only the documentation "
    "excerpts provided in <excerpt> tags. Cite the page for each fact, like (p. 48). "
    "If the excerpts don't contain the answer, reply with exactly NOT_FOUND and nothing else."
)

def build_context(results: list[dict]) -> str:
    return "\n\n".join(
        f'<excerpt page="{r["page"]}" section="{r["section"]}">\n{r["text"]}\n</excerpt>'
        for r in results
    )

def ask(question: str, results: list[dict], client: Groq) -> str:
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"{build_context(results)}\n\nQuestion: {question}"},
        ],
        temperature=0.2,
        max_completion_tokens=1024,
        reasoning_effort="low"
    )
    return response.choices[0].message.content

def main():
    client = Groq()
    model = get_model()
    chunks, vectors = load_index()
    while (query := input("\nAsk (enter to leave): ").strip()):
        results = search(query, model, chunks, vectors)
        for r in results:
            print(f"  {r['score']:.3f}  p.{r['page']}  {r['section']}")
        print("\n" + ask(query, results, client))


if __name__ == "__main__":
    main()