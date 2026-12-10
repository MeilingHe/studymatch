import pytest
from pydantic import ValidationError

from studymatch.core.config import Settings


@pytest.fixture(autouse=True)
def clean_settings_environment(monkeypatch):
    for name in (
        "APP_NAME",
        "APP_ENV",
        "DATABASE_URL",
        "LOG_LEVEL",
        "CORS_ORIGINS",
    ):
        monkeypatch.delenv(name, raising=False)


def test_default_settings():
    settings = Settings(
        _env_file=None,
        database_url="sqlite:///:memory:",
    )

    assert settings.app_name == "StudyMatch"
    assert settings.app_env == "development"
    assert settings.log_level == "INFO"


def test_environment_variable_override(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")

    settings = Settings(
        _env_file=None,
        database_url="sqlite:///:memory:",
    )

    assert settings.log_level == "DEBUG"


def test_invalid_log_level():
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            database_url="sqlite:///:memory:",
            log_level="INVALID",
        )


def test_invalid_app_environment():
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            database_url="sqlite:///:memory:",
            app_env="invalid",
        )