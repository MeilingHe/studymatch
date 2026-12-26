# StudyMatch — Installation and Deployment

This guide contains detailed local deployment, development, configuration and operational instructions for the current MVP, including the Phase 5 AI integration. See the [project overview](../README.md) for a shorter Quick Start.

## Quick Start

The complete application runs using three containerized services:

- `frontend`: React production build served by Nginx.
- `backend`: FastAPI served by Uvicorn.
- `db`: PostgreSQL 17 with pgvector and persistent storage.

### Prerequisites

- Git
- Docker and Docker Compose

Python and Node.js do not need to be installed locally to run the Dockerized non-AI application. Host Python 3.13 and project dependencies are required for host-side AI knowledge preparation/ingestion, evaluation and automated backend tests; Node.js 24 is used for local frontend tests/builds. An OpenAI API key is optional for non-AI browsing and required for live AI requests. See [AI Deployment](ai-deployment.md).

### 1. Clone the repository

The repository must be accessible to your GitHub account.

```bash
git clone https://github.com/MeilingHe/studymatch.git
cd studymatch
```

### 2. Configure the environment

From the repository root, for a new installation only:

```bash
cp .env.example .env
```

Do not overwrite an existing configured `.env` file.

For a new installation, configure `POSTGRES_USER`, `POSTGRES_PASSWORD` and `POSTGRES_DB` in the root `.env`. Use URL-safe local development credentials, since Compose constructs the SQLAlchemy connection URL from these values. The default published backend and frontend ports are 8000 and 8080.

For an existing database volume, retain the credentials used when that volume was initialized. Changing `.env` does not change existing database roles or passwords. Keep real `.env` files out of version control. For optional live AI functionality, configure the backend environment file `src/studymatch/.env` as described in [AI Deployment](ai-deployment.md); the root Compose file handles the database settings.

### 3. Build and start the application

```bash
docker compose config --quiet
docker compose up -d --build --wait --wait-timeout 120
docker compose ps
```

On first startup with an empty database volume, the pgvector-enabled PostgreSQL service automatically executes `docker/postgres/init/01-init.sql` and `02-knowledge.sql`. These create the schemas, enable the vector extension and import the sample dataset of nine TU9 universities and 18 master's programs. No separate scraper is required for ordinary program browsing. Embeddings are not generated at startup; follow [AI Deployment](ai-deployment.md) to prepare and ingest knowledge for live RAG.

Existing initialized volumes are reused and initialization scripts are not executed again. If upgrading an older volume, back it up and apply the knowledge schema explicitly as documented in the AI guide; do not delete the volume to apply the schema.

### 4. Access the application

| Service | Default address |
|---|---|
| Frontend | http://localhost:8080 |
| AI Assistant | http://localhost:8080/ai-assistant |
| FastAPI backend | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |
| Health check | http://localhost:8000/health |
| Readiness check | http://localhost:8000/ready |
| Programs API | http://localhost:8000/api/v1/programs |
| Universities API | http://localhost:8000/api/v1/universities |
| AI chat API (POST) | http://localhost:8000/api/v1/ai/chat |
| PostgreSQL | localhost:5432 |

