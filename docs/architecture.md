# StudyMatch — System Architecture

## 1. Architecture Overview

StudyMatch is a full-stack web application for discovering,
filtering and comparing computer science-related master's
programs at Germany's TU9 universities, with a source-backed AI Assistant.

The system combines an automated data pipeline, a relational
database, a RESTful backend API, an interactive frontend
a custom retrieval-augmented generation (RAG) pipeline, a native tool-calling AI agent and automated software engineering workflows.

The current MVP covers 18 master's programs across all
nine TU9 universities.

The architecture separates data collection, persistence,
business logic, presentation and infrastructure to improve
maintainability, testability and reproducibility.

## 2. System Architecture Diagram

```mermaid
flowchart TD
    A["TU9 University Websites"]

    subgraph Pipeline["Data Pipeline"]
        B["Data Collection - Requests"]
        C["HTML Parsing - BeautifulSoup"]
        D["Data Processing - Python"]

        B --> C
        C --> D
    end

    A --> B

    subgraph Docker["Docker Compose"]
        E[("PostgreSQL 17 + pgvector")]
        F["FastAPI / Uvicorn"]
        G["Nginx - Static Files and Reverse Proxy"]
        V[("Persistent PostgreSQL Volume")]
        S["Program Seed and Knowledge Schema"]
        AI["AI Agent and RAG Services"]
        F --> AI
        AI --> E

        F <-->|SQLAlchemy / Psycopg 3| E
        G <-->|REST API / JSON| F
        E --- V
        S -. First initialization .-> E
    end

    D -->|Data Import| E

    H["User Browser - React / TypeScript"]
    H <-->|HTTP| G

    O["External OpenAI APIs"]
    AI <-->|Responses and embeddings| O

    subgraph CI["GitHub Actions CI"]
        I["Backend Tests - Pytest"]
        J["Frontend Tests - Vitest"]
        K["End-to-End Tests - Playwright"]
        L["Docker Build"]
        M["Application and AI Smoke Tests"]
    end

    I -. Verifies .-> F
    J -. Verifies .-> H
    K -. Verifies .-> G
    L -. Builds .-> Docker
    M -. Verifies .-> F
```

GitHub Actions represents the automated quality assurance
workflow rather than a runtime application service.

The data pipeline and AI knowledge preparation/embedding ingestion can be executed separately when the snapshots need to be refreshed. They are not required for every startup. AI provider calls occur only for live AI operations; ordinary program browsing and deterministic tests do not require provider credentials.

## 3. Component Responsibilities

| Component | Responsibility |
|---|---|
| Requests | Retrieve HTML from official university websites |
| BeautifulSoup | Parse HTML and extract relevant program information |
| Python Data Pipeline | Process, normalize and import university program data |
| PostgreSQL with pgvector | Store structured university/program records and vector knowledge chunks |
| OpenAI Python SDK | Responses API generation and native function calling; Embeddings API query and document vectors |
| AI module | Document preparation, vector retrieval, RAG, read-only tools, agent orchestration and evaluation |
| SQLAlchemy | Manage database access, queries and object-relational mapping |
| Psycopg 3 | Provide PostgreSQL database connectivity |
| FastAPI | Expose application functionality through REST endpoints |
| Uvicorn | Run the FastAPI application as an ASGI server |
| Pydantic | Validate API data and define response schemas |
| Pydantic Settings | Centralize and validate backend configuration |
| React | Provide the interactive user interface |
| TypeScript | Support static type checking in frontend development |
| Vite | Provide frontend development and production build tooling |
| React Router | Manage client-side application navigation |
| Nginx | Serve compiled frontend assets and proxy API requests |
| Docker Compose | Coordinate application services and startup dependencies |
| GitHub Actions | Automatically execute tests and build checks |

## 4. Data Architecture

### 4.1 Data Collection and Processing

The data pipeline retrieves information from official
TU9 university websites.

The processing workflow consists of:

1. Fetching university program pages using Requests.
2. Parsing HTML using BeautifulSoup.
3. Extracting relevant program attributes.
4. Normalizing the extracted information.
5. Saving structured records to PostgreSQL using SQLAlchemy.

Source URLs and last-checked timestamps are retained to
support data transparency and traceability.

### 4.2 Database Structure

The relational data model contains two core entities:

- University
- Program

A university can offer multiple master's programs.

```mermaid
erDiagram
    UNIVERSITY ||--o{ PROGRAM : offers
```

Program records contain information such as:

- Program name
- Degree
- Teaching language
- ECTS credits
- Duration
- Start semester
- Admission type
- Application deadline
- Official source URL
- Last-checked timestamp

The data import logic identifies existing universities and
programs and updates existing program records rather than
creating unnecessary duplicates.

### 4.3 Database Initialization

The AI knowledge base complements the relational schema with `knowledge_chunks`, linked to `programs(id)`. The source snapshot contains 90 documents across 18 programs and was prepared into 97 chunks. Each chunk preserves source metadata and an embedding stored as a 1,536-dimensional vector. Source documents are version-controlled; generated chunks and stored embeddings are regenerated locally.

