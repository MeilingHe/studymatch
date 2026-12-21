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

Developed independently as a portfolio project, StudyMatch demonstrates the software development lifecycle: data acquisition, database design, API development, frontend implementation, automated testing, continuous integration, reproducible containerized deployment, LLM integration, a source-backed knowledge base, embedding generation and semantic vector search.

**Engineering verification:** Phase 5, Stage 4 local validation passed all 143 backend tests (including 64 AI tests), with 96% AI package statement coverage. The knowledge pipeline generated and stored 97 chunks from 90 source documents covering 18 programs at nine universities. The Phase 4 baseline includes 103 frontend tests, 57 browser test executions and four deployment smoke checks.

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
- Command-line semantic search of university knowledge documents, with source metadata, Top-K selection and optional program filtering.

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
| Database | PostgreSQL 17, pgvector |
| Embeddings and vector search | OpenAI Embeddings API, pgvector, cosine similarity |
| Frontend | React, TypeScript, Vite, CSS |
| Client-side routing | React Router |
| Backend testing | Pytest, HTTPX, pytest-cov |
| Backend test database | SQLite (in-memory); isolated PostgreSQL with pgvector for vector integration tests |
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
    API --> DB[(PostgreSQL 17 + pgvector)]
    Pipeline[Python data pipeline] --> DB
    Seed[01-init.sql + 02-knowledge.sql] -. first initialization .-> DB
    Docs[Knowledge documents] --> Prepare[Local preparation script]
    Prepare --> Ingest[Embedding ingestion script]
    Ingest -->|Text embeddings| OpenAI[OpenAI Embeddings API]
    Ingest -->|Chunks + vectors| DB
    Search[Semantic search CLI] -->|Query embedding| OpenAI
    Search -->|Cosine similarity| DB
```

The Python pipeline collects and imports university data into PostgreSQL. FastAPI exposes the structured data through a REST API. Nginx serves the compiled React application and proxies API requests to FastAPI; React executes in the browser. The AI knowledge pipeline is currently available through local Python scripts: it prepares documents, generates embeddings and retrieves relevant chunks from pgvector. The existing LLM client is not yet connected to this retrieval pipeline.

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

A new PostgreSQL volume runs the bundled initialization scripts to create the schema, load 18 programs and nine universities, and create the vector storage table. No scraping or embedding API requests are required at startup. Embedding ingestion is a separate, explicit operation. Existing database volumes require the schema update described under [Embeddings and Vector Storage](#embeddings-and-vector-storage).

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

The API key is optional for existing non-AI functionality but required for real LLM requests and embedding generation or semantic search. Keep the actual key out of Git, Docker build contexts, frontend code and logs. These are example settings; model availability may change, and the model can be replaced through configuration without changing the LLM client.

### Implemented Features

- Configurable LLM integration using the native SDK, without LangChain or LangGraph.
- Reusable OpenAI Responses API client with dependency injection.
- Centralized system prompt management.
- Input validation and output token limits.
- API error handling, logging, timeouts and bounded retries.
- Mock-based automated testing.
- Source-backed knowledge documents with schema validation and token-based chunking.
- Reproducible local preparation pipeline preserving document and source metadata.
- Batched OpenAI embedding generation with vector validation.
- PostgreSQL vector storage with pgvector and transactional knowledge replacement.
- Semantic similarity search with a configurable Top-K and optional program ID filter.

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

The generated chunks are the input to the embedding ingestion pipeline. Document preparation runs locally without OpenAI API credentials or paid API calls. The tokenizer may need to download its vocabulary on first use in a fresh environment.

### Embeddings and Vector Storage

StudyMatch uses OpenAI text embeddings and pgvector to enable semantic search over its university knowledge base. The existing relational database remains the source of structured program information.

#### Configuration

| Setting | Value |
|---|---|
| Generation model (local configuration) | `gpt-6.1-terra` |
| Embedding model | `text-embedding-3-small` |
| Embedding dimensions | 1536 |
| Vector database | PostgreSQL 17 with pgvector |
| Similarity metric | Cosine similarity |
| Default Top-K | 5 |
| Default embedding batch size | 32 |

The generation and embedding models serve different purposes. The generation model remains configurable through `OPENAI_MODEL`. If the embedding model or dimensions change, regenerate the stored vectors and update the database schema as necessary; do not mix incompatible embedding spaces.

#### Database Setup

The database service uses the `pgvector/pgvector:pg17` Docker image. Embeddings and chunk metadata are stored in `knowledge_chunks`, with a foreign key to `programs(id)`. The initialization scripts are `docker/postgres/init/01-init.sql` and `docker/postgres/init/02-knowledge.sql`.

For an existing database volume, back up the database before changing the PostgreSQL image or schema. After starting the pgvector-compatible database service, apply the new schema manually from the project root:

```bash
docker compose exec -T db sh -c \
  'psql -v ON_ERROR_STOP=1 --single-transaction -U "$POSTGRES_USER" -d "${POSTGRES_DB:-$POSTGRES_USER}" -f -' \
  < docker/postgres/init/02-knowledge.sql
