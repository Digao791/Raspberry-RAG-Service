import { useState, type FormEvent } from 'react';
import Markdown from 'react-markdown';
import { askQuestion } from './api/rag';
import type { AskResponse } from './types/rag';
import './App.css';

const EXAMPLES = [
  'How do I renew the server certificate?',
  'Why is a powered USB hub required?',
  'How does GitHub Actions deploy to the Pi?',
];

export default function App() {
  const [question, setQuestion] = useState('');
  const [result, setResult] = useState<AskResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [runs, setRuns] = useState(0);

  async function ask(text: string) {
    if (text.trim().length < 3) return;
    setQuestion(text);
    setLoading(true);
    setError(null);
    try {
      setResult(await askQuestion(text.trim()));
      setRuns((n) => n + 1);
    } catch (err) {
      setResult(null);
      setError(err instanceof Error ? err.message : 'Unexpected error');
    } finally {
      setLoading(false);
    }
  }

  function handleSubmit(event: FormEvent) {
    event.preventDefault();
    ask(question);
  }

  const mood = loading ? 'thinking' : result ? (result.found ? 'found' : 'missing') : 'idle';

  return (
    <main className="page">
      <header className="hero">
        <img
          key={runs}
          src="/raspberry.png"
          alt=""
          width={34}
          height={34}
          className={`berry ${mood}`}
        />
        <h1>Homelab docs</h1>
        <p className="tagline">Ask anything about the Raspberry Pi server setup.</p>
      </header>

      <form onSubmit={handleSubmit} className="ask">
        <input
          id="question"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="How do I renew the server certificate?"
          disabled={loading}
          autoComplete="off"
        />
        <button type="submit" disabled={loading || question.trim().length < 3}>
          {loading ? 'Searching…' : 'Ask'}
        </button>
      </form>

      {!result && !loading && !error && (
        <div className="examples">
          {EXAMPLES.map((q) => (
            <button key={q} type="button" onClick={() => ask(q)}>{q}</button>
          ))}
        </div>
      )}

      {error && <p className="error">{error}</p>}

      {result && !loading && (
        <section key={runs} className={`card ${result.found ? 'ok' : 'miss'}`}>
          <div className="answer">
            <Markdown>{result.answer}</Markdown>
          </div>
          {result.found && (
            <>
              <h2>Sources</h2>
              <ul className="sources">
                {result.sources.map((s, i) => (
                  <li key={`${s.section}-${s.part}`} style={{ animationDelay: `${i * 80}ms` }}>
                    <span className="sec">{s.section}{s.part > 1 && ` · part ${s.part}`}</span>
                    <span className="pg">p. {s.page}</span>
                    <span className="score">{s.score.toFixed(2)}</span>
                  </li>
                ))}
              </ul>
            </>
          )}
        </section>
      )}
    </main>
  );
}
