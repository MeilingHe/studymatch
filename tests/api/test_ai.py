
from threading import BoundedSemaphore
from unittest.mock import Mock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from studymatch.ai.agent import (
    AgentService,
    AgentResult,
    AgentError,
)
from studymatch.ai.config import AIConfigurationError
from studymatch.ai.embeddings import EmbeddingError
from studymatch.ai.llm_client import LLMError
from studymatch.api import ai as ai_api
from studymatch.api.ai import router, get_agent_service


AI_ENDPOINT = "/api/v1/ai/chat"


@pytest.fixture
def mock_agent():
    """Provide an agent without real OpenAI or database requests."""

    agent = Mock(spec=AgentService)

    agent.run.return_value = AgentResult.model_validate({
        "status": "answered",
        "answer": "An English-taught program is available [S1].",
        "sources": [
            {
                "source_id": "S1",
                "program_id": 1,
                "university": "Technical University of Munich",
                "program_name": "Informatics",
                "title": "Official program information",
                "source_url": "https://example.com/program",
                "last_checked": "2026-12-01",
                "chunk_id": None,
                "similarity": None,
            }
        ],
        "tools_used": ["search_programs"],
        "tool_trace": [
            {
                "name": "search_programs",
                "ok": True,
            }
        ],
    })

    return agent


@pytest.fixture
def agent_slots(monkeypatch):
    """Provide independent concurrency slots for each test."""

    slots = BoundedSemaphore(
        ai_api.MAX_CONCURRENT_AI_REQUESTS
    )

    monkeypatch.setattr(
        ai_api,
        "_agent_slots",
        slots,
    )

    return slots


@pytest.fixture
def client(mock_agent, agent_slots):
    """Create an isolated FastAPI application for API tests."""

    app = FastAPI()

    app.include_router(
        router,
        prefix="/api/v1",
    )

    app.dependency_overrides[get_agent_service] = (
        lambda: mock_agent
    )

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        app.dependency_overrides.clear()


def test_chat_success(client, mock_agent):
    """A valid request returns a complete structured answer."""

    question = "Find English-taught programs."

    response = client.post(
        AI_ENDPOINT,
        json={"message": question},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "answered"
    assert "[S1]" in data["answer"]

    assert len(data["sources"]) == 1
    assert data["sources"][0]["source_id"] == "S1"
    assert data["sources"][0]["program_id"] == 1

    assert data["sources"][0]["source_url"] == (
        "https://example.com/program"
    )

    assert data["tools_used"] == ["search_programs"]

    assert data["tool_trace"] == [
        {
            "name": "search_programs",
            "ok": True,
        }
    ]

    mock_agent.run.assert_called_once_with(question)


def test_chat_strips_whitespace(client, mock_agent):
    """Leading and trailing whitespace is removed."""

    response = client.post(
        AI_ENDPOINT,
        json={
            "message": "   Find TUM programs.   "
        },
    )

    assert response.status_code == 200

    mock_agent.run.assert_called_once_with(
        "Find TUM programs."
    )


@pytest.mark.parametrize(
    "payload",
    [
        {"message": ""},
        {"message": "   "},
        {"message": 123},
        {"message": None},
        {"question": "Find programs."},
        {},
        {"message": "a" * 2001},
        {
            "message": "Find programs.",
            "model": "another-model",
        },
    ],
    ids=[
        "empty-message",
        "whitespace-only",
        "integer-message",
        "null-message",
        "incorrect-field",
        "missing-message",
        "message-too-long",
        "unexpected-field",
    ],
)
def test_chat_validation_error(
    client,
    mock_agent,
    payload,
):
    """Invalid requests return 422 without executing the agent."""

    response = client.post(
        AI_ENDPOINT,
        json=payload,
    )

    assert response.status_code == 422

    assert "detail" in response.json()

    mock_agent.run.assert_not_called()


@pytest.mark.parametrize(
    "exception, expected_status, expected_detail",
    [
        (
            AIConfigurationError("internal configuration error"),
            503,
            "The AI service is not configured.",
        ),
        (
            OperationalError(
                None,
                None,
                Exception("internal database error"),
            ),
            503,
            "The database is temporarily unavailable.",
        ),
        (
            LLMError("internal LLM error"),
            502,
            "The AI provider could not complete the request.",
        ),
        (
            EmbeddingError("internal embedding error"),
            502,
            "The AI provider could not complete the request.",
        ),
        (
            AgentError("internal agent error"),
            502,
            "The AI agent could not complete the request.",
        ),
        (
            RuntimeError("internal unexpected error"),
            500,
            "An unexpected internal error occurred.",
        ),
    ],
    ids=[
        "configuration-error",
        "database-error",
        "llm-error",
        "embedding-error",
        "agent-error",
        "unexpected-error",
    ],
)
def test_chat_error_handling(
    client,
    mock_agent,
    agent_slots,
    exception,
    expected_status,
    expected_detail,
):
    """Internal exceptions are converted to safe HTTP errors."""

    mock_agent.run.side_effect = exception

    response = client.post(
        AI_ENDPOINT,
        json={"message": "Find programs."},
    )

    assert response.status_code == expected_status

    assert response.json() == {
        "detail": expected_detail
    }

    assert str(exception) not in response.json()["detail"]

    mock_agent.run.assert_called_once()

    # Verify that execution slots are released after an error.
    acquired = 0

    try:
        for _ in range(ai_api.MAX_CONCURRENT_AI_REQUESTS):
            assert agent_slots.acquire(blocking=False)
            acquired += 1

    finally:
        for _ in range(acquired):
            agent_slots.release()


def test_chat_concurrency_limit(
    client,
    mock_agent,
    agent_slots,
):
    """Return HTTP 429 when all execution slots are occupied."""

    acquired = 0

    try:
        for _ in range(ai_api.MAX_CONCURRENT_AI_REQUESTS):
            assert agent_slots.acquire(blocking=False)
            acquired += 1

        response = client.post(
            AI_ENDPOINT,
            json={"message": "Find programs."},
        )

        assert response.status_code == 429

        assert response.json() == {
            "detail": (
                "The AI service is busy. "
                "Please try again later."
            )
        }

        mock_agent.run.assert_not_called()

    finally:
        for _ in range(acquired):
            agent_slots.release()


def test_ai_router_registered():
    """Verify AI router registration in the real application."""

    from studymatch.main import app

    schema = app.openapi()

    assert AI_ENDPOINT in schema["paths"]
    assert "post" in schema["paths"][AI_ENDPOINT]

    assert "/api/v1/api/v1/ai/chat" not in schema["paths"]