SQL initialization files are provided at:

- `docker/postgres/init/01-init.sql` — relational schema and seed data.
- `docker/postgres/init/02-knowledge.sql` — vector extension, knowledge schema and indexes.

When PostgreSQL starts with a new database volume,
both initialization scripts create the required schemas and import the bundled program dataset. The knowledge schema is created without making any embedding API requests; knowledge ingestion is a separate operation.

Existing initialized volumes retain their data and do not
execute the initialization scripts again. Apply the knowledge schema explicitly to an older volume when necessary, after backing up its data (see [AI Deployment](ai-deployment.md)).

This allows the application to be deployed without accessing
university websites during startup.

## 5. Backend Architecture

The backend is implemented using FastAPI and follows a
separation of responsibilities between API routes,
data schemas, database access and application configuration.

| Directory | Responsibility |
|---|---|
| `src/studymatch/api/` | REST API endpoints |
| `src/studymatch/schemas/` | Pydantic API schemas |
| `src/studymatch/db/` | Database models, connections and initialization |
| `src/studymatch/pipeline/` | Data collection and processing |
| `src/studymatch/core/` | Configuration, logging, middleware and error handling |
| `src/studymatch/ai/` | LLM client, embeddings, vector retrieval, RAG, agent tools and evaluation metrics |
| `src/studymatch/api/ai.py` | AI chat endpoint and HTTP error mapping |
| `src/studymatch/schemas/ai.py` | AI chat request validation |

The API supports:

- Program retrieval
- Program search and filtering
- Sorting and pagination
- Individual program details
- Program comparison
- University retrieval
- Application health and database readiness checks
- AI chat through `POST /api/v1/ai/chat`, including structured source references and tool traces

Interactive API documentation is automatically generated
through OpenAPI and Swagger UI.

### 5.1 Request Processing

```mermaid
sequenceDiagram
    participant Browser
    participant Nginx
    participant FastAPI
    participant SQLAlchemy
    participant PostgreSQL

    Browser->>Nginx: GET /api/v1/programs
    Nginx->>FastAPI: Forward API request
    FastAPI->>SQLAlchemy: Query programs
    SQLAlchemy->>PostgreSQL: Execute SQL
    PostgreSQL-->>SQLAlchemy: Database records
    SQLAlchemy-->>FastAPI: Query results
    FastAPI-->>Nginx: JSON response
    Nginx-->>Browser: HTTP response
```

### 5.2 Reliability and Error Handling

The backend includes:

- Centralized application configuration.
- Configurable logging levels.
- HTTP request logging.
- Consistent API error responses.
- Database session rollback on exceptions.
- Database connection pool validation.
- Dedicated health and readiness endpoints.

The application avoids exposing internal exception details in API error responses. The synchronous AI route validates input, injects a request-scoped agent service, limits active AI executions to two per backend process and reports unavailable configuration with HTTP 503. AI execution does not block ordinary program browsing when credentials are absent. A process-local concurrency limit is not a distributed rate limiter.

### 5.3 AI request processing

The native tool-calling agent selects from four allowlisted read-only tools: program search, details, comparison and knowledge retrieval. The application validates arguments, executes tools and validates cited source IDs before returning a response. Retrieved text is untrusted evidence. The agent can make multiple bounded model requests, but each chat question is processed independently. See [AI Architecture](ai-architecture.md) for the detailed AI data flow and safeguards.

## 6. Frontend Architecture

The frontend is implemented using React and TypeScript.

Its main responsibilities include presenting program
information and managing user interactions.

| Directory | Responsibility |
|---|---|
| `frontend/src/api/` | Backend API communication |
| `frontend/src/components/` | Reusable UI components |
| `frontend/src/pages/` | Application pages |
| `frontend/src/types/` | TypeScript data types |
| `frontend/src/config/` | Frontend environment configuration |
| `frontend/src/utils/` | Shared utility functions |

The frontend provides:

- Responsive application layouts.
- Program search and filtering.
- Program detail pages.
- Side-by-side comparison of up to three programs.
- Loading, error and empty states.
- Retry functionality for failed program list requests.
- AI Assistant at `/ai-assistant`, with Markdown answers, validated source links, expandable tool traces, example questions and loading/error states.
- Independent chat questions and temporary React state; no persisted history or multi-turn LLM context.

In the Docker deployment, Vite builds the React application
into static assets that are served by Nginx.

Nginx also proxies API requests to the FastAPI backend,
preserving the `/api/v1` prefix.

## 7. Deployment Architecture

The complete application is deployed locally using
Docker Compose.

### 7.1 Services

| Service | Technology | Default host port |
|---|---|---|
| Frontend | React production build / Nginx | 8080 |
| Backend | FastAPI / Uvicorn | 8000 |
| Database | PostgreSQL 17 with pgvector | 5432 |

The services communicate through a shared Docker network.

Published service ports are bound to the local loopback
interface for local development and portfolio demonstrations.

