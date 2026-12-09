from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError, SQLAlchemyError

from studymatch.db.database import get_db
from studymatch.main import app


def test_unknown_route_returns_404(client):
    response = client.get("/unknown-endpoint")

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Not Found"
    }


def test_invalid_limit_type_returns_422(client):
    response = client.get(
        "/api/v1/programs?limit=invalid"
    )

    assert response.status_code == 422
    assert "detail" in response.json()


def test_database_unavailable_returns_503(monkeypatch):
    def unavailable_db():
        raise OperationalError(
            None,
            None,
            Exception("Simulated database connection failure"),
        )

    monkeypatch.setitem(
        app.dependency_overrides,
        get_db,
        unavailable_db,
    )

    with TestClient(
        app,
        raise_server_exceptions=False,
    ) as client:
        response = client.get("/api/v1/programs")

    assert response.status_code == 503
    assert response.json() == {
        "detail": "Database temporarily unavailable"
    }


def test_database_error_returns_500(monkeypatch):
    def failing_db():
        raise SQLAlchemyError(
            "Simulated database error"
        )

    monkeypatch.setitem(
        app.dependency_overrides,
        get_db,
        failing_db,
    )

    with TestClient(
        app,
        raise_server_exceptions=False,
    ) as client:
        response = client.get("/api/v1/programs")

    assert response.status_code == 500
    assert response.json() == {
        "detail": "Internal server error"
    }


def test_unexpected_error_returns_500(monkeypatch):
    def unexpected_failure():
        raise RuntimeError(
            "Simulated unexpected error"
        )

    monkeypatch.setitem(
        app.dependency_overrides,
        get_db,
        unexpected_failure,
    )

    with TestClient(
        app,
        raise_server_exceptions=False,
    ) as client:
        response = client.get("/api/v1/programs")

    assert response.status_code == 500
    assert response.json() == {
        "detail": "Internal server error"
    }