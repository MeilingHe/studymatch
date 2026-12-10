# StudyMatch

[![CI](https://github.com/MeilingHe/studymatch/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/MeilingHe/studymatch/actions/workflows/ci.yml)

A full-stack web application for discovering, filtering and comparing Computer Science-related master's programs at German TU9 universities.

## Project Overview

StudyMatch helps prospective students explore university programs by providing structured and comparable information collected from official university websites.

The project combines a Python-based data pipeline, a PostgreSQL database, a REST API built with FastAPI, and a responsive React frontend.

StudyMatch is an independently developed portfolio project focusing on full-stack development, data processing, automated testing, reproducible local deployment and software engineering.

## Features

- Web scraping and structured data extraction from official university websites.
- Data collection from nine TU9 universities.
- Dataset containing 18 master's programs.
- Program search, filtering and sorting.
- Individual program detail pages.
- Side-by-side comparison of up to three programs.
- Responsive desktop, tablet and mobile layouts.
- Loading, error and empty states.
- REST API with interactive Swagger documentation.
- Automated backend, frontend and end-to-end testing.
- Full-stack Docker Compose setup with automatic database initialization.
- Centralized environment configuration, logging and API error handling.
- Dedicated application health and database readiness endpoints.
- Persistent PostgreSQL storage with verified backup and restoration.
- Deployment smoke tests and GitHub Actions integration.

## Screenshots

### Home Page

![Home Page](docs/screenshots/home.png)

### Program List

![Program List](docs/screenshots/program-list.png)

### Program Detail

![Program Detail](docs/screenshots/program-detail.png)

### Program Comparison

![Program Comparison](docs/screenshots/comparison.png)

## Technology Stack

| Layer | Technologies |
|---|---|
| Data Pipeline | Python, Requests, BeautifulSoup |
| Database | PostgreSQL 17, SQLAlchemy, Psycopg 3 |
| Backend | FastAPI, Pydantic, Pydantic Settings, Uvicorn |
| Frontend | React, TypeScript, Vite, React Router, CSS |
| Backend Testing | Pytest |
| Frontend Testing | Vitest, React Testing Library, MSW |
| End-to-End Testing | Playwright |
| Infrastructure | Docker, Docker Compose, Nginx |
| Version Control | Git, GitHub |
| Continuous Integration | GitHub Actions |

## System Architecture

The application consists of the following layers:

1. Data Pipeline — retrieves and parses university program information from official websites.
2. Database — stores structured university and program records in PostgreSQL.
3. Backend API — provides REST endpoints through FastAPI and SQLAlchemy.
4. Frontend — allows users to search, filter, inspect and compare programs.

Official university websites → Python data pipeline → PostgreSQL → FastAPI REST API → React frontend

In the Docker setup, Nginx serves the compiled React application and proxies `/api/` requests to FastAPI without rewriting the `/api/v1` prefix.

```mermaid
flowchart LR
    Browser -->|localhost:8080| Nginx[React / Nginx]
    Nginx -->|/api/v1| API[FastAPI / Uvicorn]
    API --> DB[(PostgreSQL 17)]
    Pipeline[Python data pipeline] --> DB
    Seed[01-init.sql] -. first initialization .-> DB
```

The `db`, `backend` and `frontend` services share a Compose network. PostgreSQL uses `pg_isready` and FastAPI uses `/ready` as container health checks. The backend waits for PostgreSQL to become healthy, and the frontend waits for the backend to become healthy. The database uses a persistent named volume. The services use the `unless-stopped` restart policy, which restarts exited containers but does not automatically restart unhealthy containers.

## Database and Data Sources

StudyMatch currently covers nine TU9 universities:

- RWTH Aachen University
- Technische Universität Berlin
- Technische Universität Braunschweig
- Technische Universität Darmstadt
- Technische Universität Dresden
- Leibniz Universität Hannover
- Karlsruhe Institute of Technology (KIT)
- Technical University of Munich (TUM)
- University of Stuttgart

Each program record contains information such as the program name, degree, teaching language, ECTS credits, duration, start semester, admission type and application deadline.

Source URLs and last-checked timestamps are stored to support data transparency and traceability.

## Project Structure

| Directory or file | Description |
|---|---|
| `src/studymatch/` | Python backend and data pipeline |
| `src/studymatch/api/` | REST API endpoints |
| `src/studymatch/api/health.py` | Application liveness and database readiness endpoints |
| `src/studymatch/core/` | Centralized settings, logging and error handling |
| `src/studymatch/db/` | Database configuration |
| `src/studymatch/pipeline/` | Data collection and processing |
| `src/studymatch/schemas/` | API data schemas |
| `frontend/` | React and TypeScript application |
| `frontend/src/` | Frontend source code |
| `frontend/src/config/env.ts` | Centralized frontend API configuration |
| `frontend/e2e/` | Playwright end-to-end tests |
| `tests/` | Backend and pipeline tests |
| `scripts/smoke-test.sh` | Deployment endpoint smoke checks |
| `data/raw/` | Raw website data |
| `Dockerfile` | Backend container image (Python 3.13) |
| `frontend/Dockerfile` | Multi-stage frontend build (Node.js 24 and Nginx) |
| `frontend/nginx.conf` | Static frontend serving, SPA routing and API reverse proxy |
| `frontend/playwright.config.ts` | Local and Docker E2E configuration |
| `docker/postgres/init/01-init.sql` | Initial database schema and seed dataset |
| `docker-compose.yml` | Full-stack service and volume configuration |
| `.env.example` | Root Docker Compose environment template |
| `src/studymatch/.env.example` | Backend environment template |
| `frontend/.env.example` | Frontend environment template |
| `pyproject.toml` | Python project configuration |
| `requirements.txt` | Python dependencies |
| `.github/workflows/ci.yml` | Automated CI workflow |

## Installation and Setup

### Clone the repository

The repository must be accessible to your GitHub account.

```bash
git clone https://github.com/MeilingHe/studymatch.git
cd studymatch
```

## Deployment with Docker Compose (Recommended)

The complete application runs using three containerized services:

- `frontend`: React production build served by Nginx.
- `backend`: FastAPI served by Uvicorn.
- `db`: PostgreSQL 17 with persistent storage.

### Prerequisites

- Git
- Docker and Docker Compose

Python and Node.js do not need to be installed locally to run the Dockerized application.

### 1. Configure the environment

From the repository root:

```bash
cp .env.example .env
```

Do not overwrite an existing configured `.env` file.

For a new installation, configure `POSTGRES_USER`, `POSTGRES_PASSWORD` and `POSTGRES_DB` in the root `.env`. Use URL-safe local development credentials, since Compose constructs the SQLAlchemy connection URL from these values. The default published backend and frontend ports are 8000 and 8080.

For an existing database volume, retain the credentials used when that volume was initialized. Changing `.env` does not change existing database roles or passwords. Keep real `.env` files out of version control.

### 2. Build and start the application

```bash
docker compose config --quiet
docker compose up -d --build --wait --wait-timeout 120
docker compose ps
```

On first startup with an empty database volume, PostgreSQL automatically executes `docker/postgres/init/01-init.sql`. This creates the tables and imports the sample dataset of nine TU9 universities and 18 master's programs. No separate database initialization or scraper commands are required.

Existing initialized volumes are reused; the initialization script is not executed again.

### 3. Access the application

| Service | Default address |
|---|---|
| Frontend | http://localhost:8080 |
| FastAPI backend | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |
| Health check | http://localhost:8000/health |
| Readiness check | http://localhost:8000/ready |
| Programs API | http://localhost:8000/api/v1/programs |
| Universities API | http://localhost:8000/api/v1/universities |
| PostgreSQL | localhost:5432 |

### 4. Verify the application

```bash
curl -fsS http://localhost:8000/health
curl -fsS http://localhost:8000/ready
curl -fsS http://localhost:8080/api/v1/programs
curl -fsS http://localhost:8080/api/v1/universities
```

The seeded database contains 18 programs and nine universities. The last two requests use the Nginx reverse proxy. Open the frontend at http://localhost:8080 to browse the dataset. Published service ports bind to the local loopback interface.

Run the deployment smoke tests from the repository root:

```bash
bash scripts/smoke-test.sh
```

### 5. View logs and stop the application

```bash
docker compose logs -f backend
```

Press Ctrl+C to stop following logs without stopping the containers.

```bash
docker compose down
```

The named PostgreSQL volume is preserved when containers are removed or recreated. Do not use `docker compose down -v` unless you deliberately intend to delete that project's database volume.

## Database Persistence, Backup and Restoration

### Data persistence

PostgreSQL stores data in a project-scoped named volume. Removing containers with `docker compose down` preserves the volume. Starting the same Compose project again reuses its database without rerunning the seed script.

Persistence was verified by removing and recreating the containers in an isolated deployment. PostgreSQL reported that initialization was skipped, and all 18 programs and nine universities remained available.

### Create a database backup

With the Docker application running, execute the following from the repository root. These examples use the default root `.env` configuration. If you started Compose with `--env-file src/studymatch/.env` or a custom `-p` project name, include the same options in every command below.

```bash
mkdir -p backups
docker compose exec -T db sh -c \
  'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB"' \
  > backups/studymatch.sql
```

Check that `pg_dump` completed successfully (exit code 0), then verify the file:

```bash
ls -lh backups/studymatch.sql
test -s backups/studymatch.sql && echo "Backup exists"
```

The `backups/` directory is ignored by Git. Keep backups private. The command overwrites a file of the same name; choose a different filename when retaining an earlier backup.

### Restore into a separate test database

Use a new database name to avoid overwriting application data. The following commands assume `studymatch_restore_test` does not already exist. Stop if database creation or restoration fails.

```bash
docker compose exec -T db sh -c \
  'createdb -U "$POSTGRES_USER" studymatch_restore_test'

docker compose exec -T db sh -c \
  'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d studymatch_restore_test' \
  < backups/studymatch.sql
```

Verify the restored schema and record counts:

```bash
docker compose exec -T db sh -c \
  'psql -U "$POSTGRES_USER" -d studymatch_restore_test -c "\dt"'

docker compose exec -T db sh -c \
  'psql -U "$POSTGRES_USER" -d studymatch_restore_test -c "SELECT COUNT(*) FROM programs;"'

docker compose exec -T db sh -c \
  'psql -U "$POSTGRES_USER" -d studymatch_restore_test -c "SELECT COUNT(*) FROM universities;"'
```

The restoration test completed with exit code 0 and recovered both tables, including all 18 programs and nine universities. The source database remained functional. This verifies restoration at the schema and record-count level, not an exhaustive field-by-field comparison.

## Local Development (Alternative)

Use this workflow when editing the backend or frontend with live reload while running only PostgreSQL in Docker.

### Prerequisites

- Python 3.13
- Node.js and npm (Node.js 24 is the Docker build version)
- Docker and Docker Compose

### 1. Set up Python

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install -e .
```

### 2. Configure environment variables

For a new setup, copy the templates:

```bash
cp .env.example .env
cp src/studymatch/.env.example src/studymatch/.env
cp frontend/.env.example frontend/.env
```

Do not overwrite existing configured environment files.

Set the database credentials in the root `.env` and ensure that `DATABASE_URL` in `src/studymatch/.env` uses the matching credentials and the host `localhost:5432`, with the `postgresql+psycopg://` scheme.

In `frontend/.env`, use:

```dotenv
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

### 3. Start only PostgreSQL

If the full Docker application is running, stop it first to free port 8000. If it was started with a custom Compose project name, use that same name when stopping it.

```bash
docker compose down
docker compose up -d --wait db
```

A new volume is initialized automatically by the SQL seed file. An existing volume retains its data.

### 4. Start the backend

```bash
python -m uvicorn studymatch.main:app --reload
```

Swagger UI: http://localhost:8000/docs

### 5. Start the frontend

In a separate terminal, from the repository root:

```bash
cd frontend
npm ci
npm run dev
```

Frontend: http://localhost:5173

For more frontend-specific commands, see [frontend/README.md](frontend/README.md).

### 6. Optional: refresh the dataset

The SQL seed is a snapshot. To collect data from the university websites again, activate the local Python environment, configure its database connection and run the existing pipeline modules as needed. These commands are not required for a fresh Docker installation.

```bash
python -m studymatch.db.init_db
python -m studymatch.pipeline.uni_stuttgart
python -m studymatch.pipeline.tum
python -m studymatch.pipeline.tu_dresden
python -m studymatch.pipeline.tu_darmstadt
python -m studymatch.pipeline.tu_braunschweig
python -m studymatch.pipeline.tu_berlin
python -m studymatch.pipeline.rwth_aachen
python -m studymatch.pipeline.luh
python -m studymatch.pipeline.kit
```

### Local frontend production build

From `frontend/`:

```bash
npm run lint
npm run build
npm run preview
```

Production preview: http://localhost:4173

## API Documentation

The REST API provides the following endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check backend liveness |
| GET | `/ready` | Check database connectivity; HTTP 503 when unavailable |
| GET | `/api/v1/programs` | Retrieve, search and filter programs |
| GET | `/api/v1/programs/{id}` | Retrieve program details |
| GET | `/api/v1/programs/compare` | Compare selected programs |
| GET | `/api/v1/universities` | Retrieve universities |
| GET | `/api/v1/universities/{id}` | Retrieve university details |

Interactive API documentation is available through Swagger UI.

## Health and Readiness Checks

`GET /health` checks whether the backend is responding without querying the database. `GET /ready` executes a lightweight `SELECT 1` query to verify database connectivity and returns HTTP 503 if the database is unavailable.

```bash
curl -fsS http://localhost:8000/health
curl -fsS http://localhost:8000/ready
```

Both endpoints return HTTP 200 when the application and database are operational. Docker Compose uses readiness to control backend and frontend startup order. These checks complement the application-level error handlers and automated health endpoint tests.

## Logging and Error Handling

StudyMatch implements centralized backend logging and consistent API error handling to improve maintainability, reliability and debugging.

### Logging

- Python standard logging module with configurable log levels.
- HTTP request logging, including method, path, status code and response duration.
- Data pipeline logging for parsed program data, saved HTML files and successful database imports.
- Application logs accessible through Docker Compose.

The default logging level is `INFO`. The `LOG_LEVEL` setting can be configured through the backend environment file or overridden by a process environment variable.

To view backend container logs:

```bash
docker compose logs -f backend
```

### Error Handling

- Standard HTTP error responses for missing resources (404) and invalid requests (422).
- Centralized exception handlers for database connectivity failures (503) and unexpected server errors (500).
- Generic API error responses that do not expose internal exception details.
- User-friendly frontend error messages for API and network failures, with retry functionality on the program list page.
- Database session rollback on exceptions and connection pool validation using SQLAlchemy's `pool_pre_ping=True`.
- Automated backend and frontend tests for exception handling, request logging and error messages.

A manual Docker database outage test verified HTTP 200 during normal operation, HTTP 503 while PostgreSQL was stopped and HTTP 200 after PostgreSQL was restored, without restarting the backend.

## Environment Configuration

StudyMatch uses centralized configuration with Pydantic Settings (`src/studymatch/core/config.py`) for the backend and Vite environment variables (`frontend/src/config/env.ts`) for the frontend.

### Environment Setup

For a new local development setup, create the environment files from the provided templates:

```bash
cp .env.example .env
cp src/studymatch/.env.example src/studymatch/.env
cp frontend/.env.example frontend/.env
```

Do not overwrite existing environment files that contain configuration you still need. Replace placeholder credentials with appropriate local values and keep the PostgreSQL credentials consistent across the environment files.

The root `.env` is used by Docker Compose by default. The backend loads `src/studymatch/.env` for local development, while Vite loads `frontend/.env`. Backend process environment variables take precedence over values in the backend `.env` file, followed by application defaults when applicable.

### Backend Environment Variables

| Variable | Description | Default |
|---|---|---|
| `APP_NAME` | Application name | `StudyMatch` |
| `APP_ENV` | Application environment: `development`, `testing` or `production` | `development` (backend); `production` (Compose fallback) |
| `DATABASE_URL` | SQLAlchemy database connection URL using Psycopg 3 for PostgreSQL | Required; constructed by Compose for the backend container |
| `LOG_LEVEL` | Logging level: `DEBUG`, `INFO`, `WARNING`, `ERROR` or `CRITICAL` | `INFO` |
| `CORS_ORIGINS` | Allowed frontend origins, expressed as a JSON array | Localhost and 127.0.0.1 on ports 5173 and 4173 |

Example for local backend development (replace the placeholder credentials):

```dotenv
APP_NAME=StudyMatch
APP_ENV=development
LOG_LEVEL=INFO
DATABASE_URL=postgresql+psycopg://your_user:your_password@localhost:5432/studymatch
CORS_ORIGINS=["http://localhost:5173","http://127.0.0.1:5173","http://localhost:4173","http://127.0.0.1:4173"]
```

### Docker Compose Environment Variables

| Variable | Description |
|---|---|
| `POSTGRES_USER` | PostgreSQL username |
| `POSTGRES_PASSWORD` | PostgreSQL password |
| `POSTGRES_DB` | PostgreSQL database name |
| `BACKEND_PORT` | Published backend port (default: `8000`) |
| `FRONTEND_PORT` | Published frontend port (default: `8080`) |

Compose constructs the backend's `DATABASE_URL` from the PostgreSQL credentials using the internal database hostname `db` and port `5432`. A separate `DOCKER_DATABASE_URL` is not required. Compose also passes `APP_ENV` and `LOG_LEVEL` into the backend container, using `production` and `INFO` as fallbacks. The `production` setting does not imply a hardened production deployment.

### Frontend Environment Variables

| Variable | Description | Local development value |
|---|---|---|
| `VITE_API_BASE_URL` | Backend API base URL | `http://localhost:8000/api/v1` |

The `/api/v1` prefix must be preserved. In Docker, the frontend receives `/api/v1` as a build argument and Nginx proxies API requests to the backend. Vite environment variables are embedded in the frontend build and must not contain secrets.

### Docker Configuration

The standard Docker setup uses the root `.env`:

```bash
docker compose up -d --build --wait --wait-timeout 120
```

Alternatively, if `src/studymatch/.env` contains the required PostgreSQL variables, explicitly select that file:

```bash
docker compose --env-file src/studymatch/.env config --quiet
docker compose --env-file src/studymatch/.env up -d --build --wait --wait-timeout 120
```

Use the same environment-file selection for subsequent Compose commands. The `--env-file` option supplies variables for Compose interpolation; the Compose service configuration determines which values are passed into containers. Real environment files are not copied into Docker images.

### Security and Testing

- Private local `.env` files are excluded from Git and Docker build contexts; public `.env.example` templates contain placeholders rather than private credentials.
- Backend tests use an isolated in-memory SQLite database and set `APP_ENV=testing` and `DATABASE_URL` before importing the application.
- Configuration tests verify defaults, environment overrides and validation of unsupported settings without loading the local backend `.env` file.
- GitHub Actions uses SQLite for backend tests and disposable PostgreSQL credentials for Docker and end-to-end jobs. Real credentials are not required for these checks.

Run the configuration tests from the repository root:

```bash
python -m pytest tests/core/test_config.py -v
```

## Automated Testing

StudyMatch includes automated tests at multiple levels:

- Data pipeline and parser testing.
- Backend API testing.
- Centralized configuration testing.
- Frontend API unit testing.
- React component testing.
- Frontend integration testing.
- Browser-based end-to-end testing.

The project uses Pytest, Vitest, React Testing Library, Mock Service Worker and Playwright.

### Verified test results

| Check | Result |
|---|---|
| Backend (Pytest) | 79 passed |
| Frontend (Vitest) | 103 passed |
| End-to-end (Playwright) | 57 passed across three browsers |
| Deployment smoke checks | 4 passed |
| ESLint and frontend production build | Passed |

These are the local Stage 8 verification results: 239 automated test executions and four endpoint smoke checks. Pytest reported one dependency deprecation warning, not a test failure.

### Backend tests

From the repository root, with the Python virtual environment activated:

```bash
python -m pytest -v
```

### Frontend tests

From `frontend/`, after installing dependencies with `npm ci`:

```bash
npm run test:run
npm run lint
npm run build
```

### End-to-end tests

From `frontend/`, install the browser binaries if needed:

```bash
npx playwright install chromium firefox webkit
```

For local development, ensure the backend is available at port 8000. Playwright starts or reuses the Vite server on port 5173:

```bash
npx playwright test --reporter=list
```

For Docker testing, start the complete application first (from the root). Then run the existing tests from `frontend/`:

```bash
PLAYWRIGHT_BASE_URL=http://localhost:8080 npx playwright test --reporter=list
```

When `PLAYWRIGHT_BASE_URL` is provided, Playwright skips the Vite startup step and targets the external application.

**Verified Docker E2E result:** 57 passed, 0 failed across Chromium, Firefox and WebKit (19 tests per browser). A separate Compose project with a new database volume also successfully initialized the schema and all 27 seed records.

To generate and view an HTML report, run the tests without `--reporter=list`, then use `npx playwright show-report`.

### Deployment smoke tests

From the repository root, with the deployed application running:

```bash
./scripts/smoke-test.sh
```

The script checks `/health`, `/ready`, `/api/v1/programs` and `/api/v1/universities`. Each request has a ten-second timeout. The script stops on a failed check and returns a nonzero exit code. It verifies endpoint availability rather than every response field.

To target a different published backend port, for example 9000:

```bash
API_URL=http://localhost:9000 ./scripts/smoke-test.sh
```

All four smoke checks passed against both the fresh deployment and the original deployment.

## Deployment Verification

The deployment was verified on December 10, 2026 using a fresh GitHub clone of the deployment feature branch and a separate Docker Compose project with disposable credentials created from the environment templates.

| Verification | Result |
|---|---|
| Fresh clone and container startup | Passed |
| Independent database volume and network | Created successfully |
| Automatic database initialization | 18 programs and 9 universities |
| Health and readiness | HTTP 200 for both endpoints |
| Nginx API reverse proxy | Passed |
| Data persistence after container recreation | 18 programs and 9 universities retained |
| PostgreSQL backup and restoration | Both tables restored; expected record counts matched |
| Deployment smoke checks | 4/4 passed on both deployments |
| Original deployment restored | All services running; dataset retained |

The Docker builds reused available build cache; the database volume was newly created. The verification demonstrates reproducible local deployment, not public production hosting.

## Continuous Integration

StudyMatch uses GitHub Actions to automatically verify code quality, application functionality and build reproducibility.

The CI pipeline consists of four independent jobs:

| Job | Checks |
|---|---|
| Backend Tests | Backend unit, integration and API tests with Pytest, including a coverage report |
| Frontend Tests and Build | ESLint, Vitest, TypeScript compilation and production build |
| Docker Build | Docker Compose configuration validation and backend and frontend image builds |
| End-to-End Tests | Deployment smoke checks followed by full-stack Playwright tests against Docker Compose with a fresh, automatically seeded PostgreSQL database, across Chromium, Firefox and WebKit |

The workflow runs automatically on pushes to any branch and on pull requests targeting `main`. It can also be triggered manually.

The E2E job runs the smoke test script after application readiness checks and before Playwright. It uploads the Playwright HTML report as a workflow artifact and removes the temporary Docker Compose environment after execution. The newly added CI smoke test step is implemented locally and awaits verification on GitHub Actions.

Workflow configuration: [`.github/workflows/ci.yml`](.github/workflows/ci.yml).

## Limitations

StudyMatch is currently a portfolio MVP rather than a production service.

The dataset is limited to 18 Computer Science-related master's programs across nine TU9 universities. The bundled SQL seed is a snapshot rather than a live feed. The Docker configuration is intended for local development and portfolio demonstrations, not a hardened public production deployment.

University program information may change over time. Users should always consult the linked official university websites before making application decisions.

## Development Roadmap

- [x] Phase 1 — Data Pipeline
- [x] Phase 2 — Backend API
- [x] Phase 3 — Frontend
- [ ] Phase 4 — Engineering
- [ ] Phase 5 — AI/RAG

Phase 4 implementation and local verification are complete: backend and API testing, frontend and E2E testing, full-stack Dockerization, GitHub Actions CI, centralized logging and error handling, environment configuration, health and readiness endpoints, reproducible local deployment, data persistence, backup and restoration, and deployment smoke testing. Final CI verification and integration into `main` remain pending.

Future development will focus on AI-powered functionality while maintaining the existing engineering and testing foundations.
