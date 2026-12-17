
import pytest

from studymatch.ai.config import (
    AIConfigurationError,
    get_ai_config,
)


@pytest.fixture(autouse=True)
def isolate_environment(monkeypatch):
    """Prevent tests from reading the real .env file."""

    monkeypatch.setattr(
        "studymatch.ai.config.load_dotenv",
        lambda *args, **kwargs: None,
    )

    variables = [
        "OPENAI_API_KEY",
        "OPENAI_MODEL",
        "OPENAI_TIMEOUT",
        "OPENAI_MAX_RETRIES",
        "OPENAI_MAX_OUTPUT_TOKENS",
    ]

    for variable in variables:
        monkeypatch.delenv(variable, raising=False)


def test_load_valid_configuration(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("OPENAI_MODEL", "gpt-6.1-terra")
    monkeypatch.setenv("OPENAI_TIMEOUT", "20")
    monkeypatch.setenv("OPENAI_MAX_RETRIES", "1")
    monkeypatch.setenv("OPENAI_MAX_OUTPUT_TOKENS", "500")

    config = get_ai_config()

    assert config.api_key == "test-key"
    assert config.model == "gpt-6.1-terra"
    assert config.timeout == 20
    assert config.max_retries == 1
    assert config.max_output_tokens == 500


def test_default_configuration(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")

    config = get_ai_config()

    assert config.model == "gpt-6.1-terra"
    assert config.timeout == 30
    assert config.max_retries == 2
    assert config.max_output_tokens == 1024


def test_missing_api_key():
    with pytest.raises(
        AIConfigurationError,
        match="OPENAI_API_KEY",
    ):
        get_ai_config()


@pytest.mark.parametrize(
    ("variable", "value"),
    [
        ("OPENAI_TIMEOUT", "-1"),
        ("OPENAI_TIMEOUT", "abc"),
        ("OPENAI_MAX_RETRIES", "-1"),
        ("OPENAI_MAX_RETRIES", "6"),
        ("OPENAI_MAX_OUTPUT_TOKENS", "0"),
        ("OPENAI_MODEL", ""),
    ],
)
def test_invalid_configuration(monkeypatch, variable, value):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv(variable, value)

    with pytest.raises(AIConfigurationError):
        get_ai_config()


def test_api_key_not_exposed_in_repr(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "private-test-key")

    config = get_ai_config()

    assert "private-test-key" not in repr(config)
