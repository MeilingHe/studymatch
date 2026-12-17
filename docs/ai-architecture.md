# StudyMatch AI Architecture

## 1. Overview

StudyMatch AI Assistant extends the existing StudyMatch application with large language model integration, Retrieval-Augmented Generation (RAG), and an AI agent capable of structured tool calling.

The assistant helps prospective students discover, understand, and compare Computer Science-related master's programs at TU9 universities.

The initial scope is limited to the existing StudyMatch dataset of 18 programs across nine universities.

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

Exact model identifiers and dependency versions will be verified during implementation.

## 6. System Architecture

The AI functionality will be implemented as an independent module within the existing StudyMatch backend.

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

The AI agent will have access to four predefined read-only tools:

| Tool | Responsibility |
|---|---|
| search_programs | Search and filter programs |
| get_program_details | Retrieve program details |
| compare_programs | Compare selected programs |
| retrieve_knowledge | Retrieve relevant document chunks |

All tool arguments must be validated before execution.

The agent must not execute arbitrary SQL or modify database records.

## 8. RAG Architecture

### Document Ingestion

1. Collect relevant official university information.
2. Clean and normalize documents.
3. Attach document metadata and source URLs.
4. Split documents into smaller chunks.
5. Generate text embeddings.
6. Store embeddings and metadata in PostgreSQL.

### Question Answering

1. Receive a user question.
2. Generate a query embedding.
3. Retrieve relevant document chunks.
4. Provide retrieved context to the LLM.
5. Generate a grounded answer.
6. Return the answer with source references.

### Initial Configuration

- Chunk size: 500 tokens
- Chunk overlap: 50 tokens
- Embedding model: text-embedding-3-small
- Embedding dimensions: 1536
- Similarity metric: cosine similarity
- Top-K retrieval: 5
- Maximum tool-calling rounds: 5

These parameters will be evaluated and adjusted during development.

## 9. API Design

Endpoint: `POST /api/v1/ai/chat`

The request contains a natural-language user message.

The response contains:

- Generated answer
- Source references
- Executed tools

The endpoint will use Pydantic for request and response validation.

## 10. Reliability and Security

- Store API credentials in environment variables.
- Never expose API keys to the frontend.
- Validate user input and tool arguments.
- Restrict tools to read-only operations.
- Limit agent execution rounds.
- Configure API timeouts and error handling.
- Treat retrieved content as untrusted data.
- Avoid unsupported factual claims.
- Use only verified source references from the dataset.
- Return an explicit response when information is unavailable.
- Preserve existing application functionality when AI services are unavailable.

## 11. Testing Strategy

- Unit tests for chunking and document preparation
- Unit tests for tool execution
- Integration tests for vector retrieval
- Agent orchestration tests with mocked LLM responses
- AI endpoint tests
- Frontend chat tests
- Manual evaluation using representative questions
- Basic prompt injection resistance tests

Automated CI tests must not require paid API calls.

## 12. Success Criteria

Phase 5 is considered complete when:

- Users can search for programs using natural language.
- Users can compare programs through the AI assistant.
- The system can retrieve relevant university information using RAG.
- The agent can execute multiple tools within a bounded workflow.
- Answers include relevant source references.
- Missing information is handled without fabrication.
- AI functionality is integrated into the React frontend.
- Automated tests pass.
- Docker deployment and GitHub Actions remain functional.
- The AI architecture and setup instructions are documented.