### 7.2 Service Startup

The database and backend have dedicated health checks. The frontend is also health-checked in the current Compose deployment.

```mermaid
flowchart TD
    A["Start PostgreSQL"]
    B["PostgreSQL passes pg_isready"]
    C["Start FastAPI backend"]
    D["Backend passes /ready"]
    E["Start Nginx frontend"]
    F["Application available"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

The backend waits for PostgreSQL to become healthy.
The frontend waits for the backend to become healthy.

The application exposes:

- `GET /health` — backend liveness.
- `GET /ready` — database connectivity and readiness.

The services use the `unless-stopped` restart policy.
This policy handles container exits but does not automatically
restart containers solely because they become unhealthy.

### 7.3 Data Persistence

PostgreSQL data is stored in a persistent named Docker volume.

Removing or recreating application containers does not
remove the database volume unless volume deletion is
explicitly requested.

Database backup and restoration have been verified using
`pg_dump` and `psql`.

## 8. Testing Architecture

Most isolated backend tests use SQLite. A dedicated PostgreSQL/pgvector test database exercises real vector insertion and retrieval with synthetic vectors. Frontend tests use mocked API responses through MSW or mocks, and Playwright exercises the Docker deployment while intercepting AI chat requests. GitHub Actions coordinates automated testing and build checks; it is not part of the runtime request flow. Live model/embedding evaluation is separate. Stage 10 configures a pgvector CI service and AI smoke checks, including missing-credential behavior; remote verification of these changes is pending.

For test levels, verified results, execution commands and the CI workflow, see [Testing Documentation](testing.md).

## 9. Engineering Decisions

The following decisions describe the design rationale
behind the current implementation.

| Decision | Rationale |
|---|---|
| PostgreSQL instead of JSON-only storage | Supports relational data models, structured queries, filtering and persistent storage |
| SQLAlchemy ORM | Separates application logic from low-level database access and simplifies query construction |
| FastAPI | Provides typed request validation, REST API development and automatic OpenAPI documentation |
| Pydantic | Supports consistent API schemas and data validation |
| React with TypeScript | Enables reusable UI components and static type checking |
| Docker Compose | Provides reproducible deployment of the frontend, backend and database |
| Multi-stage frontend Docker build | Separates frontend build dependencies from the final Nginx runtime image |
| Nginx reverse proxy | Provides a consistent frontend origin for API requests and simplifies containerized communication |
| Centralized configuration | Reduces duplicated settings and environment-specific configuration errors |
| Health and readiness checks | Distinguish application availability from database readiness |
| Centralized logging and error handling | Improves debugging, maintainability and failure transparency |
| Persistent Docker volume | Preserves database records independently of application container lifecycles |
| Bundled SQL seed dataset | Enables deployment without scraping university websites during startup |
| pgvector in existing PostgreSQL | Keeps structured data, embeddings and source metadata in the same database |
| Native SDK and read-only tool registry | Explicit tool schemas and bounded execution without a separate agent orchestration framework |
| Separate live evaluation | Keeps automated CI deterministic and avoids paid provider dependence |

## 10. Limitations and Trade-offs

StudyMatch is currently a portfolio MVP rather than
a commercial production service.

The current architecture has the following limitations:

- The dataset contains 18 selected programs across nine
  TU9 universities.
- Website-specific parsers may require updates when
  university websites change.
- The bundled SQL dataset represents a snapshot rather
  than continuously synchronized information.
- SQLite tests do not cover every PostgreSQL-specific behavior.
- The Docker deployment is designed for local use rather
  than hardened public production hosting.
- Deployment smoke tests verify endpoint availability rather than exhaustive application correctness.
- AI answers and retrieval can be incomplete or incorrect despite source identifier validation.
- AI uses a third-party provider; questions and relevant evidence are sent to that provider.
- Independent holdout evaluation, comprehensive adversarial safety tests, usage/cost monitoring and production hardening are deferred.

These limitations reflect the intended scope of the MVP.

## 11. Future Architecture Evolution

Phase 5 AI integration is implemented: a configurable LLM client, source-backed knowledge preparation and embeddings, standalone RAG, a native agent, FastAPI chat endpoint, React Assistant and a measured evaluation baseline. Final Stage 10 deployment/CI verification and documentation are in progress.

Potential future work includes retrieval and grounding improvements, broader independently evaluated datasets, multi-turn conversation support, stronger adversarial testing and operational usage controls. These are not requirements for the current portfolio MVP.

## 12. Related Documentation

- [Project README](../README.md)
- [Frontend Documentation](../frontend/README.md)
- [Docker Compose Configuration](../docker-compose.yml)
- [GitHub Actions Workflow](../.github/workflows/ci.yml)
- [Deployment Smoke Tests](../scripts/smoke-test.sh)
- [Testing Documentation](testing.md)
- [Deployment Documentation](deployment.md)
- [AI Architecture](ai-architecture.md)
- [AI Deployment](ai-deployment.md)
- [AI Evaluation](ai-evaluation.md)
