# StudyMatch Frontend

React and TypeScript frontend for StudyMatch, a university program discovery and comparison application.

For full-stack installation, database configuration and architecture, see the [root README](../README.md).

## Tech Stack

- React, TypeScript and Vite
- React Router and CSS
- ESLint
- Vitest, React Testing Library and MSW
- Playwright
- Nginx (Docker runtime)

## Local Development

Run the following commands from `frontend/`. Ensure the backend is available at `http://localhost:8000`.

```bash
npm ci
cp .env.example .env
```

Only copy the template if `.env` does not already exist. Set the local API base URL in `.env`:

```dotenv
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

Start the development server:

```bash
npm run dev
```

Open http://localhost:5173.

## Build and Lint

```bash
npm run lint
npm run build
npm run preview
```

The production preview is available at http://localhost:4173.

## Testing

Run frontend unit, component and integration tests:

```bash
npm run test:run
```

Install Playwright browser binaries if needed:

```bash
npx playwright install chromium firefox webkit
```

Run E2E tests against local development (with the backend running):

```bash
npx playwright test --reporter=list
```

Playwright starts or reuses Vite on port 5173.

To test the Dockerized application, start the complete Compose stack from the repository root first. From `frontend/`, execute:

```bash
PLAYWRIGHT_BASE_URL=http://localhost:8080 npx playwright test --reporter=list
```

The external base URL disables automatic Vite startup. The Dockerized application was verified with 57 passing tests across Chromium, Firefox and WebKit.

For an HTML report, omit `--reporter=list` when running the tests and then run `npx playwright show-report`.

## Docker

The frontend uses a multi-stage Dockerfile: Node.js 24 builds the React application, and Nginx serves the compiled static files. The Docker build sets `VITE_API_BASE_URL=/api/v1`, and Nginx forwards `/api/` requests to the backend without stripping the API prefix. SPA fallback supports React Router navigation.

Use Docker Compose from the repository root to start the full application. See the [root README](../README.md) for the complete instructions.

## Project Structure

```text
frontend/
├── public/
├── src/
│   ├── api/
│   ├── components/
│   ├── pages/
│   ├── types/
│   ├── App.tsx
│   ├── index.css
│   └── main.tsx
├── e2e/
├── .dockerignore
├── .env.example
├── Dockerfile
├── nginx.conf
├── eslint.config.js
├── index.html
├── package.json
├── package-lock.json
├── playwright.config.ts
├── tsconfig.json
├── vite.config.ts
└── README.md
```

## Current Status

The frontend implements program browsing, search, filtering, sorting, detail pages and comparison of up to three programs, with responsive layouts and loading, error and empty states. Both the local development workflow and Docker-based delivery are supported.
