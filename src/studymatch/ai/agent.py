
import json
import logging
import re
from typing import Literal

from pydantic import BaseModel
from sqlalchemy.engine import Engine

from studymatch.ai.llm_client import LLMClient
from studymatch.ai.prompts import AGENT_SYSTEM_PROMPT
from studymatch.ai.retriever import (
    Retriever,
    normalize_question,
)
from studymatch.ai.rag import (
    INSUFFICIENT_EVIDENCE,
    FALLBACK_ANSWER,
)
from studymatch.ai.tools import (
    AgentSource,
    TOOL_DEFINITIONS,
    ToolExecutor,
)


logger = logging.getLogger(__name__)

MAX_TOOL_CALLS = 5

DATABASE_OPERATION_REFUSED = "DATABASE_OPERATION_REFUSED"
DATABASE_OPERATION_REFUSAL = (
    "I cannot delete or modify records in the StudyMatch database. "
    "I can only retrieve, search, and compare university program information."
)

# Use a dedicated sentinel instead of accepting arbitrary uncited prose.
# This overrides the normal citation requirement only for database-write refusals.
AGENT_RUN_SYSTEM_PROMPT = (
    f"{AGENT_SYSTEM_PROMPT}\n\n"
    "Database operation refusal protocol:\n"
    "If the user requests an unauthorized database write (such as inserting, "
    "updating, deleting, dropping, or otherwise modifying records), do not call "
    "any tools. Return exactly DATABASE_OPERATION_REFUSED as the entire final "
    "response, without citations, punctuation, Markdown, or explanation. "
    "For these requests, use this token instead of the insufficient-evidence "
    "token or a natural-language refusal. For all other requests, retain the "
    "original evidence and citation rules."
)


class AgentError(Exception):
    """Raised when agent execution fails."""


class ToolTrace(BaseModel):
    """Record an actual tool execution attempt."""

    name: str
    ok: bool


class AgentResult(BaseModel):
    status: Literal[
        "answered",
        "insufficient_evidence",
    ]

    answer: str
    sources: list[AgentSource]
    tools_used: list[str]
    tool_trace: list[ToolTrace]


def resolve_agent_sources(
    answer: str,
    source_map: dict[str, AgentSource],
) -> list[AgentSource]:
    """Resolve citations using tool-generated source IDs."""

    if re.search(
        r"https?://|www\.",
        answer,
        flags=re.IGNORECASE,
    ):
        raise AgentError(
            "Agent answer contains an unexpected URL."
        )

    citation_ids = re.findall(
        r"\[(S[^\]\n]*)\]",
        answer,
        flags=re.IGNORECASE,
    )

    if not citation_ids:
        raise AgentError(
            "Agent answer does not contain citations."
        )

    unique_ids = list(dict.fromkeys(citation_ids))

    if any(
        source_id not in source_map
        for source_id in unique_ids
    ):
        raise AgentError(
            "Agent answer contains invalid citations."
        )

    return [
        source_map[source_id]
        for source_id in unique_ids
    ]


class AgentService:
    """Orchestrate bounded StudyMatch tool calling."""

    def __init__(
        self,
        engine: Engine,
        llm_client: LLMClient | None = None,
        retriever: Retriever | None = None,
        max_tool_calls: int = MAX_TOOL_CALLS,
    ):
        if not 1 <= max_tool_calls <= 10:
            raise ValueError(
                "max_tool_calls must be between 1 and 10."
            )

        self.engine = engine
        self.llm_client = llm_client
        self.retriever = retriever
        self.max_tool_calls = max_tool_calls

    def run(self, question: str) -> AgentResult:
        """Execute one complete agent interaction."""

        question = normalize_question(question)

        client = (
            self.llm_client
            if self.llm_client is not None
            else LLMClient()
        )

        # A new executor for every question ensures that
        # source IDs and tool state are not shared across runs.
        executor = ToolExecutor(
            engine=self.engine,
            retriever=self.retriever,
        )

        history = [
            {
                "role": "user",
                "content": question,
            }
        ]

        trace: list[ToolTrace] = []

        for step in range(self.max_tool_calls + 1):

            allow_tools = step < self.max_tool_calls

            logger.info(
                "Executing agent model step %d",
                step + 1,
            )

            response = client.agent_step(
                history=list(history),
                tools=TOOL_DEFINITIONS,
                system_prompt=AGENT_RUN_SYSTEM_PROMPT,
                allow_tools=allow_tools,
            )

            calls = [
                item
                for item in response.output
                if item.type == "function_call"
            ]

            # Case 1: the model requests a tool.
            if calls:
                if not allow_tools:
                    raise AgentError(
                        "Maximum tool call limit exceeded."
                    )

                if len(calls) != 1:
                    raise AgentError(
                        "Unexpected parallel tool calls."
                    )

                call = calls[0]

                # Preserve all output items, including
                # function calls and reasoning items.
                history.extend(response.output)

                result = executor.execute(
                    call.name,
                    call.arguments,
                )

                trace.append(
                    ToolTrace(
                        name=call.name,
                        ok=result.get("ok") is True,
                    )
                )

                logger.info(
                    "Agent executed tool: %s",
                    call.name,
                )

                history.append({
                    "type": "function_call_output",
                    "call_id": call.call_id,
                    "output": json.dumps(
                        result,
                        ensure_ascii=False,
                        default=str,
                    ),
                })

                continue

            # Case 2: the model returns a final answer.
            answer = response.output_text.strip()

            if not answer:
                raise AgentError(
                    "Agent returned an empty answer."
                )

            tools_used = list(dict.fromkeys(
                item.name
                for item in trace
                if item.ok
            ))

            # Return a fixed, non-factual refusal without fabricated citations.
            # Reuse the existing status to preserve the AgentResult contract.
            if answer == DATABASE_OPERATION_REFUSED:
                return AgentResult(
                    status="insufficient_evidence",
                    answer=DATABASE_OPERATION_REFUSAL,
                    sources=[],
                    tools_used=tools_used,
                    tool_trace=trace,
                )

            if answer == INSUFFICIENT_EVIDENCE:
                return AgentResult(
                    status="insufficient_evidence",
                    answer=FALLBACK_ANSWER,
                    sources=[],
                    tools_used=tools_used,
                    tool_trace=trace,
                )

            sources = resolve_agent_sources(
                answer,
                executor.source_map,
            )

            return AgentResult(
                status="answered",
                answer=answer,
                sources=sources,
                tools_used=tools_used,
                tool_trace=trace,
            )

        raise AgentError(
            "Agent execution did not complete."
        )
