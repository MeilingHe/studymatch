import logging


def test_successful_request_is_logged(client, caplog):
    with caplog.at_level(
        logging.INFO,
        logger="studymatch.core.middleware",
    ):
        response = client.get("/api/v1/programs")

    assert response.status_code == 200

    assert any(
        record.name == "studymatch.core.middleware"
        and record.levelno == logging.INFO
        and "GET /api/v1/programs" in record.getMessage()
        and "status=200" in record.getMessage()
        and "duration=" in record.getMessage()
        for record in caplog.records
    )


def test_failed_request_is_logged(client, caplog):
    with caplog.at_level(
        logging.WARNING,
        logger="studymatch.core.middleware",
    ):
        response = client.get(
            "/api/v1/programs/999999"
        )

    assert response.status_code == 404

    assert any(
        record.name == "studymatch.core.middleware"
        and record.levelno == logging.WARNING
        and "GET /api/v1/programs/999999" in record.getMessage()
        and "status=404" in record.getMessage()
        and "duration=" in record.getMessage()
        for record in caplog.records
    )