# StudyMatch AI Deployment Guide

## 1. Prerequisites

- Git, Docker and Docker Compose.
- Python 3.13 for host-side setup, ingestion, evaluation and backend tests.
- Node.js 24 and npm for local frontend testing and development.
- An OpenAI API key only for live generation, embedding and AI evaluation. Ordinary program browsing and deterministic automated tests do not need a real key.

Clone the repository if you have not already done so:

```bash
git clone https://github.com/MeilingHe/studymatch.git
cd studymatch
```

For general installation and local development, see [Deployment](deployment.md).

## 2. Environment configuration

From the repository root, copy templates only if the corresponding files do not exist:

```bash
test -f .env || cp .env.example .env
test -f src/studymatch/.env || cp src/studymatch/.env.example src/studymatch/.env
```

Configure `POSTGRES_USER`, `POSTGRES_PASSWORD` and `POSTGRES_DB` in the root `.env`. Use URL-safe local credentials. For an existing volume, retain the credentials used at initialization.

For host-side Python scripts, ensure `DATABASE_URL` in `src/studymatch/.env` points to the same database at `localhost:5432`, for example:

```dotenv
DATABASE_URL=postgresql+psycopg://your_user:your_password@localhost:5432/studymatch
```

Replace the example credentials with your local settings. For live AI operations, add or update these variables in the same backend file:

```dotenv
OPENAI_API_KEY=your_api_key
OPENAI_MODEL=gpt-6.1-terra
OPENAI_TIMEOUT=30
OPENAI_MAX_RETRIES=2
OPENAI_MAX_OUTPUT_TOKENS=1024
```

The generation model is configurable; the recorded evaluation used the identifier above. For non-AI development, leave the API key unset or empty; do not retain the placeholder as a real value.

Docker Compose loads the backend environment file at runtime when present; the explicit Compose database connection uses the internal service hostname `db`. Host Python scripts use the local connection. Recreate the backend after changing its environment. Do not commit credentials or pass them to Vite/frontend builds.

To configure the local Python environment (needed for the following host-side ingestion and evaluation commands):

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install -e .
```

Reuse an existing configured environment instead of recreating it.

## 3. Start the application

From the project root:

```bash
docker compose config --quiet
docker compose up -d --build --wait --wait-timeout 120
docker compose ps
```

Fresh PostgreSQL volumes automatically run `01-init.sql` (18 program records and nine universities) and `02-knowledge.sql` (pgvector extension and knowledge schema). Startup does not generate embeddings or make a paid AI request.

If reusing an older database volume without the knowledge schema, back up the database first (see [Deployment](deployment.md#database-persistence-backup-and-restoration)), then apply the schema to the running pgvector-compatible database:

```bash
docker compose exec -T db sh -c \
  'psql -v ON_ERROR_STOP=1 --single-transaction -U "$POSTGRES_USER" -d "${POSTGRES_DB:-$POSTGRES_USER}" -f -' \
  < docker/postgres/init/02-knowledge.sql
```

Do not delete the database volume to apply a schema change.

## 4. Initialize the knowledge base

For a fresh knowledge installation or deliberate refresh, activate the configured host Python environment and verify the database connection.

```bash
python scripts/prepare_knowledge.py
```

This validates and splits the version-controlled `data/knowledge/documents.json` into `data/knowledge/chunks.jsonl`. The recorded preparation produced 97 chunks from 90 source documents.

With a valid embedding service configuration, generate and store vectors:

```bash
python scripts/embed_knowledge.py
```

This makes real embedding API requests and atomically replaces the stored knowledge snapshot. The current embedding model is `text-embedding-3-small`, with 1,536 dimensions. Avoid rerunning ingestion unnecessarily; a previously populated database volume retains the embeddings.

Verify the vector extension and stored knowledge count without making a provider request:

```bash
docker compose exec -T db sh -c \
  'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SELECT extname, extversion FROM pg_extension;"'

docker compose exec -T db sh -c \
  'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SELECT COUNT(*) FROM knowledge_chunks;"'
