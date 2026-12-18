# StudyMatch

[![CI](https://github.com/MeilingHe/studymatch/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/MeilingHe/studymatch/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.13-3776AB)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688)
![React](https://img.shields.io/badge/Frontend-React-61DAFB)
![TypeScript](https://img.shields.io/badge/Language-TypeScript-3178C6)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-336791)
![Docker Compose](https://img.shields.io/badge/Deployment-Docker_Compose-2496ED)

A full-stack web application for discovering, filtering and comparing computer science-related master's programs at Germany's TU9 universities.

## Project Overview

StudyMatch helps prospective students explore master's programs through structured, comparable information collected from official university websites. The current MVP covers **18 master's programs across all nine TU9 universities**.

The application combines a Python data collection and processing pipeline, PostgreSQL, a REST API built with FastAPI, and a responsive React frontend.

Developed independently as a portfolio project, StudyMatch demonstrates the software development lifecycle: data acquisition, database design, API development, frontend implementation, automated testing, continuous integration, reproducible containerized deployment, LLM integration and preparation of a source-backed RAG knowledge base.

**Engineering verification:** Phase 5, Stage 3 local validation passed all 127 backend tests (including 48 AI tests), with 97% AI package statement coverage. The knowledge preparation pipeline generated 97 chunks from 90 source documents covering 18 programs at nine universities. The Phase 4 baseline includes 103 frontend tests, 57 browser test executions and four deployment smoke checks.

**Explore:** [Application preview](#application-preview) · [Technology stack](#technology-stack) · [Quick start](#quick-start) · [AI Integration](#ai-integration) · [Testing & CI](#testing--ci) · [Documentation](#related-documentation) · [Roadmap](#development-roadmap)


## Application Preview

### Homepage

Explore Computer Science-related master's programs across all nine TU9 universities.

![Homepage](docs/screenshots/home.png)

### Program Search and Filtering

Search, filter and sort programs by university, teaching language and other supported criteria.

![Program Search](docs/screenshots/programs.png)

### Program Detail

View structured program information, admission requirements, application deadlines and official source links.

![Program Detail](docs/screenshots/program-detail.png)

### Program Comparison

Compare up to three master's programs side by side.

![Program Comparison](docs/screenshots/compare.png)

### API Documentation — Swagger UI

Explore the FastAPI REST endpoints, application health checks, database readiness checks and response schemas.

![Swagger UI](docs/screenshots/swagger.png)

## Features

### Application functionality

- Automated collection and structured extraction of program information from official university websites.
- Dataset of 18 master's programs across nine TU9 universities, stored in PostgreSQL.
- REST API with search, filtering, sorting and pagination.
- Interactive program search and filtering, with individual program detail pages.
- Side-by-side comparison of up to three programs.
- Responsive desktop, tablet and mobile layouts, with loading, error and empty states.
- Source links and last-checked timestamps for data traceability.

### Software engineering

- Automated backend, frontend and cross-browser end-to-end testing.
- REST API documentation with OpenAPI and Swagger UI.
- Reproducible Docker Compose deployment with automatic database initialization.
- Centralized environment configuration, logging and API error handling.
- Dedicated application health and database readiness endpoints.
- Persistent PostgreSQL storage with verified backup and restoration.
- Deployment smoke tests and GitHub Actions continuous integration.

## Technology Stack

| Layer | Technologies |
|---|---|
| Data collection and processing | Python 3.13, Requests, BeautifulSoup |
| Backend API | FastAPI, Uvicorn |
| AI integration | OpenAI Python SDK (native), Responses API, configurable LLM |
| AI knowledge preparation | JSON, JSONL, Pydantic, tiktoken |
| ORM and database driver | SQLAlchemy, Psycopg 3 |
| Data validation and configuration | Pydantic, Pydantic Settings |
| Database | PostgreSQL 17 |
| Frontend | React, TypeScript, Vite, CSS |
| Client-side routing | React Router |
| Backend testing | Pytest, HTTPX, pytest-cov |
| Backend test database | SQLite (in-memory) |
| Frontend testing | Vitest, React Testing Library, MSW |
| End-to-end testing | Playwright (Chromium, Firefox, WebKit) |
| Containerization | Docker, Docker Compose |
| Frontend serving and reverse proxy | Nginx |
| Continuous integration | GitHub Actions |
| API documentation | OpenAPI, Swagger UI |
| Version control | Git, GitHub |

## System Architecture

```mermaid
flowchart LR
    Browser -->|localhost:8080| Nginx[React / Nginx]
    Nginx -->|/api/v1| API[FastAPI / Uvicorn]
    API --> DB[(PostgreSQL 17)]
    Pipeline[Python data pipeline] --> DB
    Seed[01-init.sql] -. first initialization .-> DB
```

The Python pipeline collects and imports university data into PostgreSQL. FastAPI exposes the data through a REST API. Nginx serves the compiled React application and proxies API requests to FastAPI; React executes in the browser.

For the data model, request flow and engineering decisions, see [Architecture Documentation](docs/architecture.md).

## Quick Start

### Prerequisites

Git, Docker Engine or Docker Desktop, and Docker Compose. Python and Node.js are not required for the containerized setup.

### Run with Docker Compose

Clone the repository (your GitHub account must have access):

```bash
git clone https://github.com/MeilingHe/studymatch.git
cd studymatch
```

For a new installation only, copy the environment template:

```bash
cp .env.example .env
```

Configure `POSTGRES_USER`, `POSTGRES_PASSWORD` and `POSTGRES_DB` in the root `.env` using URL-safe local credentials. Do not overwrite an existing configured file or change credentials for an initialized volume without updating the database itself.

```bash
docker compose config --quiet
docker compose up -d --build --wait --wait-timeout 120
docker compose ps
```

A new PostgreSQL volume automatically initializes the schema and loads 18 programs and nine universities from the bundled SQL seed. No scraping is required at startup.

| Service | Default URL |
|---|---|
| Frontend | http://localhost:8080 |
| Backend | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |

Verify the running application:

```bash
bash scripts/smoke-test.sh
```

Stop the application without deleting its database:

```bash
docker compose down
```

Do not use `docker compose down -v` unless you intend to delete the project's database volume. See [Deployment Documentation](docs/deployment.md) for configuration, alternative environment-file selection, troubleshooting and backup/restore instructions.

## Local Development

For live reload, run PostgreSQL in Docker and start FastAPI and Vite locally. The development setup requires Python 3.13 and Node.js (24 is used in the Docker build).

See the [local development guide](docs/deployment.md#local-development) for environment setup and full startup commands, and [Frontend Documentation](frontend/README.md) for frontend-specific workflows.

## API Documentation

The REST API provides the following endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API entry point |
| GET | `/health` | Check backend liveness |
| GET | `/ready` | Check database connectivity; HTTP 503 when unavailable |
| GET | `/api/v1/programs` | Retrieve, search, filter, sort and paginate programs |
| GET | `/api/v1/programs/{program_id}` | Retrieve program details |
| GET | `/api/v1/programs/compare` | Compare selected programs |
| GET | `/api/v1/universities` | Retrieve universities |
| GET | `/api/v1/universities/{university_id}` | Retrieve university details |

Interactive documentation: [Swagger UI](http://localhost:8000/docs) and [OpenAPI schema](http://localhost:8000/openapi.json).

For detailed query parameters, validation constraints and response schemas, refer to Swagger UI.

### Example Requests

Search programs by name:

```bash
curl -fsS "http://localhost:8000/api/v1/programs?search=Software"
```

Filter by university and sort in descending order:

```bash
curl -fsS "http://localhost:8000/api/v1/programs?university=TUM&sort_order=desc"
```

Paginate results:

```bash
curl -fsS "http://localhost:8000/api/v1/programs?limit=5&offset=0"
```

Compare two programs:

```bash
curl -fsS "http://localhost:8000/api/v1/programs/compare?ids=8&ids=9"
```

The comparison API supports two to five program IDs, while the frontend supports comparing up to three programs. Example IDs refer to the current seed dataset.

### Health and Readiness Checks

`GET /health` checks whether the backend is responding without querying the database. `GET /ready` executes a lightweight `SELECT 1` query to verify database connectivity and returns HTTP 503 if the database is unavailable.

```bash
curl -fsS http://localhost:8000/health
curl -fsS http://localhost:8000/ready
```

Both endpoints return HTTP 200 when the application and database are operational. Docker Compose uses readiness to control backend and frontend startup order. These checks complement the application-level error handlers and automated health endpoint tests.

## AI Integration

StudyMatch integrates the OpenAI Responses API through the native OpenAI Python SDK as the foundation for its AI Assistant. The initial LLM integration is available through the Python backend client; the AI REST endpoint and chat interface are not implemented yet.

### Configuration

For local Python development, configure the following environment variables in the backend `src/studymatch/.env` file. Keep existing database settings unchanged.

```dotenv
OPENAI_API_KEY=your_api_key
OPENAI_MODEL=gpt-6.1-terra
OPENAI_TIMEOUT=30
OPENAI_MAX_RETRIES=2
OPENAI_MAX_OUTPUT_TOKENS=1024
```

The API key is optional for existing non-AI functionality but required for real LLM requests. Keep the actual key out of Git, Docker build contexts, frontend code and logs. These are example settings; model availability may change, and the model can be replaced through configuration without changing the LLM client.

### Implemented Features

- Configurable LLM integration using the native SDK, without LangChain or LangGraph.
- Reusable OpenAI Responses API client with dependency injection.
- Centralized system prompt management.
- Input validation and output token limits.
- API error handling, logging, timeouts and bounded retries.
- Mock-based automated testing.
- Source-backed knowledge documents with schema validation and token-based chunking.
- Reproducible local preparation pipeline preserving document and source metadata.

### Knowledge Base Preparation

StudyMatch maintains a source-backed knowledge base for Computer Science-related master's programs at all nine TU9 universities. It complements the structured PostgreSQL program dataset with admission requirements, application procedures, language requirements, curriculum information and program descriptions.

The current knowledge base contains 90 documents across all 18 programs, with five document categories per program. Each document includes a stable document ID, its associated program ID, university, program name, document category, title, source URL, verification date, language and text. Program IDs correspond to the existing structured dataset; they are not renumbered to fill gaps. Summaries are based on official university information and should be checked against the original sources before making application decisions.

#### Document Preparation

The preparation pipeline validates documents, normalizes whitespace and splits longer texts into overlapping token-based chunks while preserving source metadata. Short documents are kept as single chunks when they fit within the configured token limit.

Default chunking configuration:

| Setting | Value |
|---|---|
| Maximum chunk size | 500 tokens |
| Configured overlap | 50 tokens |
| Tokenizer | `cl100k_base` |

From the project root, using the configured Python virtual environment with project dependencies installed, run:

```bash
python scripts/prepare_knowledge.py
```

| Path | Purpose |
|---|---|
| `data/knowledge/documents.json` | Version-controlled source knowledge documents |
| `data/knowledge/chunks.jsonl` | Generated chunks in JSON Lines format; ignored by Git and regenerated locally |

The local preparation run produced the following results on 2026-12-18:

| Metric | Result |
|---|---:|
| Universities | 9 |
| Master's programs | 18 |
| Source documents | 90 |
| Generated chunks | 97 |
| Total chunk tokens | 30,723 |
| Minimum chunk size | 52 tokens |
| Maximum chunk size | 500 tokens |
| Average chunk size | 316.73 tokens |

The generated chunks will be used for embedding generation and vector storage in subsequent stages. Document preparation runs locally without OpenAI API credentials or paid API calls. The tokenizer may need to download its vocabulary on first use in a fresh environment.

### Testing

From the project root, using the configured Python virtual environment, run the AI unit tests:

```bash
python -m pytest tests/ai/ -v
```

To measure AI package statement coverage:

```bash
python -m pytest tests/ai/ --cov=studymatch.ai --cov-report=term-missing
```

The automated AI tests use mocks or test configuration and do not require real API credentials or consume OpenAI API credits.

For an optional manual connection smoke test with real API credentials:

```bash
python - <<'PY'
from studymatch.ai.llm_client import LLMClient

client = LLMClient()
print(client.generate("Introduce yourself in two sentences."))
PY
```

This makes a real API request and may incur charges. Manual testing has also verified basic generation, general knowledge, German-language responses, acknowledgement of missing verified information, and refusal to guarantee admission.

See [AI Architecture](docs/ai-architecture.md) for the design and planned implementation. Knowledge base preparation is implemented, but embeddings, vector retrieval, RAG, agent tool calling, the AI REST endpoint and the chat interface will be implemented in subsequent stages. The current LLM client does not retrieve documents or maintain conversation history.

## Testing & CI

The Phase 4 verification baseline includes:

| Check | Result |
|---|---|
| Backend (Pytest) | 79 passed |
| Frontend (Vitest) | 103 passed |
| Playwright | 57 passed (19 scenarios across Chromium, Firefox and WebKit) |
| Deployment smoke checks | 4 passed |
| ESLint, frontend build and Docker builds | Passed |

The 239 automated test executions exclude the four endpoint smoke checks. GitHub Actions runs backend tests and coverage, frontend lint/tests/build, Docker builds and full-stack E2E tests. The E2E job uses a freshly seeded PostgreSQL database and runs smoke checks before Playwright.

The deployment changes passed CI on the feature branch, pull request #4 and `main` after merging. See [Testing Documentation](docs/testing.md) for the strategy, commands, results and CI workflow. The workflow is defined in [`.github/workflows/ci.yml`](.github/workflows/ci.yml).

### Phase 5 — Stage 2 local verification

| Check | Result |
|---|---|
| Full backend suite | 100 passed |
| AI configuration tests | 10 passed |
| LLM client tests | 11 passed |
| AI package statement coverage | 96% |
| LLM client statement coverage | 93% |
| Overall backend statement coverage | 80% |
| Real LLM connection smoke test | Passed |
| Manual prompt checks | 5/5 passed |
| Python dependency check (`python -m pip check`) | Passed |
| Docker backend image build | Passed |

The 21 AI tests are included in the 100 backend tests. Coverage percentages describe statement coverage, not branch coverage. These are local Stage 2 results; the Phase 4 frontend and browser test counts above remain historical baselines. Stage 2 was merged through PR #7. The local verification figures above are retained as a historical baseline.

### Phase 5 — Stage 3 local verification

| Check | Result |
|---|---|
| Full backend suite | 127 passed |
| AI unit tests | 48 passed |
| Document loading and validation tests | 11 passed |
| Chunking tests | 16 passed |
| AI package statement coverage | 97% |
| Document module statement coverage | 100% |
| Chunking module statement coverage | 98% |
| Knowledge preparation pipeline | 90 documents; 97 chunks |
| Chunk ID uniqueness and token-limit checks | Passed |
| Python dependency check (`python -m pip check`) | Passed |
| Docker backend image build | Passed |

The 48 AI tests are included in the 127 backend tests, including the 27 document and chunking tests. These are local results; Stage 3 remote CI and merge are not yet recorded. Coverage describes statement coverage, not branch coverage. Successful generation and automated validation do not establish that every university statement is current or factually correct.

## Project Structure

| Path | Purpose |
|---|---|
| `src/studymatch/` | Backend, database, configuration and data pipeline |
| `src/studymatch/ai/` | AI configuration, LLM client, system prompts, document loading and token-based chunking |
| `frontend/` | React frontend and Playwright tests |
| `tests/` | Backend, AI and pipeline tests |
| `tests/ai/` | AI configuration, mock-based LLM client, document validation and chunking tests |
| `data/raw/` | Raw university website data |
| `data/knowledge/` | Source knowledge documents and locally generated chunks |
| `docker/postgres/init/` | Database schema and seed dataset |
| `scripts/` | Deployment smoke checks and knowledge preparation script |
| `docker-compose.yml` | Full-stack service configuration |
| `.github/workflows/` | CI workflow |
| `docs/` | Technical documentation and screenshots |

## Related Documentation

| Document | Contents |
|---|---|
| [Architecture](docs/architecture.md) | System design, data flow and engineering decisions |
| [AI Architecture](docs/ai-architecture.md) | AI use cases, architecture and planned RAG and agent integration |
| [Testing and CI](docs/testing.md) | Testing strategy, results and commands |
| [Deployment](docs/deployment.md) | Installation, local development, configuration and operations |
| [Frontend](frontend/README.md) | Frontend development, build and testing workflows |

## Limitations & Future Work

### Limitations

StudyMatch is currently a portfolio MVP rather than a production service.

The dataset is limited to 18 Computer Science-related master's programs across nine TU9 universities. The bundled SQL seed is a snapshot rather than a live feed. The Docker configuration is intended for local development and portfolio demonstrations, not a hardened public production deployment.

University program information may change over time. Users should always consult the linked official university websites before making application decisions.

### Development Roadmap

- [x] Phase 1 — Data Pipeline
- [x] Phase 2 — Backend API
- [x] Phase 3 — Frontend
- [x] Phase 4 — Engineering
- [ ] Phase 5 — AI Agent & RAG Integration

Phase 4 deployment changes were merged into `main` (merge commit `89b7ff0`), and post-merge CI passed.

Phase 5 is in progress:

- [x] Stage 1 — AI Use Case & Architecture Design (merged in PR #6)
- [x] Stage 2 — LLM Integration (merged in PR #7)
- [ ] Stage 3 — Knowledge Base Preparation (implementation and local tests complete; final review, PR and merge pending)
- [ ] Subsequent stages — Embeddings, vector retrieval, RAG, agent tool calling, API and frontend integration, evaluation and final documentation

The initial LLM integration and local knowledge preparation pipeline are implemented and tested. Embedding generation, vector retrieval, retrieval-augmented generation, agent tool calling and the AI chat interface are not yet available.

## Author

Developed by [Meiling He](https://github.com/MeilingHe) as an independent software engineering portfolio project.
