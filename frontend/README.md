# StudyMatch Frontend

Responsive React and TypeScript frontend for discovering and comparing computer science-related master's programs at TU9 universities, including a source-backed AI Assistant.

For full-stack setup, see the [root README](../README.md), [Deployment Guide](../docs/deployment.md) and [AI Deployment Guide](../docs/ai-deployment.md).

## Features and Routes

| Route | Functionality |
| --- | --- |
| `/` | Homepage, program browsing and AI Assistant entry points |
| `/programs` | Search, filtering, sorting and program selection |
| `/programs/:id` | Program details and official source information |
| `/compare` | Side-by-side comparison of up to three programs |
| `/ai-assistant` | Natural-language questions, Markdown answers, citations and tool trace |

The interface supports responsive layouts and loading, error and empty states. The AI Assistant renders structured responses from the FastAPI backend rather than calling an external AI provider directly.

## Technology Stack

- React, TypeScript, Vite, React Router, CSS and Lucide icons
- Fetch API, AbortController, react-markdown and remark-gfm
- ESLint, Vitest, React Testing Library and MSW
- Playwright (Chromium, Firefox and WebKit)
- Node.js 24 and Nginx for the Docker build/runtime

## Local Development

Prerequisites: Node.js (24 is used in CI and Docker), npm and a running backend at http://localhost:8000.

From the `frontend/` directory:

```bash
npm ci
test -f .env || cp .env.example .env
```

Set the API base URL in `.env`:

```dotenv
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

```bash
npm run dev
```

Open http://localhost:5173. For live AI answers, configure credentials and knowledge ingestion on the backend, following the [AI Deployment Guide](../docs/ai-deployment.md).

Never put an OpenAI API key in frontend code or Vite environment variables; these settings are public to the browser.

## AI Assistant

The typed API client sends `POST /api/v1/ai/chat` requests through the same shared API configuration as traditional program requests. The page handles input validation, pending requests, errors, local message state and new-chat behavior. The browser request timeout is bounded; aborting a request does not guarantee cancellation of server-side work.

Reusable components display:

- Question input and submission state.
- User messages and Markdown-formatted assistant answers, without arbitrary HTML rendering.
- Citations with validated HTTP/HTTPS source links returned by the backend.
- An expandable tool trace identifying successful and failed tool executions.

Questions are processed independently. The frontend does not persist chat history or send previous turns as conversational context. Unavailable AI credentials are handled as an error state; deterministic frontend tests do not require a provider key.

## Build and Lint

```bash
npm run lint
npm run build
npm run preview
```

The production preview is available at http://localhost:4173; it still needs a compatible running backend.

## Testing

Run unit, component and integration tests from `frontend/`:

```bash
npm run test:run
```

Run browser tests:

```bash
npx playwright install
npx playwright test
```

For the default local browser workflow, keep the backend running. To target the Docker application instead, start Compose from the repository root and run:

```bash
PLAYWRIGHT_BASE_URL=http://localhost:8080 npx playwright test
```

Run only the AI Assistant scenarios against Docker:

```bash
PLAYWRIGHT_BASE_URL=http://localhost:8080 npx playwright test e2e/ai-assistant.spec.ts
```

AI browser tests intercept the chat request and return deterministic responses, so they do not consume paid AI API calls.

| Recorded Stage 8 local baseline (2026-12-24) | Result |
| --- | --- |
| Full Vitest suite | 124 passed |
| AI API client tests | 9 passed |
| AI page/component tests | 12 passed |
| Full Playwright suite | 72 passed (24 scenarios × 3 browsers) |
| AI Playwright tests | 15 passed (5 scenarios × 3 browsers) |
| Frontend statement coverage | 94.88% |

AI subsets are included in the full totals. These tests verify frontend behavior, not AI factual accuracy. See [Testing Guide](../docs/testing.md) and [AI Evaluation](../docs/ai-evaluation.md).

## Docker and CI

From the repository root:

```bash
docker compose up -d --build --wait --wait-timeout 120
```

Open http://localhost:8080. The multi-stage frontend Dockerfile builds the React application using Node.js 24 and serves the static output using Nginx. The Docker build uses `VITE_API_BASE_URL=/api/v1`; Nginx proxies API paths to the backend without stripping the prefix. SPA fallback supports direct navigation to React Router routes.

GitHub Actions runs frontend linting, tests and build checks, and Playwright tests against the Docker application. The AI chat scenarios are mocked in normal CI.

## Project Structure

```text
frontend/
├── public/
├── src/
│   ├── api/
│   │   ├── ai.ts
│   │   └── ai.test.ts
│   ├── assets/
│   ├── components/
│   │   └── ai/
│   │       ├── ChatInput.tsx
│   │       ├── ChatMessage.tsx
│   │       ├── SourceList.tsx
│   │       └── ToolTrace.tsx
│   ├── config/
│   ├── pages/
│   │   ├── AIAssistantPage.tsx
│   │   └── AIAssistantPage.test.tsx
│   ├── styles/
│   │   └── ai-chat.css
│   ├── test/
│   │   └── mocks/
│   ├── types/
│   │   └── ai.ts
│   ├── utils/
│   ├── App.tsx
│   └── main.tsx
├── e2e/
│   └── ai-assistant.spec.ts
├── .env.example
├── Dockerfile
├── nginx.conf
├── package.json
├── playwright.config.ts
└── vite.config.ts
```

This overview highlights the AI-specific additions rather than listing every existing file. Unit and component tests are colocated with source files; shared fixtures, MSW handlers and test configuration live under `src/test/`.

## Further Reading

- [System architecture](../docs/architecture.md)
- [AI architecture](../docs/ai-architecture.md)
- [Testing and CI](../docs/testing.md)
- [Deployment](../docs/deployment.md)
- [AI deployment](../docs/ai-deployment.md)
- [AI evaluation](../docs/ai-evaluation.md)
