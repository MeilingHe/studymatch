# StudyMatch — Testing and Continuous Integration

## 1. Testing Strategy

StudyMatch uses automated testing at multiple levels to verify
data processing, backend functionality, frontend behavior,
application integration and deployment reliability.

The testing strategy combines isolated tests, integration tests,
real-browser end-to-end tests and deployment smoke checks.

## 2. Testing Levels

| Test type | Tools | Purpose |
|---|---|---|
| Data pipeline tests | Pytest | Verify data extraction, parsing and processing |
| Backend unit tests | Pytest | Verify individual functions and application logic |
| Backend integration tests | Pytest, SQLite | Verify database interactions and data persistence logic |
| API tests | Pytest, HTTPX | Verify endpoint behavior, validation and HTTP responses |
| Configuration tests | Pytest | Verify environment configuration, defaults and validation |
| Frontend unit tests | Vitest | Verify utility functions and API communication logic |
| Frontend component tests | Vitest, React Testing Library | Verify component rendering and user interactions |
| Frontend integration tests | React Testing Library, MSW | Verify application behavior with mocked API responses |
| End-to-end tests | Playwright | Verify complete user workflows in real browsers |
| Deployment smoke tests | Bash, curl | Verify deployed endpoint availability |
| Docker build checks | Docker Compose | Verify configuration validity and container image builds |

## 3. Testing Approach

### Backend Testing

Backend tests use an isolated in-memory SQLite database
to provide lightweight and reproducible test execution.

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

Backend coverage is measured using pytest-cov. The command below produces the current coverage report; no unverified percentage is reported here.

### Frontend Testing

Frontend testing uses Vitest, React Testing Library and
Mock Service Worker (MSW).

MSW simulates backend API responses, allowing frontend
behavior to be tested independently of a running backend.

The tests cover API communication, component rendering,
user interactions, loading states, error states and
program search and comparison behavior.

### End-to-End Testing

Playwright verifies complete application workflows across
three browser engines:

- Chromium
- Firefox
- WebKit

The end-to-end suite also runs against the Dockerized
application with a real PostgreSQL database.

This complements isolated backend and frontend tests by
verifying integration between application services.

### Deployment Smoke Testing

The deployment smoke test script is located at:

[`scripts/smoke-test.sh`](../scripts/smoke-test.sh)

It verifies the availability of four endpoints:

- `/health`
- `/ready`
- `/api/v1/programs`
- `/api/v1/universities`

Each request has a ten-second timeout. The script exits with a nonzero status if a request fails.

Smoke tests verify basic service availability rather than
exhaustive application correctness.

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

View the generated HTML test report:

```bash
npx playwright show-report
```

### Deployment smoke tests

From the repository root, with the Docker application running:

```bash
bash scripts/smoke-test.sh
```

To target another published backend port, for example 9000:

```bash
API_URL=http://localhost:9000 bash scripts/smoke-test.sh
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

    C --> G["Pytest and Coverage"]
    D --> H["ESLint / Vitest / Build"]
    E --> I["Compose Validation / Image Builds"]

    F --> J["Start Docker Application"]
    J --> K["Readiness Checks"]
    K --> L["Deployment Smoke Tests"]
    L --> M["Playwright - Three Browsers"]
    M --> N["Upload Report and Clean Up"]
```

The CI pipeline contains four independent jobs:

| CI job | Checks |
|---|---|
| Backend Tests | Pytest and backend coverage reporting |
| Frontend Tests and Build | ESLint, Vitest and production build |
| Docker Build | Docker Compose validation and container image builds |
| End-to-End Tests | Docker deployment, readiness checks, smoke tests and Playwright |

The E2E job uses a fresh PostgreSQL database initialized
with the bundled seed dataset.

The Playwright HTML report is uploaded as a workflow
artifact, and temporary Docker resources are removed
after execution.

The deployment workflow passed CI on the feature branch, pull request #4 and `main` after merging.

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
