# LLM choice: `openai/gpt-oss-120b` on Groq

## Summary

The generation step (`rag/answer.py`) uses **`openai/gpt-oss-120b`** served by **Groq's free plan**. Retrieval stays local (`BAAI/bge-small-en-v1.5` embeddings + NumPy cosine search); only the question and the top-k excerpts are sent to Groq.

## The model

| Item | Value |
|---|---|
| Model | `openai/gpt-oss-120b` (OpenAI open-weight model, Apache 2.0) |
| Architecture | Mixture-of-Experts: ~117B total parameters, ~5B active per token |
| Type | Reasoning model; `reasoning_effort="low"` is used, since answering from given excerpts needs little reasoning |
| Context window | 131,072 tokens on Groq (a request here is ~2K tokens: 4 chunks of up to 1,500 chars + system prompt) |
| Call settings | `temperature=0.2`, `max_completion_tokens=1024` |
| Output | The final answer is in `message.content`; Groq returns reasoning in a separate field |

## Why this model / provider

- **Free and online**: no credit card, no local GPU. The Raspberry Pi 3B (1 GB RAM) cannot run an LLM, so a hosted API also fits the deployment step.
- **Privacy**: per third-party comparisons, Groq does not train on API data. Google AI Studio's free tier may use prompts for training, which is not a good fit for homelab security docs.
- **Instruction following**: a large model obeys the "answer only from excerpts, otherwise say so" rule more reliably than small local models (e.g. 2B).
- **Validated**: the certificate-renewal answer matched every command in section 15.2 (p. 48); the Kubernetes question was correctly declined.

## Caveats

- **Model availability changes.** `llama-3.3-70b-versatile` returned `404 model_not_found` although it appeared in a cached docs page. List the models available to your key before choosing:
  `python -c "from groq import Groq; print(*sorted(m.id for m in Groq().models.list().data), sep='\n')"`
- **Free-plan rate limits** (third-party figures, about 30 requests/min and 1,000/day per model) are enough for study but not guaranteed.
- **Data leaves the machine**: the question and retrieved excerpts are sent to Groq. The API key lives only in the `GROQ_API_KEY` environment variable.
- **Swapping models** only requires changing `MODEL`; the embedding model is independent (changing *that* one requires rebuilding the index).