```

The SQL file enables the vector extension and creates the knowledge table and indexes if they do not already exist. Fresh database initialization runs both scripts in order. Retain the existing volume; do not delete it to apply the new schema.

#### Knowledge Ingestion

From the project root, activate the configured Python virtual environment, install the project dependencies, start the database, and configure a valid OpenAI API key in the backend environment file.

Prepare the source documents:

```bash
python scripts/prepare_knowledge.py
```

Generate and store embeddings:

```bash
python scripts/embed_knowledge.py
```

The ingestion pipeline validates program relationships, generates embeddings in batches and atomically replaces the stored knowledge snapshot. The development run stored 97 chunks using 1536-dimensional embeddings. Source URLs and document metadata are preserved for subsequent RAG-based answer generation.

Embedding ingestion makes real API requests and may incur charges. It is not automatically executed during Docker startup or automated tests. Run ingestion again only when a refresh is needed. The generated chunk file and database vectors are reproducible from the version-controlled source documents and are not committed as generated artifacts.

#### Semantic Search

Search the knowledge base using a natural-language query:

```bash
python scripts/search_knowledge.py \
  "What are the admission requirements?"
```

Retrieve three results for a particular program:

```bash
python scripts/search_knowledge.py \
  "Academic prerequisites" \
  --program-id 1 \
  --top-k 3
```

Replace the example program ID with a valid ID from the database. The CLI returns ranked chunks with similarity scores, program information, source URLs and text. Query embedding generation makes a real API request.

Manual smoke tests verified English and German queries, cross-language retrieval, Top-K selection and program-specific filtering. Ranking quality is not yet fully evaluated; semantic search may retrieve overlapping chunks or related programs. This CLI retrieves evidence rather than generating a final answer.

### Testing

Embedding unit tests use mocked API responses. Vector storage integration tests use synthetic vectors and a dedicated PostgreSQL database with pgvector enabled.

For local integration testing, create a separate database named `studymatch_vector_test` in the PostgreSQL container, initialize it with the existing program dataset and knowledge schema, and configure `TEST_VECTOR_DATABASE_URL` using the same driver, host, port and appropriate credentials as the local development connection, but with the test database name. For example, use the following template in `src/studymatch/.env` and replace the placeholders:

```dotenv
TEST_VECTOR_DATABASE_URL=postgresql+psycopg://username:password@localhost:5432/studymatch_vector_test
```

Do not commit actual database credentials. The vector test fixture reads this setting from the environment or the backend environment file without replacing the existing SQLite configuration used by other backend tests. It checks the test database name before writes and rolls back test transactions. If the vector test database is not configured, its integration test is skipped; a skip is not a successful integration test.

Run the embedding and vector tests:

```bash
python -m pytest tests/ai/test_embeddings.py tests/ai/test_vector_store.py -v
```

Run all AI tests:

```bash
python -m pytest tests/ai/ -v
```

Measure AI package statement coverage:

```bash
python -m pytest tests/ai/ --cov=studymatch.ai --cov-report=term-missing
```

Automated AI tests do not require real OpenAI API credentials or consume OpenAI API credits.

For an optional manual connection smoke test with real API credentials:

```bash
python - <<'PY'
from studymatch.ai.llm_client import LLMClient

