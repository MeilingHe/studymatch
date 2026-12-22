
import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from studymatch.ai.agent import (
    AgentService,
    AgentError,
)
from studymatch.ai.tools import AgentSource


def tool_response(
    name="search_programs",
    call_id="call_test_1",
    arguments="{}",
):
    return SimpleNamespace(
        output=[
            SimpleNamespace(
                type="function_call",
                name=name,
                call_id=call_id,
                arguments=arguments,
            )
        ],
        output_text="",
    )


def final_response(answer: str):
    return SimpleNamespace(
        output=[],
        output_text=answer,
    )


@pytest.fixture
def executor(monkeypatch):
    mock = Mock()

    mock.execute.return_value = {
        "ok": True,
        "programs": [
            {
                "program_id": 1,
                "source_id": "S1",
            }
        ],
    }

    mock.source_map = {
        "S1": AgentSource(
            source_id="S1",
            program_id=1,
            university="Test University",
            program_name="Computer Science",
            title="Official program information",
            source_url="https://example.com/program",
        )
    }

    monkeypatch.setattr(
        "studymatch.ai.agent.ToolExecutor",
        Mock(return_value=mock),
    )

    return mock


@pytest.fixture
def llm_client():
    return Mock()


@pytest.fixture
def agent(executor, llm_client):
    return AgentService(
        engine=Mock(),
        llm_client=llm_client,
    )


def test_single_tool_call(
    agent,
    llm_client,
    executor,
):
    arguments = json.dumps({
        "search": None,
        "university": None,
        "language": "English",
        "limit": 10,
    })

    llm_client.agent_step.side_effect = [
        tool_response(arguments=arguments),
        final_response(
            "A matching program is available [S1]."
        ),
    ]

    result = agent.run(
        "Find English-taught programs."
    )

    assert result.status == "answered"
    assert result.tools_used == ["search_programs"]

    executor.execute.assert_called_once_with(
        "search_programs",
        arguments,
    )

    assert len(result.sources) == 1
    assert llm_client.agent_step.call_count == 2


def test_tool_output_returned_to_llm(
    agent,
    llm_client,
):
    llm_client.agent_step.side_effect = [
        tool_response(call_id="call_123"),
        final_response("Program found [S1]."),
    ]

    agent.run("Find a program.")

    second_call = (
        llm_client.agent_step.call_args_list[1]
    )

    history = second_call.kwargs["history"]

    tool_output = history[-1]

    assert tool_output["type"] == (
        "function_call_output"
    )

    assert tool_output["call_id"] == "call_123"

    assert json.loads(
        tool_output["output"]
    )["ok"] is True


def test_multiple_tool_calls(
    agent,
    llm_client,
    executor,
):
    llm_client.agent_step.side_effect = [
        tool_response(
            name="search_programs",
            call_id="call_1",
        ),
        tool_response(
            name="retrieve_knowledge",
            call_id="call_2",
        ),
        final_response(
            "Retrieved program information [S1]."
        ),
    ]

    result = agent.run(
        "Find programs and explain their requirements."
    )

    assert result.status == "answered"

    assert result.tools_used == [
        "search_programs",
        "retrieve_knowledge",
    ]

    assert len(result.tool_trace) == 2
    assert executor.execute.call_count == 2
    assert llm_client.agent_step.call_count == 3


def test_insufficient_evidence(
    agent,
    llm_client,
    executor,
):
    llm_client.agent_step.return_value = (
        final_response("INSUFFICIENT_EVIDENCE")
    )

    result = agent.run("Unknown information")

    assert result.status == "insufficient_evidence"
    assert result.sources == []
    assert result.tools_used == []

    executor.execute.assert_not_called()


@pytest.mark.parametrize(
    "answer",
    [
        "An unsupported factual answer.",
        "A fabricated answer [S99].",
        "See https://fake.example.com [S1].",
        "",
    ],
)
def test_invalid_final_answer(
    agent,
    llm_client,
    answer,
):
    llm_client.agent_step.side_effect = [
        tool_response(),
        final_response(answer),
    ]

    with pytest.raises(AgentError):
        agent.run("Test question")


def test_tool_limit(
    executor,
    llm_client,
):
    agent = AgentService(
        engine=Mock(),
        llm_client=llm_client,
        max_tool_calls=1,
    )

    llm_client.agent_step.side_effect = [
        tool_response(call_id="call_1"),
        tool_response(call_id="call_2"),
    ]

    with pytest.raises(
        AgentError,
        match="Maximum tool call limit",
    ):
        agent.run("Test question")

    assert executor.execute.call_count == 1

    final_request = llm_client.agent_step.call_args

    assert final_request.kwargs["allow_tools"] is False


def test_invalid_tool_feedback(
    agent,
    llm_client,
    executor,
):
    executor.execute.return_value = {
        "ok": False,
        "error": "invalid_tool_arguments",
    }

    llm_client.agent_step.side_effect = [
        tool_response(),
        final_response("INSUFFICIENT_EVIDENCE"),
    ]

    result = agent.run("Test question")

    assert result.status == "insufficient_evidence"
    assert result.tools_used == []
    assert len(result.tool_trace) == 1
    assert result.tool_trace[0].ok is False
