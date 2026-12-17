
import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv


class AIConfigurationError(Exception):
    """Raised when AI configuration is missing or invalid."""


@dataclass(frozen=True)
class AIConfig:
    api_key: str = field(repr=False)
    model: str
    timeout: float
    max_retries: int
    max_output_tokens: int


def get_ai_config() -> AIConfig:
    """Load and validate AI configuration."""

    env_path = Path(__file__).resolve().parents[1] / ".env"
    load_dotenv(env_path, override=False)

    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    model = os.getenv("OPENAI_MODEL", "gpt-6.1-terra").strip()

    if not api_key:
        raise AIConfigurationError(
            "OPENAI_API_KEY is not configured."
        )

    if not model:
        raise AIConfigurationError(
            "OPENAI_MODEL must not be empty."
        )

    try:
        timeout = float(os.getenv("OPENAI_TIMEOUT", "30"))
        max_retries = int(os.getenv("OPENAI_MAX_RETRIES", "2"))
        max_output_tokens = int(
            os.getenv("OPENAI_MAX_OUTPUT_TOKENS", "1024")
        )
    except ValueError as exc:
        raise AIConfigurationError(
            "Invalid numeric AI configuration."
        ) from exc

    if not 0 < timeout <= 120:
        raise AIConfigurationError(
            "OPENAI_TIMEOUT must be between 0 and 120."
        )

    if not 0 <= max_retries <= 5:
        raise AIConfigurationError(
            "OPENAI_MAX_RETRIES must be between 0 and 5."
        )

    if max_output_tokens <= 0:
        raise AIConfigurationError(
            "OPENAI_MAX_OUTPUT_TOKENS must be positive."
        )

    return AIConfig(
        api_key=api_key,
        model=model,
        timeout=timeout,
        max_retries=max_retries,
        max_output_tokens=max_output_tokens,
    )