client = LLMClient()
print(client.generate("Introduce yourself in two sentences."))
PY
```

This makes a real API request and may incur charges. Manual testing has also verified basic generation, general knowledge, German-language responses, acknowledgement of missing verified information, and refusal to guarantee admission.

See [AI Architecture](docs/ai-architecture.md) for the design and planned implementation. Knowledge base preparation, embedding generation, vector storage and standalone semantic retrieval are implemented. The retrieval-augmented answer-generation pipeline, agent tool calling, AI REST endpoint and chat interface remain future work. The current LLM client does not retrieve documents or maintain conversation history.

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

The 48 AI tests are included in the 127 backend tests, including the 27 document and chunking tests. These local results are retained as a historical baseline. Stage 3 was merged through PR #8. Coverage describes statement coverage, not branch coverage. Successful generation and automated validation do not establish that every university statement is current or factually correct.

### Phase 5 — Stage 4 local verification

| Check | Result |
|---|---|
| Full backend suite | 143 passed |
| AI tests | 64 passed (including vector integration) |
| Embedding unit tests | 13 passed |
| Vector storage tests | 3 passed |
| Failed or skipped tests in configured local run | 0 |
| AI package statement coverage | 96% |
| Embeddings module statement coverage | 94% |
| Vector store module statement coverage | 95% |
| Knowledge ingestion | 97 chunks stored |
| Embedding dimensions | 1536 |
| Universities and programs preserved | 9 universities; 18 programs |
| Manual semantic search checks | 7 queries completed |
| Python dependency check (`python -m pip check`) | Passed |
| Docker Compose configuration validation | Passed |
| Docker backend image build | Passed |
| Docker Compose startup | Database, backend and frontend started successfully |

The 64 AI tests are included in the 143 backend tests. Coverage describes statement coverage, not branch coverage. These are local results from 2026-12-21 using an isolated vector test database. Fresh-volume initialization and remote CI for Stage 4 are not yet verified by these results.

## Project Structure

| Path | Purpose |
|---|---|
| `src/studymatch/` | Backend, database, configuration and data pipeline |
| `src/studymatch/ai/` | AI configuration, LLM client, prompts, document loading, chunking, embeddings and vector storage |
| `frontend/` | React frontend and Playwright tests |
| `tests/` | Backend, AI and pipeline tests |
| `tests/ai/` | AI configuration, mock-based LLM and embedding clients, document validation, chunking and vector integration tests |
| `data/raw/` | Raw university website data |
| `data/knowledge/` | Source knowledge documents and locally generated chunks |
| `docker/postgres/init/` | Relational schema, seed dataset and pgvector knowledge schema |
| `scripts/` | Deployment smoke checks, knowledge preparation, embedding ingestion and semantic search |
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

University program information may change over time. Users should always consult the linked official university websites before making application decisions. The vector knowledge base is a prepared snapshot, and semantic retrieval does not guarantee factual accuracy, exhaustive coverage or correct admission decisions.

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
- [x] Stage 3 — Knowledge Base Preparation (merged in PR #8)
- [ ] Stage 4 — Embeddings & Vector Storage (implementation and local validation complete; PR and merge pending)
- [ ] Subsequent stages — RAG answer generation, agent tool calling, API and frontend integration, evaluation and final documentation

The initial LLM integration, local knowledge preparation, embedding ingestion, vector storage and semantic search are implemented and tested. Retrieval-augmented answer generation, agent tool calling and the AI chat interface are not yet available.

## Author

Developed by [Meiling He](https://github.com/MeilingHe) as an independent software engineering portfolio project.
