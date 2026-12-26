# StudyMatch AI Architecture

## 1. Overview

StudyMatch AI Assistant extends the existing StudyMatch application with large language model integration, Retrieval-Augmented Generation (RAG), and an AI agent capable of structured tool calling.

The assistant helps prospective students discover, understand, and compare Computer Science-related master's programs at TU9 universities.

The implemented MVP scope is limited to the existing StudyMatch dataset of 18 programs across nine universities.

## 2. Objectives

- Enable natural-language program search.
- Support program comparison through structured tools.
- Provide knowledge-based question answering using RAG.
- Implement multi-step tool calling.
- Generate grounded answers with source references.
- Integrate AI functionality into the existing frontend and backend.

## 3. Scope

### In Scope

- LLM integration
- Document preparation and chunking
- Text embeddings
- PostgreSQL vector storage
- Semantic retrieval
- RAG-based question answering
- Native LLM tool calling
- REST API integration
- AI chat interface
- Automated testing and evaluation

### Out of Scope

- Real-time web browsing
- Automatic university applications
- Admission probability prediction
- Persistent conversation history
- Multi-agent orchestration
- Model training and fine-tuning
- Autonomous web scraping

## 4. Supported Use Cases

| Use Case | Mechanism |
|---|---|
| Natural-language program search | Structured database tools |
| Program comparison | Structured database tools |
| Knowledge-based questions | RAG |
| Multi-step questions | Agent with structured tools and RAG |
| Unsupported questions | Insufficient-information response |

## 5. Technology Stack

- Python
- FastAPI
- OpenAI Python SDK
- OpenAI Responses API
- OpenAI Embeddings API
- PostgreSQL 17
- pgvector
- SQLAlchemy
- React and TypeScript
- Pytest, Vitest and Playwright
- Docker Compose
- GitHub Actions

The recorded generation configuration uses `gpt-6.1-terra` and the embedding model `text-embedding-3-small` (1,536 dimensions). Generation is configurable through `OPENAI_MODEL`; these are recorded configuration identifiers, not a guarantee of provider availability.

## 6. System Architecture

The AI functionality is implemented in `src/studymatch/ai/` within the existing StudyMatch backend. The frontend calls the FastAPI route rather than the external provider. Standalone semantic retrieval and RAG CLI scripts reuse the same data and services.

```mermaid
flowchart TD
    UI[React AI Assistant] --> API[FastAPI AI Endpoint]
    API --> Agent[Agent Orchestrator]

    Agent <--> LLM[External LLM API]
    Agent --> Tools[Structured Tools]
    Agent --> RAG[RAG Retrieval Tool]

    Tools --> Query[Existing Query Logic]
    RAG --> Embeddings[Embedding API]
    RAG --> VectorStore[Vector Store]

    Query --> DB[(PostgreSQL)]
    VectorStore --> DB
```

## 7. Agent Tools

The AI agent has access to four predefined read-only tools:

| Tool | Responsibility |
|---|---|
| search_programs | Search and filter programs |
| get_program_details | Retrieve program details |
| compare_programs | Compare selected programs |
| retrieve_knowledge | Retrieve relevant document chunks |

Tool arguments are validated using Pydantic before Python executes an allowlisted tool. The agent does not expose arbitrary SQL or database-write tools. Structured queries use application-controlled query logic. Tool output and source metadata are returned to the model and accumulated for citation validation. The model may request another tool until the configured limit; parallel tool calls are rejected. Refusal responses do not need citations.

## 8. RAG Architecture

### Document Ingestion

1. Collect relevant official university information.
2. Clean and normalize documents.
3. Attach document metadata and source URLs.
4. Split documents into smaller chunks.
5. Generate text embeddings.
6. Store embeddings and metadata in PostgreSQL.

The version-controlled source file is `data/knowledge/documents.json`. The recorded ingestion produced 97 chunks from 90 documents covering 18 programs across nine universities. The generated `chunks.jsonl` is ignored by Git. Embeddings and metadata are stored transactionally in `knowledge_chunks`, associated with program IDs. Fresh database initialization creates schema, not vectors; ingestion is run separately. See [AI Deployment](ai-deployment.md) for commands.

### Question Answering

1. Receive a user question.
2. Generate a query embedding.
3. Retrieve ranked document chunks, optionally filtering by program ID; apply the minimum similarity threshold.
4. Assemble bounded evidence with source identifiers and present it to the LLM separately from developer-controlled instructions.
5. Generate an answer or insufficient-evidence response.
6. Validate reference identifiers against the available source map; attach original source metadata.

The agent may invoke retrieval as one of its tools rather than always using the standalone RAG flow. Citations link to stored source URLs; identifier validation does not establish claim-level factual accuracy.

