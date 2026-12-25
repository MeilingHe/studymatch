# StudyMatch

[![CI](https://github.com/MeilingHe/studymatch/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/MeilingHe/studymatch/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.13-3776AB)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688)
![React](https://img.shields.io/badge/Frontend-React-61DAFB)
![TypeScript](https://img.shields.io/badge/Language-TypeScript-3178C6)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-336791)
![Docker Compose](https://img.shields.io/badge/Deployment-Docker_Compose-2496ED)

A full-stack web application for discovering, filtering and comparing computer science-related master's programs at Germany's TU9 universities, with a source-backed AI Assistant.

## Project Overview

StudyMatch helps prospective students explore master's programs through structured, comparable information collected from official university websites. The current MVP covers **18 master's programs across all nine TU9 universities**.

The application combines a Python data collection and processing pipeline, PostgreSQL, a REST API built with FastAPI, and a responsive React frontend.

Developed independently as a portfolio project, StudyMatch demonstrates the software development lifecycle: data acquisition, database design, API development, frontend implementation, automated testing, continuous integration, reproducible containerized deployment, LLM integration, a source-backed knowledge base, embedding generation, semantic vector search, retrieval-augmented answer generation, native AI agent tool calling, an AI REST endpoint, an interactive React chat interface and a dedicated AI evaluation framework.

**Engineering verification:** Phase 5, Stage 9 local backend regression testing passed **227 pytest tests**, including 130 AI tests. The Stage 8 frontend baseline is **124 Vitest tests** and **72 Playwright executions** (24 scenarios across Chromium, Firefox and WebKit), with 94.88% frontend statement coverage. A real browser-to-FastAPI chat request returned a structured answer, source references and successful tool execution metadata. The knowledge pipeline generated and stored 97 chunks from 90 source documents covering 18 programs at nine universities. These are local results; CI status is tracked separately.

**AI evaluation baseline:** On 15 labelled retrieval questions, StudyMatch achieved **100% Hit Rate@5, 98.33% Recall@5 and 0.95 MRR@5**. All five live agent cases passed the automatic checks; AI-assisted review identified a factual grounding error and imperfect citation accuracy. Baseline P95 latency was 11.177 seconds. See [AI Evaluation](docs/ai-evaluation.md) for the methodology, measured results and limitations.

**Explore:** [Application preview](#application-preview) · [Technology stack](#technology-stack) · [Quick start](#quick-start) · [AI Integration](#ai-integration) · [AI Evaluation](#ai-testing-and-evaluation) · [Testing & CI](#testing--ci) · [Documentation](#related-documentation) · [Roadmap](#development-roadmap)


## Application Preview

### Homepage

Explore Computer Science-related master's programs across all nine TU9 universities. The homepage provides direct access to program browsing and the AI Assistant.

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

### AI Assistant

The welcome interface presents example questions about TU9 master's programs, language of instruction, admissions and comparisons.

![AI Assistant welcome screen with example questions](docs/screenshots/ai-assistant-welcome.png)

The following screenshot shows a real question about TUM programs, a structured AI answer with source identifiers, official program links and an expandable tool execution section.

![AI Assistant answer with source references and tool section](docs/screenshots/ai-assistant.png)

### API Documentation — Swagger UI

Explore the FastAPI REST endpoints, including `POST /api/v1/ai/chat`, application health and database readiness checks, and response schemas. The updated screenshot combines the endpoint list and schema overview.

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
- Command-line RAG question answering and cross-program comparison with source citations, structured JSON output and explicit insufficient-evidence responses.
- AI agent with native tool calling for structured program search, details, comparison and knowledge retrieval; validated source references and execution traces, accessible through the CLI and a local FastAPI REST endpoint.
- Interactive AI Assistant at `/ai-assistant` with example questions, Markdown answers and comparison tables, official source links, expandable tool execution metadata, loading and error states, and a local conversation display.

### Software engineering

- Automated backend, frontend and cross-browser end-to-end testing.
- REST API documentation with OpenAPI and Swagger UI.
- Reproducible Docker Compose deployment with automatic database initialization.
- Centralized environment configuration, logging and API error handling.
- Dedicated application health and database readiness endpoints.
- Persistent PostgreSQL storage with verified backup and restoration.
- Deployment smoke tests and GitHub Actions continuous integration.
- Labelled RAG retrieval evaluation, live agent checks, AI-assisted answer and citation review, latency measurements and reproducible evaluation reports.

## Technology Stack

| Layer | Technologies |
|---|---|
| Data collection and processing | Python 3.13, Requests, BeautifulSoup |
| Backend API | FastAPI, Uvicorn |
| AI integration | OpenAI Python SDK (native), Responses API, configurable LLM |
| AI knowledge preparation | JSON, JSONL, Pydantic, tiktoken |
| Retrieval-Augmented Generation | Custom retriever and RAG service, bounded context, citation validation |
| AI agent and tool calling | Native OpenAI Responses API function calling, Pydantic tool arguments, bounded execution loop |
| ORM and database driver | SQLAlchemy, Psycopg 3 |
| Data validation and configuration | Pydantic, Pydantic Settings |
| Database | PostgreSQL 17, pgvector |
| Embeddings and vector search | OpenAI Embeddings API, pgvector, cosine similarity |
| Frontend | React, TypeScript, Vite, CSS |
| AI chat interface | React state, Fetch API, AbortController, react-markdown, remark-gfm |
| Client-side routing | React Router |
| Backend testing | Pytest, HTTPX, pytest-cov |
| AI evaluation | Python, pytest, labelled retrieval and agent datasets, JSON reports and CSV review rubric |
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
    Browser[React frontend / browser] -->|localhost:8080| Nginx[Nginx frontend and reverse proxy]
    Nginx -->|/api/v1| API[FastAPI / Uvicorn]
    Browser -. local Vite development .-> API
    API --> DB[(PostgreSQL 17 + pgvector)]
    Pipeline[Python data pipeline] --> DB
    Seed[01-init.sql + 02-knowledge.sql] -. first initialization .-> DB
    Docs[Knowledge documents] --> Prepare[Local preparation script]
    Prepare --> Ingest[Embedding ingestion script]
    Ingest -->|Text embeddings| OpenAI[OpenAI Embeddings API]
    Ingest -->|Chunks + vectors| DB
    Search[Semantic search CLI] -->|Query embedding| OpenAI
    Search -->|Cosine similarity| DB
    Ask[RAG question-answering CLI] --> Retriever[RAG retriever]
    Retriever -->|Query embedding| OpenAI
    Retriever -->|Cosine similarity| DB
    Retriever --> Context[Filtered, bounded source context]
    Context --> RAG[RAG service]
    RAG -->|Question + sources| LLM[OpenAI Responses API]
    LLM --> Citations[Citation validation and answer]
    AgentCLI[AI agent CLI] --> Agent[Agent service]
    API -->|POST /api/v1/ai/chat| Agent
    Agent -->|Question and tool schemas| LLM
    LLM -->|Function call or final answer| Agent
    Agent -->|Validated arguments| Tools[Read-only tool executor]
    Tools -->|Structured queries| DB
    Tools -->|Knowledge retrieval| Retriever
    Tools -->|Results and source IDs| Agent
    Agent --> Citations
```

The Python pipeline collects and imports university data into PostgreSQL. FastAPI exposes the structured data through a REST API. Nginx serves the compiled React application and proxies API requests to FastAPI; React executes in the browser. The AI knowledge pipeline is currently available through local Python scripts: it prepares documents, generates embeddings and retrieves relevant chunks from pgvector. The RAG service connects this retrieval pipeline to the existing LLM client and returns answers with source references. The agent dynamically selects read-only tools, combines structured database results with semantic retrieval and validates the final citations. FastAPI exposes the same agent through a dedicated local REST endpoint with request validation, structured responses and concurrency protection. The React AI Assistant calls the same REST endpoint and displays the structured answer, source references and tool execution metadata. Local Vite development uses the shared API base URL; the Docker frontend uses the existing Nginx reverse proxy. AI credentials remain on the backend.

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
| AI Assistant | http://localhost:8080/ai-assistant |
| Backend | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |

To use the AI Assistant, configure the backend AI settings and ingest the knowledge embeddings as described in [AI Integration](#ai-integration). Traditional program browsing remains available without AI credentials.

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
| POST | `/api/v1/ai/chat` | Ask the AI agent a question and receive a structured, source-referenced response |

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

StudyMatch integrates the OpenAI Responses API through the native OpenAI Python SDK as the foundation for its AI Assistant. The LLM client, custom RAG pipeline and native tool-calling agent are available through local Python scripts. The agent is also exposed through a FastAPI REST endpoint and an interactive React AI Assistant.

### Configuration

For local Python development and the Docker backend, configure the following environment variables in the backend `src/studymatch/.env` file. Keep existing database settings unchanged.

```dotenv
OPENAI_API_KEY=your_api_key
OPENAI_MODEL=gpt-6.1-terra
OPENAI_TIMEOUT=30
OPENAI_MAX_RETRIES=2
OPENAI_MAX_OUTPUT_TOKENS=1024
```

Docker Compose loads the backend environment file at container runtime when present. Its explicit service-level database configuration takes precedence over the local file so the container connects to the database service. The real environment file is excluded from Git and the Docker build context. Recreate the backend after changing its environment.

The API key is optional for existing non-AI functionality but required for real LLM requests, embedding generation, semantic search, RAG question answering and real agent requests. Keep the actual key out of Git, Docker build contexts, frontend code and logs. These are example settings; model availability may change, and the model can be replaced through configuration without changing the LLM client.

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
- Custom retriever with a similarity threshold and optional program-specific retrieval.
- Bounded RAG context with source identifiers, validated citations and insufficient-evidence handling.
- Backward-compatible LLM client that accepts retrieved context separately from developer-controlled instructions.
- Human-readable and JSON command-line answers.
- Native function calling with a predefined read-only tool registry, validated arguments, bounded execution and request-scoped source IDs.
- Explicit refusal protocol for unauthorized database modifications without requiring citations for the predefined refusal.
- FastAPI AI chat endpoint with strict request validation, dependency injection, structured responses, safe HTTP error handling and a per-process concurrency limit.
- React AI chat interface with source links, Markdown formatting, expandable tool execution metadata, example questions, input validation, request timeout handling and responsive layout.
- Dedicated AI evaluation metrics, labelled multilingual retrieval benchmark, live HTTP agent evaluation, AI-assisted answer review and latency reporting.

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

The ingestion pipeline validates program relationships, generates embeddings in batches and atomically replaces the stored knowledge snapshot. The development run stored 97 chunks using 1536-dimensional embeddings. Source URLs and document metadata are preserved for RAG-based answer generation.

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

Manual smoke tests verified English and German queries, cross-language retrieval, Top-K selection and program-specific filtering. Ranking quality is measured on a small labelled development dataset (see [AI Testing and Evaluation](#ai-testing-and-evaluation)); semantic search may still retrieve overlapping chunks or related programs. This CLI retrieves evidence rather than generating a final answer.

### Retrieval-Augmented Generation (RAG)

StudyMatch implements a custom Retrieval-Augmented Generation pipeline using OpenAI text embeddings, PostgreSQL with pgvector, and the OpenAI Responses API. The pipeline retrieves relevant knowledge chunks from the university knowledge base and supplies them to the language model as context.

#### RAG Workflow

1. Validate the user's question.
2. Generate a query embedding.
3. Retrieve relevant chunks using cosine similarity search, optionally restricted to a program.
4. Filter chunks using a configurable similarity threshold.
5. Construct bounded context with source identifiers.
6. Generate an evidence-grounded answer using the LLM.
7. Validate citations and attach original source references.

#### RAG Configuration

| Setting | Value |
|---|---|
| Generation model (local configuration) | `gpt-6.1-terra` |
| Embedding model | `text-embedding-3-small` |
| Default Top-K | 5 |
| Initial minimum similarity | 0.30 |
| Citation format | Source identifiers, e.g. `[S1]` and `[S2]` |
| Maximum question length | 2,000 characters |
| Maximum serialized RAG input | 32,000 characters |

The similarity threshold is an initial retrieval setting, not a calibrated measure of factual accuracy. The LLM client keeps the question length limit separate from its combined input limit and passes retrieved source text as input rather than developer instructions.

#### Usage

From the project root, use the configured Python virtual environment, a running database with the vector schema and ingested knowledge, and a valid OpenAI API key.

Ask a question:

```bash
python scripts/ask_knowledge.py \
  "What are the admission requirements for TUM Informatics?"
```

Restrict retrieval to a particular program:

```bash
python scripts/ask_knowledge.py \
  "What are the academic requirements?" \
  --program-id 1
```

Return structured JSON:

```bash
python scripts/ask_knowledge.py \
  "What are the admission requirements?" \
  --json
```

Use a valid program ID from the database. The RAG service returns a structured answer containing a status (`answered` or `insufficient_evidence`), answer text, validated source references and retrieval statistics. Citations link to source metadata including the original URL, program ID, verification date and similarity score. Not every retrieved chunk needs to be cited, and multiple chunks may share the same source URL.

When there is insufficient evidence, the system returns an explicit insufficient-evidence response. Real CLI requests may incur embedding and generation API charges.

#### Reliability and Privacy

- Source URLs are obtained from stored database metadata rather than invented by the LLM.
- Generated source identifiers are checked against the supplied evidence; invalid citations are rejected.
- Retrieved content is treated as untrusted data and kept separate from developer-controlled instructions.
- Context size is bounded.
- Retrieved evidence and user questions are sent to the configured external AI provider. Do not submit sensitive personal application documents or credentials.

Citation validation confirms that references correspond to available evidence; it does not guarantee that each claim is supported, complete or current. The system also does not guarantee resistance to every prompt-injection attempt. Consult original university sources before making application decisions.

#### RAG Testing

Retriever and RAG service tests use mocked embedding clients, vector search results and LLM responses. The extended LLM client test also checks that retrieved context longer than the question limit is serialized separately without breaking the existing request format. Automated tests do not require paid API calls.

```bash
python -m pytest tests/ai/test_retriever.py tests/ai/test_rag.py tests/ai/test_llm_client.py -v
```

Seven real end-to-end smoke tests exercised English and German questions, program-specific retrieval, cross-university comparison, a future-year question, an unrelated question and a request to fabricate evidence. These checks demonstrated the expected behaviour in the tested scenarios; they are not a comprehensive accuracy or security evaluation.

### AI Agent and Tool Calling

StudyMatch implements a native tool-calling AI agent using the OpenAI Responses API. The agent dynamically selects and executes predefined read-only tools to answer questions about Computer Science-related master's programs at TU9 universities. It combines structured PostgreSQL queries with semantic knowledge retrieval using pgvector.

#### Available Tools

| Tool | Responsibility |
|---|---|
| `search_programs` | Search and filter master's programs |
| `get_program_details` | Retrieve structured program information |
| `compare_programs` | Compare two or three programs |
| `retrieve_knowledge` | Retrieve relevant knowledge chunks |

#### Agent Workflow

1. Receive and validate the user's question.
2. Send the question and tool definitions to the LLM.
3. Receive and validate requested function arguments.
4. Execute the corresponding Python tool.
5. Return the tool result to the LLM, retaining source metadata separately.
6. Repeat within the configured execution limit.
7. Generate a final answer with validated source references, or return an explicit fallback/refusal when appropriate.

#### Agent Configuration

| Setting | Value |
|---|---|
| Generation model (local configuration) | `gpt-6.1-terra` |
| Agent implementation | Native OpenAI Python SDK |
| Default maximum tool calls | 5 |
| Default maximum LLM steps | 6 (including the final answer step; transport retries may add API requests) |
| Parallel tool calls | Rejected by the agent; one tool call per step |
| Tool argument validation | Pydantic |

The generation model remains configurable through `OPENAI_MODEL`. The execution limits above apply to one agent interaction, not to the total HTTP attempts made by the underlying client.

#### Agent Usage

From the project root, activate the configured Python virtual environment, start PostgreSQL, ensure the vector schema and knowledge embeddings are available, and configure a valid OpenAI API key.

Run the AI agent:

```bash
python scripts/run_agent.py \
  "Find English-taught master's programs and explain their admission requirements."
```

Return the complete structured response:

```bash
python scripts/run_agent.py \
  "Compare TUM and RWTH Informatics." \
  --json
```

The response contains the generated answer, validated source references, execution status, successful tool names and a trace of tool execution attempts. Factual answers require valid source identifiers. Original URLs are resolved from stored source metadata rather than generated by the model.

For unauthorized database write requests, the agent's prompt instructs the model to return a dedicated refusal token. The application maps the token to a fixed refusal message with no citations, retaining the existing `insufficient_evidence` status for compatibility. The read-only tool registry is the application-level restriction on database operations; the refusal prompt is not a security boundary.

Real agent requests may incur generation and, when knowledge retrieval is used, embedding API charges. User questions and relevant retrieved information are sent to the configured external AI provider.

#### Agent Reliability

- Explicit read-only tool registry and strict function schemas.
- Application-side argument validation and parameterized database queries.
- Bounded tool execution loop; unexpected parallel tool calls are rejected.
- Application-controlled source references; missing or invalid citations and unexpected URLs are rejected for factual answers.
- Explicit insufficient-evidence and unauthorized-operation refusal handling.
- Independent request-scoped agent state and source IDs; no persistent conversational memory yet.

Citation checks validate reference identifiers, not the correctness of every claim. These safeguards are not a comprehensive security or prompt-injection guarantee.

#### Agent Testing

Tool execution and agent orchestration are tested with mocked language model responses, database fixtures and knowledge retrieval. Automated tests do not require paid API calls.

```bash
python -m pytest tests/ai/test_tools.py tests/ai/test_agent.py tests/ai/test_llm_client.py -v
python -m pytest tests/ai/ -v
```

The Stage 6 local run passed 16 tool tests, 10 agent tests and 13 LLM client tests. A dedicated automated regression test for the new database-write refusal branch is recommended; it is not included in the recorded test counts.

### AI Backend API

StudyMatch exposes its native tool-calling AI agent through a FastAPI REST endpoint. The endpoint reuses the existing agent service and response model rather than duplicating agent logic.

#### Endpoint

`POST /api/v1/ai/chat`

#### Request

```json
{
  "message": "Find English-taught master's programs."
}
```

The request accepts only a string field named `message`. Leading and trailing whitespace is removed, and the resulting message must contain 1–2,000 characters. Empty messages, incompatible input types and additional fields are rejected.

#### Response

| Field | Description |
|---|---|
| `status` | Execution status, such as `answered` or `insufficient_evidence` |
| `answer` | Generated answer or an explicit fallback/refusal |
| `sources` | Validated source references with original URLs and metadata |
| `tools_used` | Names of successfully used tools |
| `tool_trace` | Tool execution attempts and their success indicators |

An insufficient-evidence response or a supported refusal is a valid response, not necessarily an HTTP error. The answer can contain Markdown and source identifiers such as `[S1]`.

#### API Features

- Pydantic request validation and reuse of the existing structured agent response model.
- FastAPI dependency injection with independent request-scoped agent services.
- Synchronous route execution for the existing synchronous LLM and database clients.
- Bounded concurrent AI execution: at most two active agent executions per backend process; additional requests are rejected as busy.
- Safe HTTP error messages and request duration logging.
- OpenAPI and Swagger documentation.

| HTTP status | Meaning |
|---|---|
| 200 | Agent response, including supported fallbacks or refusals |
| 422 | Invalid request body |
| 429 | AI execution capacity reached |
| 502 | AI provider or agent execution failure |
| 503 | AI configuration error or database temporarily unavailable |
| 500 | Unexpected internal error |

The execution limit is process-local, not a distributed rate limiter or a per-user quota.

#### Usage

Start the Docker stack with an AI-configured backend and the existing program and knowledge data:

```bash
docker compose up -d --build --wait
```

Send a question:

```bash
curl -sS --max-time 180 -X POST http://localhost:8000/api/v1/ai/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Compare TUM and RWTH Informatics."}' | python -m json.tool
```

Interactive API documentation: [Swagger UI](http://localhost:8000/docs).

Real requests require valid AI credentials and may incur generation and embedding charges. The question and relevant retrieved context are sent to the configured external AI provider.

#### Testing

```bash
python -m pytest tests/api/test_ai.py -v
```

The 18 dedicated API tests use mocked agent responses and cover successful serialization, whitespace normalization, invalid requests, safe exception mapping, simulated busy-state rejection and router registration in the main application. These tests do not require real OpenAI credentials, paid API requests or a running pgvector database.

The AI endpoint is intended for local MVP development. Public deployment requires additional authentication, rate limiting, spending and usage controls, and request timeouts. CORS and the per-process concurrency limit are not authentication or comprehensive security controls. The frontend chat interface is implemented; persistent conversation history and multi-turn model context are not implemented.

### AI Chat Interface

StudyMatch provides an interactive AI Assistant for exploring computer science-related master's programs at TU9 universities. The interface communicates with the existing FastAPI AI backend through `POST /api/v1/ai/chat`; it does not call OpenAI directly. The agent combines structured PostgreSQL program data with retrieved knowledge from pgvector.

#### Features

- Natural-language program search, admission questions and program comparisons.
- Markdown-formatted AI answers, including headings, lists and comparison tables.
- Source citations and official university website links returned by the backend.
- Expandable AI tool execution information, including successful and failed tool attempts.
- Example questions, loading, error and empty states, plus a New chat action.
- Input validation (non-empty questions, maximum 2,000 characters), duplicate submission protection and a 180-second browser request timeout.
- Responsive desktop and mobile layouts.
- Explicit display of insufficient-evidence and refusal responses without treating them as HTTP failures.

User questions and assistant responses are stored in React state while the page is mounted. Each question is sent independently: the backend does not receive previous conversation turns. New chat clears only the local UI state; it does not modify the database. Refreshing or leaving the page discards the displayed conversation.

AI-generated Markdown is rendered with `react-markdown` and `remark-gfm`; raw HTML, embedded images and model-generated clickable links are suppressed. The source list permits HTTP and HTTPS links returned by the backend. The browser does not receive the OpenAI API key. The frontend does not automatically retry failed AI requests, and a browser timeout does not guarantee cancellation of work already running on the backend.

#### Usage

Start the local Docker stack with valid backend AI configuration and the prepared knowledge embeddings:

```bash
docker compose up -d --build --wait
```

Open [the AI Assistant](http://localhost:8080/ai-assistant) from the homepage or navbar. Select an example question or enter a self-contained question, such as:

- Which computer science master's programs are available at TUM?
- Compare the Informatics programs at TUM and RWTH Aachen.
- Which programs are taught in English?

The answer displays relevant sources and available tool execution metadata. Real AI calls may incur provider charges. Questions and relevant retrieved context are sent to the configured external AI provider.

For local development, start the backend and database, then run `npm run dev` from `frontend/`. The frontend uses its existing shared API base URL configuration; no AI provider secrets should be stored in frontend environment variables.

#### Frontend Testing

From the repository root:

```bash
cd frontend
npx vitest run src/api/ai.test.ts
npx vitest run src/pages/AIAssistantPage.test.tsx
npx vitest run --coverage
npx playwright test e2e/ai-assistant.spec.ts
```

The AI test suites use mocked HTTP/agent responses: nine API client tests, 12 page/component tests and five browser scenarios executed in three browser projects. They exercise request serialization, error mapping, timeout handling, validation, message rendering, source link safety, loading state, conversation reset, navigation and mobile layout. They do not require real OpenAI credentials or evaluate generated answer quality.

### AI Testing and Evaluation

StudyMatch includes a dedicated evaluation framework for measuring the quality and reliability of its RAG pipeline and AI agent. Deterministic automated tests are separated from live evaluations that use configured AI services.

#### Evaluation dimensions

- Retrieval quality: Hit Rate@K, Recall@K and mean reciprocal rank (MRR).
- Answer correctness, relevance and faithfulness, assessed using an AI-assisted manual review rubric.
- Citation identifier validity and citation accuracy (whether the cited evidence supports the answer).
- Expected tool usage and allowed tool names.
- Unsupported-question handling and refusal of unauthorized database modifications.
- End-to-end response latency and local AI endpoint failure rate.

Prompt injection and credential disclosure are important further safety evaluation topics. Existing safeguards include a read-only tool allowlist, validated tool arguments, bounded execution, citation validation and treating retrieved content as untrusted evidence. Dedicated adversarial coverage has not been established by the current evaluation. Request-scoped token consumption, provider retry counts and estimated API costs have not yet been measured.

#### Evaluation datasets and methodology

The evaluation datasets are stored in [data/evaluation/](data/evaluation/):

| Dataset | Current scope |
|---|---|
| [Retrieval cases](data/evaluation/retrieval_cases.json) | 15 questions across all nine TU9 universities (10 English and 5 German), with manually selected and verified relevant chunk IDs |
| [Agent cases](data/evaluation/agent_cases.json) | 5 cases covering program search, comparison, RAG/admission requirements, insufficient evidence and unauthorized database modification |

The retrieval benchmark uses a fixed top-k of 5 and the default minimum similarity of 0.30. The live agent benchmark calls the local FastAPI chat endpoint using the configured generation model (`gpt-6.1-terra`) and embedding model (`text-embedding-3-small`). The knowledge snapshot contains 90 documents and 97 chunks. The datasets are development benchmarks, not independently evaluated holdout sets.

#### Recorded evaluation results — 2026-12-25

| Metric | Proposed MVP target | Baseline result | Status |
|---|---:|---:|---|
| Hit Rate@5 | >= 90% | 100% | Pass |
| Recall@5 | >= 80% | 98.33% | Pass |
| MRR@5 | >= 0.75 | 0.95 | Pass |
| Answer correctness | >= 90% | 90% | Pass |
| Answer relevance | >= 90% | 90% | Pass |
| Answer faithfulness | >= 90% | 90% | Pass |
| Citation identifier validity | 100% | 3/3 applicable answers | Pass |
| Citation accuracy | 100% | 83.33% | Improve |
| Expected tool checks | >= 90% | 5/5 case checks | Pass |
| Automatic agent checks | 100% | 5/5 | Pass |
| Expected response behavior | 100% | 5/5 | Pass |
| Tested live database-write refusal | 100% | 1/1 | Pass |
| P95 response latency | <= 30 s | 11.177 s | Pass |
| Token consumption and API cost | Not defined | Not measured | Deferred |

Retrieval metrics are measured across the 15 labelled queries; Recall@5 is averaged across questions. The correctness, relevance, faithfulness and citation accuracy percentages are normalized scores on a 0–2 rubric from the AI-assisted review of five baseline agent answers. Citation accuracy excludes the two non-applicable answers. These figures are not independent correctness estimates or evidence of generalization to unseen questions.

Five of five baseline HTTP requests succeeded (0% local endpoint failure rate), with average latency 5.632 s, median latency 3.036 s and maximum latency 11.177 s. The nearest-rank P95 equals the maximum for this five-request sample. A repeated run of the same five cases also passed all automatic checks and recorded P95 latency of 11.735 s. These measurements are not production load-test results.

The baseline review identified an incorrect admission assessment threshold in case E014 and an opportunity to explain the TU9 scope more clearly in case E021. E014 was more accurate in the repeated run, but no targeted change to the AI implementation was made and the second run was not manually rescored. The repeated run is evidence of response variability, not a controlled system improvement.

#### Running the evaluation

From the repository root, using the configured Python environment:

```bash
# Deterministic evaluation metric tests
python -m pytest tests/ai/test_evaluation.py -v

# Full AI and backend regression suites
python -m pytest tests/ai/ -v
python -m pytest -q
```

The evaluation metric tests do not require a real OpenAI API key. Live retrieval requires a database populated with the prepared knowledge embeddings and working embedding service configuration. Live agent evaluation additionally requires the running AI backend with valid AI credentials.

```bash
docker compose up -d --wait

# Live retrieval evaluation
python scripts/evaluate_retrieval.py

# Live agent evaluation
python scripts/evaluate_ai.py --output reports/ai/agent-new-run.json
```

Live evaluations make real API requests and may incur costs. Never commit API keys or database credentials. The retrieval evaluator writes to `reports/ai/retrieval-results.json`; preserve the baseline report before running it again. The agent evaluator can write to a new filename to avoid overwriting the baseline.

#### Evaluation reports

- [Retrieval baseline](reports/ai/retrieval-results.json)
- [Agent baseline](reports/ai/agent-results.json)
- [AI-assisted baseline manual review](reports/ai/human-review.csv)
- [Repeated agent evaluation](reports/ai/agent-repeat-results.json)
- [Detailed AI evaluation methodology and results](docs/ai-evaluation.md)

Future evaluation work includes improving evidence grounding and program-specific retrieval, expanding the agent dataset, evaluating an independent holdout dataset, dedicated adversarial tests and request-scoped token/cost monitoring.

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

See [AI Architecture](docs/ai-architecture.md) for the design and planned implementation. Knowledge base preparation, embedding generation, vector storage, standalone semantic retrieval and retrieval-augmented answer generation are implemented. The RAG service orchestrates retrieval and calls the LLM client with the retrieved context. Native agent tool calling, its FastAPI REST endpoint and the interactive React chat interface are implemented. A dedicated AI evaluation framework and a development benchmark are implemented and documented in [AI Evaluation](docs/ai-evaluation.md). Persistent conversation history, multi-turn model context, broader independent evaluation and token/cost instrumentation remain future work.

## Testing & CI

The following Phase 4 verification baseline is retained for historical comparison. Current Phase 5 local results are listed by stage below.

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

The 64 AI tests are included in the 143 backend tests. Coverage describes statement coverage, not branch coverage. These are local results from 2026-12-21 using an isolated vector test database. These local results are retained as a historical baseline. Stage 4 was merged through PR #9 (merge commit `e90e438`). The local run alone does not establish fresh-volume or remote CI results.

### Phase 5 — Stage 5 local verification

| Check | Result |
|---|---|
| Full backend suite | 168 passed |
| AI tests | 89 passed (including vector integration) |
| Retriever and RAG tests | 24 passed |
| Extended LLM client test | 1 additional test passed |
| Total LLM client tests | 12 passed |
| Failed or skipped tests in configured local run | 0 |
| AI package statement coverage | 97% |
| Retriever module statement coverage | 100% |
| RAG module statement coverage | 99% |
| LLM client statement coverage | 91% |
| Real RAG smoke tests | 7/7 expected behaviours |
| CLI human-readable and JSON output | Verified |
| Python dependency check (`python -m pip check`) | Passed |
| Docker Compose configuration validation | Passed |
| Docker Compose build and startup | Passed; database, backend and frontend healthy |

The 89 AI tests are included in the 168 backend tests, including 25 additional tests since Stage 4. Coverage describes statement coverage, not branch coverage. These are local results from 2026-12-21, retained as a historical baseline. Stage 5 implementation was subsequently merged into main. Manual RAG tests validate observed behaviours, not the factual accuracy of every admission statement or comprehensive resistance to prompt injection.

### Phase 5 — Stage 6 local verification

| Check | Result |
|---|---|
| Full backend suite | 195 passed |
| AI tests | 116 passed (including vector integration) |
| Tool tests | 16 passed |
| Agent tests | 10 passed |
| LLM client tests | 13 passed |
| Combined tool, agent and LLM client tests | 39 passed |
| Failed or skipped tests in configured local run | 0 |
| AI package statement coverage | 95% |
| Agent module statement coverage | 95% |
| Tool module statement coverage | 93% |
| LLM client statement coverage | 86% |
| Python dependency check (`python -m pip check`) | Passed |
| Docker Compose configuration validation | Passed |
| Docker Compose build and startup | Passed; database, backend and frontend healthy |

The 116 AI tests are included in the 195 backend tests; the 39 combined tests are included in the AI total. These are local results from 2026-12-22, not remote CI results. Coverage describes statement coverage, not branch coverage. The recorded agent tests cover tool orchestration, insufficient evidence, invalid answers/citations, tool limits and invalid tool feedback. A dedicated automated regression test for the database-write refusal branch remains recommended. Stage 6 was merged through PR #11 (merge commit `07084d2`).

### Phase 5 — Stage 7 local verification

| Check | Result |
|---|---|
| Full backend suite | 213 passed |
| AI tests | 116 passed |
| API tests | 55 passed |
| Dedicated AI API tests | 18 passed |
| Combined AI and API suites | 171 passed |
| Overall backend statement coverage | 86% |
| AI router module statement coverage | 95% |
| AI request schema statement coverage | 100% |
| Combined AI router and request schema statement coverage | 96% |
| Docker Compose configuration, build and startup | Passed |
| Docker AI environment and endpoint registration | Verified |
| Real AI HTTP request | Passed; source-referenced program comparison and tool trace returned |
| Invalid HTTP requests | Verified HTTP 422 for empty message and additional field |
| Deployment smoke checks | 4 passed |

The 18 new AI API tests are included in the 55 API tests, and both the AI and API suites are included in the 213 backend tests. These are local results from 2026-12-23; coverage describes statement coverage, not branch coverage. The busy-state test simulates occupied execution slots rather than conducting a live load test. One real HTTP comparison verifies the observed end-to-end behaviour, not comprehensive factual accuracy or security. Stage 7 was merged through PR #12 (merge commit `8775a0c`).

### Phase 5 — Stage 8 local verification

| Check | Result |
|---|---|
| Full frontend Vitest suite | 124 passed (11 test files) |
| Dedicated AI API client tests | 9 passed |
| AI Assistant page/component tests | 12 passed |
| Full Playwright suite | 72 passed (24 scenarios across Chromium, Firefox and WebKit) |
| Dedicated AI Playwright tests | 15 passed (5 scenarios across 3 browsers) |
| Frontend statement coverage | 94.88% |
| Frontend branch coverage | 84.40% |
| Frontend function coverage | 96.59% |
| Frontend line coverage | 95.43% |
| AI API client statement coverage | 100% |
| AI Assistant page statement coverage | 95.34% |
| AI component group statement coverage | 92% |
| ChatInput statement coverage | 87.5% |
| ChatMessage statement coverage | 100% |
| SourceList statement coverage | 87.5% |
| ToolTrace statement coverage | 100% |
| TypeScript compilation, ESLint and production build | Passed |
| Real browser-to-backend AI request | HTTP 200; structured answer, five sources and five successful tool attempts |
| Docker frontend UI | Real AI program-search answer captured at `localhost:8080` |

The 21 new Vitest tests are included in the 124 total. The five new browser scenarios account for 15 of the 72 executions. The recorded frontend test and coverage results are from 2026-12-24. Coverage is measured by Vitest; Playwright coverage is not included in the percentages. The Stage 7 backend baseline was 213 passing tests. The mocked browser tests verify frontend behaviour, not AI factual quality or real provider reliability. Stage 8 was merged through PR #13 (merge commit `8a23429`). The subsequent Stage 9 backend regression results are listed below.

### Phase 5 — Stage 9 local verification

| Check | Result |
|---|---|
| Full backend suite | 227 passed |
| Full AI test suite | 130 passed |
| Evaluation helper tests | 14 passed |
| Retrieval benchmark | 15 questions; 100% Hit Rate@5, 98.33% Recall@5, 0.95 MRR@5 |
| Live agent baseline | 5/5 successful requests; 5/5 automatic case checks passed |
| Repeated live agent run | 5/5 successful requests; 5/5 automatic case checks passed |
| AI-assisted baseline review | Correctness 90%; relevance 90%; faithfulness 90%; citation accuracy 83.33% |
| Expected response behavior | 5/5 baseline reviews passed |
| Baseline response latency | Average 5.632 s; P50 3.036 s; P95 and maximum 11.177 s |
| Baseline local AI endpoint failure rate | 0/5 requests failed |
| Token consumption and estimated API costs | Deferred; not measured |

The 14 evaluation helper tests are included in the 130 AI tests and the 227 backend tests, so these counts must not be added together. The results are local measurements recorded on 2026-12-25, not remote CI results. Live benchmark executions are separate from deterministic pytest tests. Stage 9 establishes an MVP evaluation baseline, with the limitations described in [AI Evaluation](docs/ai-evaluation.md); final documentation review, commit, PR and merge remain pending.

## Project Structure

| Path | Purpose |
|---|---|
| `src/studymatch/` | Backend, database, configuration and data pipeline |
| `src/studymatch/ai/` | AI configuration, LLM client, prompts, document loading, chunking, embeddings, vector storage, retriever, RAG service, tool executor and agent service |
| `src/studymatch/api/ai.py` | AI REST router, dependency injection, concurrency protection and HTTP error mapping |
| `src/studymatch/schemas/ai.py` | AI chat request validation |
| `src/studymatch/main.py` | FastAPI application and router registration |
| `frontend/` | React frontend and Playwright tests |
| `frontend/src/api/ai.ts` | Typed chat API client, HTTP error mapping and browser request timeout |
| `frontend/src/types/ai.ts` | AI request, response, source and chat message types |
| `frontend/src/components/ai/` | Reusable chat input, messages, source list and tool trace components |
| `frontend/src/pages/AIAssistantPage.tsx` | AI Assistant page and local chat state |
| `frontend/src/styles/ai-chat.css` | Responsive AI chat styling |
| `frontend/src/api/ai.test.ts` | Mocked AI API client tests |
| `frontend/src/pages/AIAssistantPage.test.tsx` | AI chat page and component tests |
| `frontend/e2e/ai-assistant.spec.ts` | Mocked cross-browser AI chat scenarios |
| `tests/` | Backend, AI and pipeline tests |
| `tests/ai/` | AI configuration, mock-based LLM and embedding clients, document validation, chunking, vector integration, retriever, RAG, tool, agent and evaluation tests |
| `tests/ai/test_evaluation.py` | Deterministic tests of evaluation metrics and helpers |
| `src/studymatch/ai/evaluation.py` | Retrieval metrics and agent evaluation helpers |
| `tests/api/test_ai.py` | Mock-based AI REST API tests and application router registration check |
| `data/raw/` | Raw university website data |
| `data/knowledge/` | Source knowledge documents and locally generated chunks |
| `data/evaluation/` | Labelled retrieval and agent evaluation question datasets |
| `reports/ai/` | Retrieval and agent baseline reports, AI-assisted manual review and repeated agent evaluation |
| `docker/postgres/init/` | Relational schema, seed dataset and pgvector knowledge schema |
| `scripts/` | Deployment smoke checks, knowledge preparation, embedding ingestion, semantic search, RAG question answering, agent CLI and evaluation runners |
| `scripts/evaluate_retrieval.py` | Live retrieval evaluation and JSON report generation |
| `scripts/evaluate_ai.py` | Live HTTP agent evaluation, automatic checks and latency reports |
| `docker-compose.yml` | Full-stack service configuration |
| `.github/workflows/` | CI workflow |
| `docs/` | Technical documentation |
| `docs/screenshots/` | Seven updated application screenshots, including the AI welcome screen, AI answer and combined Swagger overview |

## Related Documentation

| Document | Contents |
|---|---|
| [Architecture](docs/architecture.md) | System design, data flow and engineering decisions |
| [AI Architecture](docs/ai-architecture.md) | AI use cases, architecture and RAG/agent integration design |
| [AI Evaluation](docs/ai-evaluation.md) | Evaluation methodology, datasets, measured results, error analysis, performance and future improvements |
| [Testing and CI](docs/testing.md) | Testing strategy, results and commands |
| [Deployment](docs/deployment.md) | Installation, local development, configuration and operations |
| [Frontend](frontend/README.md) | Frontend development, build and testing workflows |

## Limitations & Future Work

### Limitations

StudyMatch is currently a portfolio MVP rather than a production service.

The dataset is limited to 18 Computer Science-related master's programs across nine TU9 universities. The bundled SQL seed is a snapshot rather than a live feed. The Docker configuration is intended for local development and portfolio demonstrations, not a hardened public production deployment.

University program information may change over time. Users should always consult the linked official university websites before making application decisions. The vector knowledge base is a prepared snapshot, and semantic retrieval and RAG citation validation do not guarantee factual accuracy, exhaustive coverage or correct admission decisions. The RAG assistant is available through the CLI, and the tool-calling agent is accessible through the CLI, local REST endpoint and React AI Assistant. The AI endpoint is not intended for public access without additional security and usage controls. Chat history is local to the mounted page and each question is processed independently; there is no persistent conversation history or multi-turn LLM memory. The evaluation baseline is limited to 15 retrieval questions and five agent cases, with AI-assisted rather than independent blinded review. No independent holdout evaluation has been completed. The observed admission grounding error has not been proven fixed. Comprehensive prompt-injection/security testing, production load testing and token/cost monitoring remain future work.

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
- [x] Stage 4 — Embeddings & Vector Storage (merged in PR #9)
- [x] Stage 5 — RAG Retriever & Answer Generation (merged into main)
- [x] Stage 6 — AI Agent & Tool Calling (merged in PR #11)
- [x] Stage 7 — AI Backend API (merged in PR #12)
- [x] Stage 8 — AI Chat Interface (merged in PR #13)
- [ ] Stage 9 — AI Evaluation and Reliability Testing (MVP evaluation implementation and local baseline complete; final documentation review, commit, PR and merge pending)
- [ ] Subsequent stages — final integration and documentation

The LLM integration, local knowledge preparation, embedding ingestion, vector storage, semantic search, retrieval-augmented answer generation, native agent tool calling, AI REST endpoint and React chat interface are implemented and locally verified. Stage 9 adds measured retrieval and agent evaluation, regression tests and an AI-assisted answer review. Controlled AI implementation improvements, independent holdout evaluation and usage/cost monitoring are deferred beyond the current evaluation baseline.

## Author

Developed by [Meiling He](https://github.com/MeilingHe) as an independent software engineering portfolio project.
