# StudyMatch — Testing and Continuous Integration

## 1. Testing Strategy

StudyMatch uses automated testing at multiple levels to verify
data processing, backend functionality, frontend behavior,
application integration, AI behavior and deployment reliability.

The testing strategy combines isolated tests, integration tests,
real-browser end-to-end tests and deployment smoke checks.

## 2. Testing Levels

| Test type | Tools | Purpose |
|---|---|---|
| Data pipeline tests | Pytest | Verify data extraction, parsing and processing |
| Backend unit tests | Pytest | Verify individual functions and application logic |
| Backend integration tests | Pytest, SQLite | Verify relational database interactions |
| Vector integration tests | Pytest, PostgreSQL 17 with pgvector | Verify vector insertion, similarity ordering, filters and transactional replacement using synthetic vectors |
| AI unit and API tests | Pytest, mocked SDK/agent | Verify AI configuration, LLM and embeddings, retrieval, tool execution, API validation and safe errors |
| AI evaluation helpers | Pytest | Verify retrieval metrics, citation IDs and expected/allowed tool checks |
| API tests | Pytest, HTTPX | Verify endpoint behavior, validation and HTTP responses |
| Configuration tests | Pytest | Verify environment configuration, defaults and validation |
| Frontend unit tests | Vitest | Verify utility functions and API communication logic |
| Frontend component tests | Vitest, React Testing Library | Verify component rendering and user interactions |
| Frontend integration tests | React Testing Library, MSW | Verify application behavior with mocked API responses |
| End-to-end tests | Playwright | Verify complete user workflows in real browsers |
| Deployment smoke tests | Bash, curl, Python | Verify deployed endpoint availability, AI registration and invalid-body handling |
| Live AI evaluation | Python, real API requests | Measure retrieval, agent behavior and latency; separate from deterministic CI |
| Docker build checks | Docker Compose | Verify configuration validity and container image builds |

## 3. Testing Approach

### Backend Testing

Most backend tests use an isolated in-memory SQLite database. The vector integration test instead uses a dedicated PostgreSQL database with pgvector and synthetic embeddings. Its fixture refuses non-test database names and rolls back test transactions. Configure `TEST_VECTOR_DATABASE_URL` for `studymatch_vector_test`; otherwise the integration test is skipped.

FastAPI dependency overrides allow API tests to use the
test database instead of the application's PostgreSQL database.

The tests cover functionality such as:

- Data extraction and processing.
- Database operations.
- Program and university retrieval.
- Program search, filtering, sorting and pagination.
- Program comparison.
- Request validation and error handling.
- Application configuration.
- Health and readiness endpoints.
- AI document and chunk validation, embedding client, vector store, retriever and RAG service.
- Mocked LLM responses, native tool calling and bounded execution, citation checks and AI route HTTP errors.
- Retrieval and agent evaluation metrics.

The dedicated AI API suite contains 18 tests; the evaluation helper suite contains 14. Live provider evaluation is not part of these automated tests. See [AI Evaluation](ai-evaluation.md) for the separate measured answer-quality baseline.

Backend coverage is measured using pytest-cov. The command below produces the current coverage report; no unverified percentage is reported here.

### Frontend Testing

Frontend testing uses Vitest, React Testing Library and
Mock Service Worker (MSW).

MSW simulates backend API responses, allowing frontend
behavior to be tested independently of a running backend.

The tests cover API communication, component rendering,
user interactions, loading states, error states and
program search and comparison behavior. Dedicated AI API client and AI Assistant tests also cover payloads, errors, timeouts, loading, message rendering, source link safety and conversation reset.

### End-to-End Testing

Playwright verifies complete application workflows across
three browser engines:

- Chromium
- Firefox
- WebKit

The end-to-end suite also runs against the Dockerized
application with a real PostgreSQL database.

This complements isolated backend and frontend tests by verifying integration between application services. The five AI scenarios intercept the AI chat endpoint with deterministic responses, checking navigation, question submission, answer/source/tool display, errors and mobile layout. They do not measure LLM accuracy or require real credentials.

### Deployment Smoke Testing

The deployment smoke test script is located at:

[`scripts/smoke-test.sh`](../scripts/smoke-test.sh)