```

The recorded knowledge snapshot contains 97 rows after ingestion. A fresh schema before ingestion is expected to contain no chunks.

## 5. Verify the application

| Component | Default address |
|---|---|
| Frontend | http://localhost:8080 |
| AI Assistant | http://localhost:8080/ai-assistant |
| Backend health | http://localhost:8000/health |
| Backend readiness | http://localhost:8000/ready |
| Swagger UI | http://localhost:8000/docs |
| AI chat endpoint (POST) | http://localhost:8000/api/v1/ai/chat |

Verify health and readiness:

```bash
curl -fsS http://localhost:8000/health
curl -fsS http://localhost:8000/ready
curl -fsS http://localhost:8080/api/v1/programs
```

With a live AI-configured backend and ingested knowledge, optionally submit a question:

```bash
curl -sS --max-time 180 \
  -X POST http://localhost:8000/api/v1/ai/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Compare TUM and RWTH Informatics."}' | python -m json.tool
```

This optional request may incur generation and embedding charges. The response includes status, answer, sources, tools used and tool trace. Questions and relevant evidence are sent to the configured external provider. Check the original university sources rather than treating an AI answer as definitive.

## 6. Run smoke tests

With Docker running, from the project root:

```bash
bash scripts/smoke-test.sh
bash scripts/smoke-test-ai.sh
```

The first script checks health, readiness, programs and universities. The second additionally checks AI endpoint registration and expects HTTP 422 for an empty message. Neither intentionally makes a valid AI provider request. Host `python3` is required for the AI smoke script.

Both scripts passed locally on 2026-12-26 with all three Docker services healthy. The Stage 10 CI runs the same scripts in its full-stack E2E job and additionally tests missing-credential behavior (no OpenAI key, valid question returns HTTP 503). These new remote CI results remain pending. Do not unset or print your real local API key just to reproduce the clean CI environment.

## 7. Run automated tests

### Backend tests

From the project root, activate the Python virtual
environment and run:

```bash
python -m pytest -v
```

Run the AI-specific tests:

```bash
python -m pytest tests/ai/ -v
```

Run the evaluation metric tests:

```bash
python -m pytest tests/ai/test_evaluation.py -v
```

Run backend tests with coverage:

```bash
python -m pytest -v \
  --cov=studymatch \
  --cov-report=term-missing
```

The automated AI tests use mocked LLM and embedding
responses. They do not require a real OpenAI API key.

The vector storage integration test uses a dedicated PostgreSQL database with pgvector enabled. Its fixture refuses any database name other than `studymatch_vector_test` and rolls back test transactions. If the test URL is unset, the integration case is skipped.

For a new isolated test database only (skip creation if it already exists and is initialized), run from the project root:

```bash
docker compose exec -T db sh -c \
  'createdb -U "$POSTGRES_USER" studymatch_vector_test'

docker compose exec -T db sh -c \
  'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d studymatch_vector_test -f -' \
  < docker/postgres/init/01-init.sql

docker compose exec -T db sh -c \
  'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d studymatch_vector_test -f -' \
  < docker/postgres/init/02-knowledge.sql
```

Stop if database creation or initialization fails. Do not point the test URL at the application database. Set `TEST_VECTOR_DATABASE_URL` in the backend environment file or local process environment, using actual local test credentials:

```dotenv
TEST_VECTOR_DATABASE_URL=postgresql+psycopg://your_user:your_password@localhost:5432/studymatch_vector_test
```

Then run:

```bash
python -m pytest tests/ai/test_vector_store.py -v
```

All three tests should pass, including the real vector integration case. No embedding API key is needed. CI configures its own disposable pgvector service and test database.

### Frontend tests

```bash
cd frontend

npm ci
npm run lint
npx vitest run
npm run build
```

### End-to-end tests

Start the Docker application from the project root:

```bash
docker compose up -d --wait
```

Then run Playwright:

```bash
cd frontend

