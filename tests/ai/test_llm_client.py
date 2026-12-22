import json
from unittest.mock import Mock

import httpx
import pytest

from openai import (
    APIConnectionError,
    APITimeoutError,
    AuthenticationError,
    RateLimitError,
)

from studymatch.ai.config import AIConfig
from studymatch.ai.llm_client import LLMClient, LLMError
from studymatch.ai.prompts import SYSTEM_PROMPT


@pytest.fixture
def config():
    return AIConfig(
        api_key="test-key",
        model="gpt-6.1-terra",
        timeout=30,
        max_retries=2,
        max_output_tokens=1024,
    )


@pytest.fixture
def mock_client():
    return Mock()


@pytest.fixture
def llm_client(config, mock_client):
    return LLMClient(
        config=config,
        client=mock_client,
    )


def test_generate_success(llm_client, mock_client):
    mock_client.responses.create.return_value = Mock(
        status="completed",
        output_text="Hello from StudyMatch.",
    )

    answer = llm_client.generate("Say hello.")

    assert answer == "Hello from StudyMatch."

    mock_client.responses.create.assert_called_once_with(
        model="gpt-6.1-terra",
        instructions=SYSTEM_PROMPT,
        input="Say hello.",
        max_output_tokens=1024,
        store=False,
    )


@pytest.mark.parametrize("message", ["", " ", "\n"])
def test_empty_message(llm_client, mock_client, message):
    with pytest.raises(ValueError):
        llm_client.generate(message)

    mock_client.responses.create.assert_not_called()


def test_message_too_long(llm_client, mock_client):
    with pytest.raises(ValueError):
        llm_client.generate("a" * 2001)

    mock_client.responses.create.assert_not_called()


def test_empty_response(llm_client, mock_client):
    mock_client.responses.create.return_value = Mock(
        status="completed",
        output_text="",
    )

    with pytest.raises(LLMError, match="empty response"):
        llm_client.generate("Hello")


def test_incomplete_response(llm_client, mock_client):
    mock_client.responses.create.return_value = Mock(
        status="incomplete",
        output_text="Partial answer",
    )

    with pytest.raises(LLMError, match="not completed"):
        llm_client.generate("Hello")


def test_connection_error(llm_client, mock_client):
    request = httpx.Request(
        "POST",
        "https://api.openai.com/v1/responses",
    )

    mock_client.responses.create.side_effect = (
        APIConnectionError(request=request)
    )

    with pytest.raises(LLMError, match="Failed to connect"):
        llm_client.generate("Hello")


def test_timeout_error(llm_client, mock_client):
    request = httpx.Request(
        "POST",
        "https://api.openai.com/v1/responses",
    )

    mock_client.responses.create.side_effect = (
        APITimeoutError(request=request)
    )

    with pytest.raises(LLMError, match="timed out"):
        llm_client.generate("Hello")


@pytest.mark.parametrize(
    ("error_class", "status_code", "expected_message"),
    [
        (AuthenticationError, 401, "authentication failed"),
        (RateLimitError, 429, "rate limit or quota"),
    ],
)
def test_api_status_error(
    llm_client,
    mock_client,
    error_class,
    status_code,
    expected_message,
):
    request = httpx.Request(
        "POST",
        "https://api.openai.com/v1/responses",
    )

    response = httpx.Response(
        status_code=status_code,
        request=request,
    )

    mock_client.responses.create.side_effect = error_class(
        "Test API error",
        response=response,
        body=None,
    )

    with pytest.raises(LLMError, match=expected_message):
        llm_client.generate("Hello")

def test_generate_with_retrieved_context(
    llm_client,
    mock_client,
):
    mock_client.responses.create.return_value = Mock(
        status="completed",
        output_text="Grounded answer [S1].",
    )

    context = [
        {
            "source_id": "S1",
            "text": "a" * 2500,
        }
    ]

    answer = llm_client.generate(
        "What are the requirements?",
        system_prompt="Use the provided evidence.",
        context=context,
    )

    assert answer == "Grounded answer [S1]."

    kwargs = mock_client.responses.create.call_args.kwargs
    payload = json.loads(kwargs["input"])

    assert payload["question"] == "What are the requirements?"
    assert payload["sources"] == context
    assert kwargs["instructions"] == "Use the provided evidence."


def test_agent_step(llm_client, mock_client):
    mock_response = Mock(
        status="completed",
        output=[],
        output_text="Test response",
    )

    mock_client.responses.create.return_value = (
        mock_response
    )

    result = llm_client.agent_step(
        history=[
            {"role": "user", "content": "Test"}
        ],
        tools=[],
        system_prompt="Test agent instructions.",
        allow_tools=False,
    )

    assert result is mock_response

    kwargs = (
        mock_client.responses.create
        .call_args.kwargs
    )

    assert kwargs["tool_choice"] == "none"
    assert kwargs["parallel_tool_calls"] is False
    assert kwargs["store"] is False

    assert kwargs["include"] == [
        "reasoning.encrypted_content"
    ]