### 5. Verify the application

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
bash scripts/smoke-test-ai.sh
```

Both scripts validate basic service behavior without submitting a valid AI question. The AI smoke script needs host `python3` for OpenAPI parsing. Live AI operation requires configured credentials and, for knowledge retrieval, ingested embeddings; see [AI Deployment](ai-deployment.md).

### 6. View logs and stop the application

```bash
docker compose logs -f backend
```

Press Ctrl+C to stop following logs without stopping the containers.

```bash
docker compose down
```

The named PostgreSQL volume is preserved when containers are removed or recreated. Do not use `docker compose down -v` unless you deliberately intend to delete that project's database volume.

For the alternative backend environment-file setup, see [Environment configuration](#environment-configuration). Use the same Compose project name and environment-file selection for all subsequent commands.

## Local Development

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

If the full Docker application is running, stop it first to free port 8000. If it was started with a custom Compose project name or an explicit `--env-file`, use those same options when stopping it and starting PostgreSQL again.

```bash
docker compose down
docker compose up -d --wait db
```

A new volume is initialized automatically by the relational seed and vector schema SQL files. An existing volume retains its data; apply the vector schema if upgrading from an older database.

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

AI Assistant: http://localhost:5173/ai-assistant

For more frontend-specific commands, see [frontend/README.md](../frontend/README.md).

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

### Environment Configuration

StudyMatch uses centralized configuration with Pydantic Settings (`src/studymatch/core/config.py`) for the backend and Vite environment variables (`frontend/src/config/env.ts`) for the frontend.

The root `.env` is used by Docker Compose by default. The backend loads `src/studymatch/.env` for local development, while Vite loads `frontend/.env`. Backend process environment variables take precedence over values in the backend `.env` file, followed by application defaults when applicable. See the Local Development section above for template setup.

#### Backend Environment Variables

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

#### AI Backend Environment Variables

The AI configuration lives in `src/studymatch/.env`. Compose loads this backend file at runtime when present; its explicit service-level `DATABASE_URL` takes precedence for containers. The host Python scripts instead use the local database connection. See [AI Deployment](ai-deployment.md#2-environment-configuration) for configuration examples and knowledge installation. Keep credentials out of Git and frontend variables. Changes require backend recreation for Docker.

#### Docker Compose Environment Variables

| Variable | Description |
|---|---|
| `POSTGRES_USER` | PostgreSQL username |
| `POSTGRES_PASSWORD` | PostgreSQL password |
| `POSTGRES_DB` | PostgreSQL database name |
| `BACKEND_PORT` | Published backend port (default: `8000`) |
| `FRONTEND_PORT` | Published frontend port (default: `8080`) |

Compose constructs the backend's `DATABASE_URL` from the PostgreSQL credentials using the internal database hostname `db` and port `5432`. A separate `DOCKER_DATABASE_URL` is not required. Compose also passes `APP_ENV` and `LOG_LEVEL` into the backend container, using `production` and `INFO` as fallbacks. The `production` setting does not imply a hardened production deployment.

#### Frontend Environment Variables

| Variable | Description | Local development value |
|---|---|---|
| `VITE_API_BASE_URL` | Backend API base URL | `http://localhost:8000/api/v1` |

The `/api/v1` prefix must be preserved. In Docker, the frontend receives `/api/v1` as a build argument and Nginx proxies API requests to the backend. Vite environment variables are embedded in the frontend build and must not contain secrets.

#### Docker Configuration

The standard Docker setup uses the root `.env`, as shown in the Quick Start.

Alternatively, if `src/studymatch/.env` contains the required PostgreSQL variables, explicitly select that file:

```bash
docker compose --env-file src/studymatch/.env config --quiet
docker compose --env-file src/studymatch/.env up -d --build --wait --wait-timeout 120
```

Use the same environment-file selection for subsequent Compose commands. The `--env-file` option supplies variables for Compose interpolation; the Compose service configuration determines which values are passed into containers. Real environment files are not copied into Docker images.

#### Security and Testing

- Private local `.env` files are excluded from Git and Docker build contexts; public `.env.example` templates contain placeholders rather than private credentials.
- Most backend tests use isolated in-memory SQLite. Vector integration tests use a separate PostgreSQL database with pgvector and synthetic vectors, configured by `TEST_VECTOR_DATABASE_URL`.
- Configuration tests verify defaults, environment overrides and validation of unsupported settings without loading the local backend `.env` file.
- GitHub Actions uses SQLite and an isolated PostgreSQL/pgvector database for backend tests, and disposable database credentials for Docker/E2E jobs. Stage 10 configures AI endpoint smoke and missing-credential checks. Real provider credentials are not required; live evaluations are manual operations.

