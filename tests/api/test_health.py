from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session


def test_health_check(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "studymatch-backend",
    }


def test_readiness_check(client):
    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ready",
        "database": "connected",
    }


def test_readiness_database_unavailable(client, monkeypatch):
    def fail_execute(*args, **kwargs):
        raise OperationalError(
            None,
            None,
            Exception("Database unavailable"),
        )

    monkeypatch.setattr(
        Session,
        "execute",
        fail_execute,
    )

    response = client.get("/ready")

    assert response.status_code == 503
    assert response.json() == {
        "detail": "Database unavailable",
    }