### Recorded MVP configuration

- Chunk size: 500 tokens
- Chunk overlap: 50 tokens
- Embedding model: text-embedding-3-small
- Embedding dimensions: 1536
- Similarity metric: cosine similarity
- Top-K retrieval: 5
- Minimum similarity: 0.30
- Maximum question length: 2,000 characters
- Maximum serialized RAG input: 32,000 characters
- Maximum agent tool calls: 5
- Maximum logical LLM steps: 6, including the final response; API transport retries may add requests
- Parallel tool calls: rejected

The chunking, retrieval and generation parameters are development settings, not accuracy guarantees. See [AI Evaluation](ai-evaluation.md) for observed performance.

## 9. API Design

Endpoint: `POST /api/v1/ai/chat`

The Pydantic request accepts only a string field, `message`. After trimming whitespace the message must contain 1–2,000 characters; extra fields are forbidden.

```json
{"message":"Compare TUM and RWTH Informatics."}
```

| Response field | Purpose |
|---|---|
| `status` | `answered` or `insufficient_evidence` |
| `answer` | Markdown-capable answer, abstention or refusal |
| `sources` | Validated reference IDs, links and metadata |
| `tools_used` | Successful tool names |
| `tool_trace` | Tool execution attempts and success flags |

The synchronous route uses dependency injection and independent request-scoped state. At most two active AI executions are permitted per backend process; this is not per-user rate limiting.

| HTTP status | Meaning |
|---|---|
| 200 | Answer, insufficient evidence or supported refusal |
| 422 | Invalid body |
| 429 | AI execution capacity exceeded |
| 502 | AI provider or agent execution failure |
| 503 | Missing AI configuration or database unavailable |
| 500 | Unexpected internal error |

The React AI Assistant at `/ai-assistant` renders Markdown safely without raw HTML or model-generated clickable links/images. Source links are displayed separately from backend metadata, with HTTP/HTTPS validation; tool traces can be expanded. Questions are independent, with temporary local conversation display, input validation and a 180-second browser timeout. New chat only clears frontend state.

## 10. Reliability and Security

- Store API credentials in environment variables.
- Never expose API keys to the frontend.
- Validate user input and tool arguments.
- Restrict tools to read-only operations.
- Limit agent execution rounds.
- Configure API timeouts and error handling.
- Treat retrieved content as untrusted data.
- Avoid unsupported factual claims.
- Use source references resolved from available stored metadata; validate identifiers, not every factual claim.
- Return an explicit response when information is unavailable.
- Preserve existing application functionality when AI services are unavailable.
- Never submit private application documents or credentials to the assistant; questions and relevant evidence are sent to the configured external provider.
- No production authentication, distributed rate limiting, spending limits or comprehensive adversarial defense is claimed.

## 11. Testing Strategy

- Unit tests for chunking and document preparation
- Unit tests for tool execution
- Integration tests for vector retrieval
- Agent orchestration tests with mocked LLM responses
- AI endpoint tests
- Frontend chat tests
- Manual evaluation using representative questions
- Existing invalid-tool, citation validation and read-only refusal checks; dedicated adversarial prompt-injection coverage remains future work.

Automated CI tests use mocked provider calls or synthetic vectors and do not require a real OpenAI API key. Live retrieval and agent evaluation are separate manual operations.

The Stage 9 measured baseline comprises 15 retrieval questions (100% Hit Rate@5, 98.33% Recall@5, MRR@5 0.95) and five agent cases (5/5 automatic checks; AI-assisted citation accuracy 83.33%). A factual admission-threshold error was identified, so passing automatic checks does not establish factual correctness. No controlled improvement or independent holdout result is claimed. See [AI Evaluation](ai-evaluation.md) for full measurements.

## 12. Success Criteria

The following are MVP acceptance criteria, not universal accuracy guarantees:

- Users can search for programs using natural language.
- Users can compare programs through the AI assistant.
- The system can retrieve relevant university information using RAG.
- The agent can execute multiple tools within a bounded workflow.
- Answers include relevant source references.
- Insufficient-evidence and refusal behavior is supported and evaluated on representative cases; unobserved factual errors remain possible.
- AI functionality is integrated into the React frontend.
- Automated tests pass.
- Docker deployment and GitHub Actions remain functional.
- The AI architecture and setup instructions are documented.

The AI integration and local evaluation baseline are implemented. Stage 10 adds deployment and CI safeguards; the updated remote workflow must still pass before final delivery.

## 13. Related documentation

- [System architecture](architecture.md)
- [AI deployment and operation](ai-deployment.md)
- [AI evaluation](ai-evaluation.md)
- [Testing and CI](testing.md)