It verifies the availability of four endpoints:

- `/health`
- `/ready`
- `/api/v1/programs`
- `/api/v1/universities`

Each request has a ten-second timeout. The script exits with a nonzero status if a request fails.

The AI smoke script, [`scripts/smoke-test-ai.sh`](../scripts/smoke-test-ai.sh), also checks health, readiness, AI POST registration in OpenAPI and HTTP 422 for an empty question. It intentionally does not send a valid AI question. Stage 10 CI additionally checks that no real OpenAI key is present and expects HTTP 503 for a valid question on that unconfigured CI backend.

Smoke tests verify basic service availability and selected interface contracts rather than exhaustive application correctness.

## 4. Verified Testing Results

The following results represent the Phase 4 verification baseline from Stage 8. Pytest reported one dependency deprecation warning, not a test failure.

| Check | Result |
|---|---|
| Backend tests | 79 passed |
| Frontend tests | 103 passed |
| Unique E2E test scenarios | 19 |
| E2E test executions | 57 passed |
| Deployment smoke checks | 4 passed |
| ESLint | Passed |
| Frontend production build | Passed |
| Docker image builds | Passed |

The Playwright suite executes 19 test scenarios across
Chromium, Firefox and WebKit, resulting in 57 test executions.

In total, the verified baseline contains 239 automated
test executions and four additional deployment smoke checks.

### Phase 5 recorded local verification

| Check | Result |
|---|---:|
| Backend pytest suite | 227 passed |
| AI tests (included in backend) | 130 passed |
| Evaluation helper tests (included in AI) | 14 passed |
| Vector store tests (included in AI) | 3 passed |
| Dedicated AI REST API tests (included in backend) | 18 passed |
| Frontend Vitest suite | 124 passed (11 files) |
| Unique Playwright scenarios | 24 |
| Playwright executions | 72 passed (3 browser projects) |
| AI Playwright scenarios | 5 (15 executions, included in total) |
| Traditional smoke checks | 4/4 passed |
| AI smoke checks | 4/4 passed (two shared health/readiness checks) |
| ESLint and frontend build | Passed in Stage 9 |

The latest recorded Stage 10 local backend run passed 227 tests with no reported skips; the separate vector suite passed all three tests. The 124 frontend and 72 browser executions were last recorded in the Stage 9 final regression run (2026-12-25). Both smoke scripts and the Docker health checks passed locally during Stage 10 (2026-12-26). The backend, frontend and browser counts total 423 recorded automated test executions across those runs, not a single new Stage 10 run. Nested suite counts must not be added again. Updated Stage 10 remote CI verification is pending.

## 5. Running Tests

### Backend tests

From the repository root with the Python virtual
environment activated:

```bash
python -m pytest -v
```

Run backend tests with coverage:

```bash
python -m pytest --cov=studymatch --cov-report=term-missing
```

For dedicated AI and vector-related checks:

```bash
python -m pytest tests/ai/ -v
python -m pytest tests/ai/test_vector_store.py -v
python -m pytest tests/api/test_ai.py -v
python -m pytest tests/ai/test_evaluation.py -v
```

