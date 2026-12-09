from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from studymatch.core.exceptions import (
    database_unavailable_handler,
    unexpected_error_handler,
)


def test_unexpected_error_returns_safe_response():
    app = FastAPI(debug=False)

    app.add_exception_handler(
        Exception,
        unexpected_error_handler,
    )

    @app.get("/test")
    def failing_endpoint():
        raise RuntimeError("Sensitive internal error")

    with TestClient(
        app,
        raise_server_exceptions=False,
    ) as client:
        response = client.get("/test")

    assert response.status_code == 500

    assert response.json() == {
        "detail": "Internal server error"
    }

    assert "Sensitive internal error" not in response.text


def test_database_unavailable_returns_safe_response():
    app = FastAPI(debug=False)

    app.add_exception_handler(
        OperationalError,
        database_unavailable_handler,
    )

    @app.get("/test")
    def failing_endpoint():
        raise OperationalError(
            None,
            None,
            Exception("Connection refused"),
        )

    with TestClient(app) as client:
        response = client.get("/test")

    assert response.status_code == 503

    assert response.json() == {
        "detail": "Database temporarily unavailable"
    }

    assert "Connection refused" not in response.text