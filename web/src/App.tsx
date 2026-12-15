import { useState, type FormEvent } from 'react';
import { askQuestion } from './api/rag';
import type { AskResponse } from './types/rag';
import './App.css';

export default function App() {
  const [question, setQuestion] = useState('');
  const [result, setResult] = useState<AskResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (question.trim().length < 3) return;

    setLoading(true);
    setError(null);
    try {
      setResult(await askQuestion(question.trim()));
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unexpected error');
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="page">
      <h1>Homelab docs assistant</h1>

      <form onSubmit={handleSubmit} className="ask">
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="How do I renew the server certificate?"
          disabled={loading}
        />
        <button type="submit" disabled={loading || question.trim().length < 3}>
          {loading ? 'Thinking…' : 'Ask'}
        </button>
      </form>

      {error && <p className="error">{error}</p>}

      {result && (
        <section className="result">
          <div className="answer">{result.answer}</div>
          <h2>Sources</h2>
          <ul className="sources">
            {result.sources.map((s) => (
              <li key={`${s.section}-${s.part}`}>
                <span>{s.section}{s.part > 1 && ` (part ${s.part})`}</span>
                <span>p. {s.page}</span>
                <span>{s.score.toFixed(3)}</span>
              </li>
            ))}
          </ul>
        </section>
      )}
    </main>
  );
}
