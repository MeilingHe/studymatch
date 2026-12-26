# StudyMatch

[![CI](https://github.com/MeilingHe/studymatch/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/MeilingHe/studymatch/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.13-3776AB)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688)
![React](https://img.shields.io/badge/Frontend-React-61DAFB)
![TypeScript](https://img.shields.io/badge/Language-TypeScript-3178C6)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-336791)
![Docker Compose](https://img.shields.io/badge/Deployment-Docker_Compose-2496ED)


**AI-powered full-stack application for discovering and comparing computer science-related master's programs at Germany's TU9 universities.**

## Project Overview

StudyMatch helps prospective students find relevant master's programs, compare admission information and ask natural-language questions with references to university sources. The current portfolio MVP covers **18 programs at nine universities**, with a knowledge base of **90 documents and 97 chunks**.

The application combines structured university data, a FastAPI REST backend, a responsive React frontend, Retrieval-Augmented Generation (RAG) and a native tool-calling AI agent. Developed independently, it demonstrates data engineering, full-stack development, automated testing, containerization, CI and LLM application engineering.

**Highlights:** 227 passing backend tests; 124 passing frontend tests and 72 cross-browser test executions in the recorded frontend baseline. The retrieval benchmark achieved 100% Hit Rate@5, 98.33% Recall@5 and 0.95 MRR@5 on 15 labelled questions. See [evaluation results](#ai-evaluation) for the sample sizes, limitations and answer-quality findings.

[Features](#features) · [Screenshots](#screenshots) · [Architecture](#system-architecture) · [Quick start](#quick-start) · [API](#api-documentation) · [Testing](#testing) · [Evaluation](#ai-evaluation) · [Documentation](#documentation)

## Features

- Search, filter, sort and browse master's programs using structured university data.
- View program details, admission information, deadlines and official source links.
- Compare up to three programs side by side in the frontend.
- Ask an AI Assistant natural-language questions and receive Markdown answers, source citations and expandable tool execution information.
- Retrieve relevant document passages with semantic vector search and combine them with structured program data.
- Handle unsupported questions, validation errors, unavailable services, loading states and empty results.
- Run automated tests and reproducible local deployments with Docker Compose and GitHub Actions.

## Screenshots

### Homepage

![Homepage](docs/screenshots/home.png)

### Program Search and Filtering

![Program Search](docs/screenshots/programs.png)

### Program Detail

![Program Detail](docs/screenshots/program-detail.png)

### Program Comparison

![Program Comparison](docs/screenshots/compare.png)

### AI Assistant

Welcome screen with suggested questions:

![AI Assistant welcome screen](docs/screenshots/ai-assistant-welcome.png)

Example answer with source references and an expandable agent tool section:

![AI Assistant answer with citations](docs/screenshots/ai-assistant.png)

### Swagger UI

![Swagger UI and response schemas](docs/screenshots/swagger.png)

## Technology Stack

| Layer | Technologies |
| --- | --- |
| Data pipeline | Python 3.13, Requests, BeautifulSoup, JSON/JSONL |
| Backend | FastAPI, Uvicorn, SQLAlchemy 2, Pydantic v2, Psycopg 3 |
| Frontend | React, TypeScript, Vite, React Router, CSS, react-markdown, remark-gfm |
| Database | PostgreSQL 17, pgvector, SQL |
| AI and RAG | Native OpenAI SDK, Responses API, custom retriever, agent function calling, tiktoken |
| Configured models | `gpt-6.1-terra` (generation), `text-embedding-3-small` (embeddings) |
| Testing | pytest, HTTPX, pytest-cov, Vitest, React Testing Library, MSW, Playwright |
| Engineering | Docker, Docker Compose, Nginx, Git, GitHub Actions |
| API documentation | OpenAPI, Swagger UI |

## System Architecture

```mermaid
flowchart LR
    Browser[React frontend] --> Nginx[Nginx]
    Nginx --> API[FastAPI]
    API --> DB[(PostgreSQL 17 + pgvector)]
    API --> Agent[AI agent]
    Agent --> Tools[Read-only tools]
    Tools --> DB
    Tools --> Retriever[Semantic retriever]
    Retriever --> DB
    Retriever --> Embeddings[OpenAI Embeddings API]
    Agent --> LLM[OpenAI Responses API]
    Pipeline[University data pipeline] --> DB
    Knowledge[Knowledge documents] --> Ingest[Chunking and embedding ingestion]
    Ingest --> Embeddings
    Ingest --> DB
```

Nginx serves the compiled frontend and proxies API requests to FastAPI. Structured university records and document embeddings share PostgreSQL. The data and knowledge preparation pipelines run separately from application startup. Local Vite development connects directly to FastAPI.

See [System Architecture](docs/architecture.md) for the data model and engineering decisions.

## AI Architecture

1. The browser sends the question to `POST /api/v1/ai/chat`.
2. The agent validates the request and lets the configured LLM select registered read-only tools.
3. Tools query structured program data or retrieve similar knowledge chunks from pgvector.
4. The agent uses returned evidence to generate an answer, validates citation identifiers and returns sources and tool execution metadata.
5. The frontend renders the answer, official references and execution information.

| Agent tool | Purpose |
| --- | --- |
| `search_programs` | Find matching programs |
| `get_program_details` | Retrieve individual program information |
| `compare_programs` | Compare selected programs |
| `retrieve_knowledge` | Retrieve relevant document passages |

The retrieval benchmark uses cosine similarity and top-k = 5; the default minimum similarity is 0.30. The agent has bounded execution (up to five tool calls and six logical LLM requests; SDK retries may add actual requests). The source-backed knowledge base is prepared from official university information. The agent may abstain when evidence is insufficient, and its tools do not modify database records. Citation validation checks identifiers, not factual correctness.

This implementation uses the native SDK rather than LangChain or LangGraph. See [AI Architecture](docs/ai-architecture.md) for detailed design, [AI Deployment](docs/ai-deployment.md) for setup and [AI Evaluation](docs/ai-evaluation.md) for measured reliability.

## Quick Start

### 1. Start the application with Docker

Prerequisites: Git, Docker Desktop or Docker Engine, and Docker Compose.

```bash
git clone https://github.com/MeilingHe/studymatch.git
cd studymatch
test -f .env || cp .env.example .env
```

Configure `POSTGRES_USER`, `POSTGRES_PASSWORD` and `POSTGRES_DB` in the root `.env`. Use URL-safe local credentials. If reusing an existing volume, retain its configured credentials.

```bash
docker compose config --quiet
docker compose up -d --build --wait --wait-timeout 120
docker compose ps
```

On a fresh volume, the bundled SQL scripts create the relational schema, seed the university and program data, and initialize the pgvector schema. Startup does not generate embeddings or require a paid AI request.

| Service | Default address |
| --- | --- |
| Frontend | http://localhost:8080 |
| AI Assistant | http://localhost:8080/ai-assistant |
| Backend | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |

Ordinary program search, details and comparison work without AI credentials. To enable live AI functionality, continue with the configuration and knowledge setup below.

### 2. Configure AI and initialize the knowledge base (optional)

Follow [Configuration](#configuration) to create the backend environment file and configure a real API key. For host-side scripts, install Python 3.13 and prepare a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install -e .
```

Reuse an existing configured environment instead of recreating it.

With Docker running, the host database connection configured and the vector schema present:

```bash
python scripts/prepare_knowledge.py
python scripts/embed_knowledge.py
docker compose up -d --wait --force-recreate backend
```

Preparation validates and chunks the local knowledge documents. Embedding ingestion makes real API requests and replaces the stored knowledge snapshot. Avoid rerunning ingestion unnecessarily; existing database volumes retain embeddings. See [AI Deployment](docs/ai-deployment.md) for schema upgrades, knowledge verification and troubleshooting.

### 3. Verify and stop the application

```bash
bash scripts/smoke-test.sh
bash scripts/smoke-test-ai.sh
```

Both smoke scripts are intended to run without real AI credentials. To stop the application while preserving database data:

```bash
docker compose down
```

Do not use `docker compose down -v` unless you intend to delete the database volume.

For live reload with FastAPI and Vite, see [Deployment](docs/deployment.md) and [Frontend README](frontend/README.md).

## Configuration

| Location | Settings |
| --- | --- |
| Root `.env` | PostgreSQL credentials, Compose environment and optional port configuration |
| `src/studymatch/.env` | Host database URL and backend AI configuration |
| `frontend/.env` | Public frontend API base URL for local Vite development |

Create the backend environment file only if it does not exist:

```bash
test -f src/studymatch/.env || cp src/studymatch/.env.example src/studymatch/.env
```

Example backend configuration (replace credentials with your actual local settings):

```dotenv
DATABASE_URL=postgresql+psycopg://your_user:your_password@localhost:5432/studymatch
OPENAI_API_KEY=
OPENAI_MODEL=gpt-6.1-terra
OPENAI_TIMEOUT=30
OPENAI_MAX_RETRIES=2
OPENAI_MAX_OUTPUT_TOKENS=1024
```

For live AI, set your API key and a supported model in your own account. The model identifier shown is the configuration used for the recorded evaluation. Compose loads the backend environment file at runtime when present and overrides the database URL with its internal `db` service connection. Recreate the backend after changing environment settings.

Local frontend development uses `VITE_API_BASE_URL=http://localhost:8000/api/v1`; the Docker frontend uses `/api/v1` through Nginx.

**Keep API keys out of Git, Docker build contexts, logs and all frontend/`VITE_` variables.** Leaving the key empty permits non-AI functionality; real generation and embedding operations require credentials and may incur costs.

## API Documentation

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/` | API entry point |
| GET | `/health` | Backend liveness |
| GET | `/ready` | Database readiness |
| GET | `/api/v1/universities` | List universities |
| GET | `/api/v1/universities/{university_id}` | Retrieve university details |
| GET | `/api/v1/programs` | Search, filter, sort and paginate programs |
| GET | `/api/v1/programs/{program_id}` | Retrieve program details |
| GET | `/api/v1/programs/compare` | Compare selected programs |
| POST | `/api/v1/ai/chat` | Ask the AI Assistant |

Interactive schemas and query parameters are available in [Swagger UI](http://localhost:8000/docs) and the [OpenAPI schema](http://localhost:8000/openapi.json) when the backend is running.

```bash
curl -fsS "http://localhost:8000/api/v1/programs?search=Software"
curl -fsS "http://localhost:8000/api/v1/programs/compare?ids=8&ids=9"
```

The comparison API accepts two to five IDs; the frontend supports up to three.

### AI chat example

`POST /api/v1/ai/chat`

```json
{
  "message": "Which master's programs are taught in English?"
}
```

With live AI configured:

```bash
curl -sS --max-time 180 \
  -X POST http://localhost:8000/api/v1/ai/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Which master\u0027s programs are taught in English?"}'
```

The request contains a single `message` field (1–2,000 characters; whitespace-only and unexpected fields are rejected). A successful response contains `status`, `answer`, `sources`, `tools_used` and `tool_trace`. The status can be `answered` or `insufficient_evidence`. Invalid input returns HTTP 422; unavailable AI configuration is handled as HTTP 503. See Swagger UI for the complete schema.

The browser uses a bounded request timeout and does not automatically retry chat requests. Questions and relevant evidence are sent to the configured external provider.

## Testing

The deterministic test suite mocks live AI calls and uses test database fixtures.

```bash
# From the project root, with the Python environment activated
python -m pytest -v --cov=studymatch --cov-report=term-missing
python -m pytest tests/ai/ -v
```

Most backend tests use isolated SQLite. Vector integration tests use a separate PostgreSQL database with pgvector and synthetic embeddings; configure `TEST_VECTOR_DATABASE_URL` for the isolated test database or the vector integration test is skipped. See [Testing Guide](docs/testing.md).

```bash
# From the project root
cd frontend
npm ci
npm run lint
npm run test:run
npm run build
npx playwright install
# With the Docker application running:
PLAYWRIGHT_BASE_URL=http://localhost:8080 npx playwright test
cd ..
```

| Recorded local verification | Result |
| --- | --- |
| Backend regression, 2026-12-26 | 227 passed |
| AI tests, Stage 9 baseline | 130 passed (included in the backend total) |
| Evaluation helper tests, Stage 9 | 14 passed (included in the AI total) |
| Vitest, Stage 8 baseline | 124 passed |
| Playwright, Stage 8 baseline | 72 passed (24 scenarios × 3 browsers) |
| Frontend statement coverage, Stage 8 baseline | 94.88% |
| Docker startup and both smoke scripts, Stage 10 | Passed locally |

These are recorded local measurements from different stages, not claims about a new remote CI run. See [Testing Guide](docs/testing.md) for test setup and coverage details.

## AI Evaluation

The evaluation framework measures retrieval quality, answer quality, citations, agent tool behavior and response latency.

**Baseline:** 2026-12-25; generation model configured as `gpt-6.1-terra`, embeddings `text-embedding-3-small`, 15 labelled retrieval questions (10 English and 5 German), five live agent cases and 97 knowledge chunks. The evaluation ran locally against the Stage 8 base revision `8a23429` with Stage 9 working-tree changes; the evaluation implementation was subsequently merged via PR #14.

| Metric | Measured baseline |
| --- | ---: |
| Retrieval Hit Rate@5 | 100% |
| Retrieval Recall@5 (macro average) | 98.33% |
| Retrieval MRR@5 | 0.95 |
| Automatic agent case checks | 5/5 passed |
| Answer correctness | 90% |
| Answer relevance | 90% |
| Answer faithfulness | 90% |
| Citation identifier validity | 3/3 applicable answers |
| Citation accuracy | 83.33% |
| Expected response behavior | 5/5 |
| Live database-modification refusal | 1/1 |
| Average response latency | 5.632 s |
| Median (P50) latency | 3.036 s |
| P95 / maximum latency | 11.177 s |
| AI endpoint failure rate | 0/5 |
| Token consumption and API cost | Not measured |

The correctness, relevance, faithfulness and citation accuracy percentages are normalized 0–2 rubric scores from an AI-assisted review, not independent accuracy estimates. Citation accuracy covers three applicable answers; the single live refusal case is not a comprehensive safety benchmark.

**Key finding:** the baseline admission answer (E014) contained an incorrect assessment-stage threshold. A repeated run did not reproduce that particular error, but no controlled implementation improvement or second scored manual review has established a fix. Citation accuracy remains an improvement area.

With the configured Python environment and live AI services available:

```bash
python scripts/evaluate_retrieval.py
python scripts/evaluate_ai.py --output reports/ai/agent-new-run.json
```

Live evaluation incurs API requests; preserve baseline reports before rerunning scripts that overwrite default outputs.

[Detailed methodology and limitations](docs/ai-evaluation.md) · [Retrieval results](reports/ai/retrieval-results.json) · [Agent baseline](reports/ai/agent-results.json) · [Repeat run](reports/ai/agent-repeat-results.json) · [Review scores](reports/ai/human-review.csv)

## CI Pipeline

GitHub Actions uses [one CI workflow](.github/workflows/ci.yml) with four jobs: backend tests, frontend tests/lint/build, Docker configuration and image builds, and cross-browser E2E tests against the Docker application.

The Stage 10 workflow update adds isolated pgvector testing, application and AI smoke scripts, and explicit verification of the no-credentials behavior (HTTP 503 for a valid AI request). Browser AI tests intercept requests with deterministic fixtures. Ordinary CI does not need a real OpenAI key or live AI evaluation; live benchmarks are separate manual operations.


## Project Structure

```text
studymatch/
├── src/studymatch/          # Python application
│   ├── ai/                  # LLM, embeddings, RAG, tools, agent, evaluation
│   ├── api/                 # FastAPI routers and request schemas
│   └── db/                  # Database configuration
├── frontend/                # React application and Playwright tests
│   ├── src/api/             # Typed API clients
│   ├── src/components/ai/   # Chat input, messages, citations, tool trace
│   ├── src/pages/           # Program pages and AI Assistant
│   └── e2e/                 # Browser scenarios
├── data/                    # Raw data, knowledge documents, evaluation cases
├── scripts/                 # Preparation, ingestion, evaluation and smoke checks
├── tests/                   # Backend and AI tests
├── reports/ai/              # Selected evaluation baseline artifacts
├── docker/postgres/init/    # SQL seed and vector schema
├── docs/                    # Detailed guides and screenshots
├── .github/workflows/       # CI
└── docker-compose.yml
```

## Documentation

| Guide | Contents |
| --- | --- |
| [Architecture](docs/architecture.md) | System design and data flow |
| [AI Architecture](docs/ai-architecture.md) | RAG, tools, agent and citations |
| [Deployment](docs/deployment.md) | Docker, local setup, persistence and troubleshooting |
| [AI Deployment](docs/ai-deployment.md) | Credentials, knowledge ingestion and AI operations |
| [Testing and CI](docs/testing.md) | Automated tests, isolated databases, CI and smoke checks |
| [AI Evaluation](docs/ai-evaluation.md) | Evaluation methodology, results and improvement analysis |
| [Frontend](frontend/README.md) | Frontend development and testing |

## Known Limitations

- The dataset is a snapshot of 18 programs, not a complete or continuously updated university catalogue.
- Generated answers can contain errors or incomplete evidence. Always verify admission details with official university sources.
- Chat history is local to the mounted page; questions are processed independently.
- Evaluation datasets are small; no independent holdout benchmark or comprehensive adversarial evaluation has been completed.
- The application is a local portfolio MVP, not a hardened public service. Production authentication, distributed rate limiting, load testing and token/cost monitoring remain future work.

## Future Improvements

- Improve document coverage, retrieval relevance and grounding of numerical admission criteria.
- Expand evaluation datasets, add independent review and holdout checks, and compare controlled improvements against the baseline.
- Instrument request-scoped token usage, cost and operational metrics.
- Add production security, usage controls and persistent multi-turn conversations if needed.

### Development Roadmap

- [x] Phase 1 — Data Pipeline
- [x] Phase 2 — Backend API
- [x] Phase 3 — Frontend
- [x] Phase 4 — Engineering
- [x] Phase 5 — AI Agent & RAG Integration

The StudyMatch portfolio MVP is feature-complete,
including structured program discovery, AI-assisted
question answering, RAG, agent tool calling,
automated testing and Docker-based deployment.

## Author

Developed by [Meiling He](https://github.com/MeilingHe) as an independent software engineering portfolio project.
