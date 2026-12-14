# StudyMatch Frontend

React and TypeScript frontend for StudyMatch, a university program discovery and comparison application.

For full-stack setup, see the [root README](../README.md) and [Deployment Documentation](../docs/deployment.md). For system design, see [Architecture Documentation](../docs/architecture.md).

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

For browser installation, local and Docker-based E2E execution, cross-browser results and HTML reports, see the [Testing Documentation](../docs/testing.md#end-to-end-tests).

## Docker

The frontend uses a multi-stage Dockerfile: Node.js 24 builds the React application, and Nginx serves the compiled static files. The Docker build sets `VITE_API_BASE_URL=/api/v1`, and Nginx forwards `/api/` requests to the backend without stripping the API prefix. SPA fallback supports React Router navigation.

Use Docker Compose from the repository root to start the full application. See the [root README](../README.md) for the complete instructions.


## Project Structure

```text
frontend/
├── public/
│   ├── favicon.svg
│   └── icons.svg
├── src/
│   ├── api/
│   ├── assets/
│   ├── components/
│   ├── config/
│   ├── pages/
│   ├── styles/
│   ├── test/
│   │   ├── mocks/
│   │   ├── fixtures.ts
│   │   ├── setup.test.ts
│   │   └── setup.ts
│   ├── types/
│   ├── utils/
│   ├── App.css
│   ├── App.tsx
│   ├── index.css
│   ├── main.tsx
│   └── vite-env.d.ts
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
├── tsconfig.app.json
├── tsconfig.json
├── tsconfig.node.json
├── vite.config.ts
└── README.md
```

Unit, component and integration test files are colocated
with their corresponding source files. Shared test fixtures,
MSW handlers and test configuration are located in `src/test/`.

Generated dependencies, build output, coverage reports and
test artifacts are omitted from this overview.


## Current Status

The frontend implements program browsing, search, filtering, sorting, detail pages and comparison of up to three programs, with responsive layouts and loading, error and empty states. Both the local development workflow and Docker-based delivery are supported.
