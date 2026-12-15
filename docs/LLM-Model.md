# LLM choice: `openai/gpt-oss-120b` on Groq

## Summary

The generation step (`rag/answer.py`) uses **`openai/gpt-oss-120b`** through the Groq API. Retrieval stays local (`BAAI/bge-small-en-v1.5` embeddings + NumPy cosine search); only the question and the top-k excerpts are sent to Groq.

## The model

| Item | Value |
|---|---|
| Model | `openai/gpt-oss-120b` |
| Provider | Groq API |
| Reasoning setting | `reasoning_effort="low"` |
| Maximum retrieved excerpts | 4 chunks |
| Call settings | `temperature=0.2`, `max_completion_tokens=1024` |
| Output | The final answer is in `message.content`; Groq returns reasoning in a separate field |

## Why this model / provider

- **Hosted deployment**: retrieval remains local, but generation runs through Groq rather than on the Raspberry Pi.
- **Question grounding**: the system prompt requires the model to answer only from retrieved excerpts and reply `NOT_FOUND` when the documentation is insufficient.
- **Separation of concerns**: changing the generation model requires an update to `rag/answer.py` only; embedding-model changes require index regeneration.

## Caveats

- **Model availability changes.** `llama-3.3-70b-versatile` returned `404 model_not_found` although it appeared in a cached docs page. List the models available to your key before choosing:
  `python -c "from groq import Groq; print(*sorted(m.id for m in Groq().models.list().data), sep='\n')"`
- **Provider limits**: request quotas and availability are controlled by Groq and are not guaranteed by this repository.
- **Data leaves the machine**: the question and retrieved excerpts are sent to Groq. The API key lives only in the `GROQ_API_KEY` environment variable.
- **Swapping models** only requires changing `MODEL`; the embedding model is independent (changing *that* one requires rebuilding the index).
