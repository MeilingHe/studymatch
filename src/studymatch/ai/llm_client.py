
import logging

import json

from openai import (
    OpenAI,
    APIError,
    APIConnectionError,
    APITimeoutError,
    AuthenticationError,
    RateLimitError,
)

from studymatch.ai.config import AIConfig, get_ai_config
from studymatch.ai.prompts import SYSTEM_PROMPT


logger = logging.getLogger(__name__)


class LLMError(Exception):
    """Raised when an LLM request fails."""


class LLMClient:
    """Client for communicating with the OpenAI Responses API."""

    def __init__(
        self,
        config: AIConfig | None = None,
        client: OpenAI | None = None,
    ):
        self.config = config if config is not None else get_ai_config()

        self.client = client if client is not None else OpenAI(
            api_key=self.config.api_key,
            timeout=self.config.timeout,
            max_retries=self.config.max_retries,
        )

    def generate(
            self,
            message: str,
            system_prompt: str = SYSTEM_PROMPT,
            *,
            context: list[dict] | None = None,
    ) -> str:
        """Generate a text response for a user message."""

        message = message.strip()

        if not message:
            raise ValueError("Message must not be empty.")

        if len(message) > 2000:
            raise ValueError("Message exceeds the maximum length.")

        if context is None:
            input_text = message
        else:
            input_text = json.dumps(
                {
                    "question": message,
                    "sources": context,
                },
                ensure_ascii=False,
            )

            if len(input_text) > 32000:
                raise ValueError("Combined RAG input is too large.")

        try:
            logger.info(
                "Sending LLM request using model=%s",
                self.config.model,
            )

            response = self.client.responses.create(
                model=self.config.model,
                instructions=system_prompt,
                input=input_text,
                max_output_tokens=self.config.max_output_tokens,
                store=False,
            )

        except AuthenticationError as exc:
            logger.error("LLM authentication failed.")
            raise LLMError(
                "LLM authentication failed."
            ) from exc

        except RateLimitError as exc:
            logger.warning("LLM rate limit or quota exceeded.")
            raise LLMError(
                "LLM rate limit or quota exceeded."
            ) from exc

        except APITimeoutError as exc:
            logger.warning("LLM request timed out.")
            raise LLMError(
                "LLM request timed out."
            ) from exc

        except APIConnectionError as exc:
            logger.error("Failed to connect to the LLM API.")
            raise LLMError(
                "Failed to connect to the LLM API."
            ) from exc

        except APIError as exc:
            logger.error("An LLM API error occurred.")
            raise LLMError(
                "An LLM API error occurred."
            ) from exc

        if response.status != "completed":
            raise LLMError("LLM response was not completed.")

        answer = response.output_text.strip()

        if not answer:
            raise LLMError("The LLM returned an empty response.")

        logger.info("LLM request completed successfully.")

        return answer


    def agent_step(
        self,
        history: list,
        tools: list[dict],
        system_prompt: str,
        *,
        allow_tools: bool = True,
    ):
        """Request one step of an agent interaction."""

        try:
            response = self.client.responses.create(
                model=self.config.model,
                instructions=system_prompt,
                input=history,
                tools=tools,
                tool_choice=(
                    "auto" if allow_tools else "none"
                ),
                parallel_tool_calls=False,
                max_output_tokens=(
                    self.config.max_output_tokens
                ),
                store=False,
                include=["reasoning.encrypted_content"],
            )

        except APIError as exc:
            logger.error("Agent model request failed.")

            raise LLMError(
                "Agent model request failed."
            ) from exc

        if response.status != "completed":
            raise LLMError(
                "Agent model response was not completed."
            )

        return response