Run the configuration tests from the repository root:

```bash
python -m pytest tests/core/test_config.py -v
```

## Operational Details

### Logging and Error Handling

StudyMatch implements centralized backend logging and consistent API error handling to improve maintainability, reliability and debugging.

#### Logging

- Python standard logging module with configurable log levels.
- HTTP request logging, including method, path, status code and response duration.
- Data pipeline logging for parsed program data, saved HTML files and successful database imports.
- Application logs accessible through Docker Compose.

The default logging level is `INFO`. The `LOG_LEVEL` setting can be configured through the backend environment file or overridden by a process environment variable.

To view backend container logs:

```bash
docker compose logs -f backend
```

#### Error Handling

- Standard HTTP error responses for missing resources (404) and invalid requests (422).
- Centralized exception handlers for database connectivity failures (503) and unexpected server errors (500).
- Generic API error responses that do not expose internal exception details.
- User-friendly frontend error messages for API and network failures, with retry functionality on the program list page.
- Database session rollback on exceptions and connection pool validation using SQLAlchemy's `pool_pre_ping=True`.
- Automated backend and frontend tests for exception handling, request logging and error messages.
- AI route validation and bounded concurrency with safe 422/429/502/503/500 responses. Missing AI configuration does not prevent non-AI program endpoints from operating.

A manual Docker database outage test verified HTTP 200 during normal operation, HTTP 503 while PostgreSQL was stopped and HTTP 200 after PostgreSQL was restored, without restarting the backend.

### Database Persistence, Backup and Restoration

#### Data persistence

PostgreSQL stores data in a project-scoped named volume. Removing containers with `docker compose down` preserves the volume. Starting the same Compose project again reuses its database without rerunning the seed script.

Persistence was verified by removing and recreating the containers in an isolated deployment. PostgreSQL reported that initialization was skipped, and all 18 programs and nine universities remained available.

#### Create a database backup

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

#### Restore into a separate test database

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

The recorded Phase 4 restoration test completed with exit code 0 and recovered both relational tables, including all 18 programs and nine universities. The source database remained functional. This verifies the earlier relational snapshot at schema and record-count level, not an exhaustive field-by-field comparison. A current backup also includes knowledge tables and stored vectors when present; restore into a pgvector-compatible database. Vector-level restoration has not been separately established by the recorded Phase 4 test.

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

### Phase 5 Stage 10 local smoke verification

The recorded 2026-12-26 local run started the existing Docker stack with all three services healthy and passed both smoke scripts (four checks each, including shared health/readiness checks). The full backend suite passed 227 tests. The new CI configuration checks pgvector integration and AI behavior without credentials. Remote verification and any fresh-volume AI deployment verification are separate from these existing-stack results and must not be inferred from them.

## Troubleshooting

| Problem | Suggested action |
|---|---|
| Docker unavailable | Start Docker Desktop or Docker Engine |
| Missing configuration | Compare the selected environment file with the appropriate `.env.example` |
| Port conflict | Check which local process or container is using the published port |
| Unhealthy or exited container | Inspect `docker compose ps` and `docker compose logs --tail=100` |
| Database authentication failure | Check credentials against those used to initialize the existing volume |
| Missing vector extension or knowledge table | Back up the volume and follow the schema setup in [AI Deployment](ai-deployment.md) |
| AI endpoint returns HTTP 503 | Check AI configuration and database availability; non-AI browsing should remain usable when the key is absent |

Use the same Compose project name and environment-file options throughout. Do not delete the database volume as a routine troubleshooting step.

## Related Documentation

- [Project README](../README.md)
- [Architecture](architecture.md)
- [Testing and CI](testing.md)
- [Frontend development](../frontend/README.md)
- [AI Architecture](ai-architecture.md)
- [AI Deployment](ai-deployment.md)
- [AI Evaluation](ai-evaluation.md)