npx playwright install
PLAYWRIGHT_BASE_URL=http://localhost:8080 npx playwright test
```

Run only the AI Assistant E2E tests:

```bash
PLAYWRIGHT_BASE_URL=http://localhost:8080 npx playwright test e2e/ai-assistant.spec.ts
```

The AI Assistant browser tests use mocked AI responses.

### Recorded local test results

| Test suite | Result |
|---|---:|
| Backend tests | 227 passed |
| AI tests | 130 passed |
| Evaluation metric tests | 14 passed |
| Frontend tests | 124 passed |
| Playwright executions | 72 passed |

The AI and evaluation metric tests are included in the backend test total. Backend results were reconfirmed during Stage 10 (227 passed), while frontend and browser results are the recorded Stage 9 regression baseline. See [Testing and CI](testing.md) for details.

## 8. Run live AI evaluations

Live evaluations are optional, not deployment prerequisites. From the project root, activate the configured host Python environment and use the same local dataset/configuration as the baseline. Live evaluations require:

- A running PostgreSQL database with pgvector.
- Populated program and knowledge data.
- Valid backend AI configuration.
- Available embedding and language model services.
- A running AI backend for agent evaluation.

Run retrieval evaluation from the project root:

```bash
python scripts/evaluate_retrieval.py
```

Run agent evaluation:

```bash
python scripts/evaluate_ai.py \
  --output reports/ai/agent-new-run.json
```

The retrieval evaluation writes to:

`reports/ai/retrieval-results.json`

Preserve a copy of the existing baseline before
running it again.

Live evaluations make real API requests and may
incur provider charges. They are intentionally
excluded from the normal GitHub Actions CI pipeline.

Detailed evaluation methodology, measured results
and limitations are documented in
[AI Evaluation](ai-evaluation.md).

## 9. Troubleshooting

| Problem | Possible cause | Recommended solution |
|---|---|---|
| Docker containers fail to start | Docker is not running or ports are occupied | Start Docker and inspect container logs |
| Backend readiness check fails | Database is unavailable | Check database health and configuration |
| AI endpoint returns HTTP 503 | Missing AI configuration or unavailable database | Verify backend configuration and database availability |
| AI endpoint returns HTTP 502 | AI provider or agent execution failure | Inspect backend logs and provider availability |
| AI endpoint returns HTTP 422 | Invalid request body | Verify that the message is non-empty and valid |
| AI endpoint returns HTTP 429 | Concurrent AI request limit reached | Wait for the active request to finish |
| Retrieval returns no relevant documents | Missing embeddings or insufficient evidence | Verify knowledge ingestion and retrieval configuration |
| Vector integration test is skipped | Test database URL is missing | Configure `TEST_VECTOR_DATABASE_URL` |
| AI request times out | Slow model or tool execution | Inspect backend logs and timeout settings |

Inspect container status:

```bash
docker compose ps
```

Inspect backend logs:

```bash
docker compose logs backend --tail=100
```

Inspect database logs:

```bash
docker compose logs db --tail=100
```

Rebuild and restart the application:

```bash
docker compose up -d --build --wait
```

After changing backend environment variables,
recreate the backend container:

```bash
docker compose up -d --force-recreate backend
```

Avoid deleting database volumes unless the stored
data is backed up and a complete reset is intended.

## 10. Security and operational limitations

### Credential management

- Store real OpenAI API credentials only in the
  backend environment configuration.
- Never commit real `.env` files.
- Never expose API keys through frontend code.
- Never expose API keys through `VITE_` variables.
- Exclude credentials from Docker build contexts.
- Do not print API keys in application or CI logs.

### AI application safeguards

StudyMatch implements:

- Validated AI request schemas.
- Read-only agent tools.
- Tool argument validation.
- Bounded tool execution.
- Source citation validation.
- Request timeouts.
- Bounded concurrent AI requests.
- Controlled API error responses.

These safeguards do not guarantee complete
protection against prompt injection or other
adversarial inputs.

### Deployment limitations

StudyMatch is a local portfolio MVP, not a
production-ready public AI service.

Public deployment would require additional measures,
including:

- Authentication and authorization.
- HTTPS.
- Per-user rate limiting.
- API spending and usage controls.
- Production monitoring.
- Secure secret management.
- Comprehensive security testing.

### AI limitations

- Responses depend on available program data
  and retrieved knowledge.
- AI-generated information may be incomplete
  or factually incorrect.
- Citation identifier validity does not guarantee
  factual support.
- University admission requirements may change.
- Conversation history is not persisted.
- Questions are processed independently.
- Token consumption and API costs have not
  been systematically measured.

Users should always verify admission information against official university sources.

## Related documentation

- [Project README](../README.md)
- [General deployment](deployment.md)
- [AI architecture](ai-architecture.md)
- [Testing and CI](testing.md)
- [AI evaluation](ai-evaluation.md)