The vector test database must contain the seeded programs, vector extension and knowledge schema. See [AI Deployment](ai-deployment.md#7-run-automated-tests) for isolated database setup. Verify the integration case is passed rather than skipped.

### Frontend tests

From the frontend directory:

```bash
npm ci
npx vitest run
npm run lint
npm run build
```

### End-to-end tests

From the frontend directory:

```bash
npx playwright install chromium firefox webkit
```

For local development, ensure that the backend is running on port 8000. Playwright starts or reuses Vite on port 5173:

```bash
npx playwright test
```

For testing against the running Docker deployment:

```bash
PLAYWRIGHT_BASE_URL=http://localhost:8080 npx playwright test
```

Setting `PLAYWRIGHT_BASE_URL` skips Vite startup and targets the external application.

List available test executions without running them:

```bash
npx playwright test --list
```

Run only AI browser scenarios against Docker:

```bash
PLAYWRIGHT_BASE_URL=http://localhost:8080 npx playwright test e2e/ai-assistant.spec.ts
```

View the generated HTML test report:

```bash
npx playwright show-report
```

### Deployment smoke tests

From the repository root, with the Docker application running:

```bash
bash scripts/smoke-test.sh
bash scripts/smoke-test-ai.sh
```

To target another published backend port, for example 9000:

```bash
API_URL=http://localhost:9000 bash scripts/smoke-test.sh
API_BASE_URL=http://localhost:9000 bash scripts/smoke-test-ai.sh
```

## 6. Continuous Integration

StudyMatch uses GitHub Actions to automatically verify
application functionality, code quality and build reproducibility.

The CI workflow runs on pushes to any branch, pull requests targeting `main`, and manual workflow triggers.

```mermaid
flowchart TD
    A["Git Push / Pull Request"] --> B["GitHub Actions"]

    B --> C["Backend Tests"]
    B --> D["Frontend Tests and Build"]
    B --> E["Docker Build"]
    B --> F["End-to-End Tests"]

    C --> P["Initialize isolated pgvector database"]
    P --> G["Pytest and Coverage"]
    D --> H["ESLint / Vitest / Build"]
    E --> I["Compose Validation / Image Builds"]

    F --> J["Start Docker Application"]
    J --> K["Readiness Checks"]
    K --> L["Deployment and AI Smoke Tests"]
    L --> Q["No API key and expected HTTP 503"]
    Q --> M["Playwright - Three Browsers"]
    M --> N["Upload Report and Clean Up"]
```

The CI pipeline contains four independent jobs:

| CI job | Checks |
|---|---|
| Backend Tests | SQLite plus isolated pgvector/pg17 service initialized from both SQL scripts, pytest and coverage |
| Frontend Tests and Build | ESLint, Vitest and production build |
| Docker Build | Docker Compose validation and container image builds |
| End-to-End Tests | Docker deployment, readiness checks, both smoke scripts, missing-key and HTTP 503 checks, Playwright |

The E2E job uses a fresh PostgreSQL database initialized
with the bundled seed dataset and knowledge schema. Embeddings are not generated during normal CI. The backend job uses a separate database named `studymatch_vector_test` initialized with `01-init.sql` and `02-knowledge.sql`, with a disposable test connection URL.

The Playwright HTML report is uploaded as a workflow
artifact, and temporary Docker resources are removed
after execution.

The Phase 4 deployment workflow passed CI on the feature branch, pull request #4 and `main` after merging. Stage 10 adds the PostgreSQL vector integration service and AI smoke/missing-credential checks; remote execution of the updated workflow must still be confirmed. CI uses Node.js 24 and Python 3.13 as configured. No real OpenAI API key is required; the live evaluation scripts are run manually because they may incur costs.

Workflow configuration:
[`.github/workflows/ci.yml`](../.github/workflows/ci.yml).

## 7. Engineering Decisions and Trade-offs

| Decision | Rationale |
|---|---|
| SQLite for isolated backend tests | Provides fast and reproducible tests without requiring a running PostgreSQL server |
| MSW for frontend testing | Allows frontend behavior to be tested independently of backend availability |
| Playwright cross-browser testing | Verifies application workflows across different browser engines |
| PostgreSQL in full-stack E2E tests | Complements SQLite-based tests by exercising the actual deployment database |
| Deployment smoke checks | Detects basic service availability problems before running more expensive E2E tests |
| Independent CI jobs | Separates testing and build responsibilities and simplifies failure diagnosis |
| Separate pgvector test database | Exercises PostgreSQL-specific behavior with isolated, rollback-protected synthetic data |
| Mocked AI versus live evaluation | Keeps CI deterministic while separately measuring retrieval and answer quality |

SQLite does not reproduce every PostgreSQL-specific behavior.
Mocked frontend tests do not independently verify the real
backend API contract. End-to-end tests complement these
isolated testing approaches.

## 8. Related Documentation

- [Project README](../README.md)
- [Architecture Documentation](architecture.md)
- [Deployment Documentation](deployment.md)
- [GitHub Actions Workflow](../.github/workflows/ci.yml)
- [Deployment Smoke Tests](../scripts/smoke-test.sh)
- [AI Smoke Tests](../scripts/smoke-test-ai.sh)
- [AI Deployment](ai-deployment.md)
- [AI Evaluation](ai-evaluation.md)
