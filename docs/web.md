# Frontend (`web/`)

Single-page UI to ask questions about the homelab documentation.

![UI](ui-image.png)

## Stack

- React 19 + TypeScript + Vite (same setup as Home-Server)
- `react-markdown` to render the LLM answer (no raw HTML injection)

## Structure

| File | Purpose |
|---|---|
| `src/App.tsx` | Search form, example questions, answer card, sources list |
| `src/App.css` | Layout, light/dark theme, animations |
| `src/api/rag.ts` | `askQuestion()` → `POST /api/ask` |
| `src/types/rag.ts` | `AskResponse` / `Source`, mirror the backend models |
| `public/raspberry.png` | 34×34 pixel-art raspberry, shown at 3× with `image-rendering: pixelated` |

## Request flow

`askQuestion()` sends the trimmed question to the backend and throws a status-based error if the HTTP response is not successful:

```typescript
const response = await fetch('/api/ask', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({ question })
});
```

The UI disables submission for fewer than three characters and renders provider or network errors without a stale answer card. A successful response is stored in `AskResponse`; `found === false` changes the Raspberry mood and suppresses the sources list.

## UI states

`mood` drives the raspberry animation:

| State | Animation |
|---|---|
| `thinking` | gentle bob while waiting |
| `found` | squash-and-hop; sources fade in one by one |
| `missing` | "no" shake + grayscale; dashed card, no sources |

Animations use `steps(10)` for a sprite-like look, restart via `key={runs}`, and are disabled under `prefers-reduced-motion`.

## Run locally

```bash
cd web
npm ci
npm run dev        # http://localhost:5173
```

The Vite dev server proxies `/api` to `http://localhost:8000` (`vite.config.ts`), so the backend must be running. In production, Nginx does the same proxying.
