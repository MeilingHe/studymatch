from unittest.mock import Mock

import pytest
import requests

from studymatch.pipeline.fetch import fetch


def test_fetch_returns_html(monkeypatch):
    mock_response = Mock()
    mock_response.text = "<html>Test</html>"
    mock_response.raise_for_status.return_value = None

    def mock_get(*args, **kwargs):
        return mock_response

    monkeypatch.setattr(
        "studymatch.pipeline.fetch.requests.get",
        mock_get,
    )

    result = fetch("https://example.com")

    assert result == "<html>Test</html>"


def test_fetch_raises_for_http_error(monkeypatch):
    mock_response = Mock()
    mock_response.raise_for_status.side_effect = (
        requests.HTTPError("404 Not Found")
    )

    def mock_get(*args, **kwargs):
        return mock_response

    monkeypatch.setattr(
        "studymatch.pipeline.fetch.requests.get",
        mock_get,
    )

    with pytest.raises(requests.HTTPError):
        fetch("https://example.com")

def test_fetch_uses_timeout_and_user_agent(monkeypatch):
    mock_response = Mock()
    mock_response.text = "ok"
    mock_response.raise_for_status.return_value = None

    mock_get = Mock(return_value=mock_response)

    monkeypatch.setattr(
        "studymatch.pipeline.fetch.requests.get",
        mock_get,
    )

    fetch("https://example.com")

    mock_get.assert_called_once()

    _, kwargs = mock_get.call_args

    assert kwargs["timeout"] == 10
    assert "User-Agent" in kwargs["headers"]