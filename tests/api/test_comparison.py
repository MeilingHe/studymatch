def test_compare_two_programs(
    client,
    sample_data,
):
    response = client.get(
        "/api/v1/programs/compare/",
        params=[
            ("ids", 1),
            ("ids", 2),
        ],
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["programs"]) == 2

def test_comparison_preserves_requested_order(
    client,
    sample_data,
):
    response = client.get(
        "/api/v1/programs/compare/",
        params=[
            ("ids", 2),
            ("ids", 1),
        ],
    )

    data = response.json()

    assert data["programs"][0]["id"] == 2
    assert data["programs"][1]["id"] == 1

def test_compare_requires_two_programs(
    client,
    sample_data,
):
    response = client.get(
        "/api/v1/programs/compare/",
        params=[
            ("ids", 1),
        ],
    )

    assert response.status_code == 422

def test_compare_rejects_duplicate_only_ids(
    client,
    sample_data,
):
    response = client.get(
        "/api/v1/programs/compare/",
        params=[
            ("ids", 1),
            ("ids", 1),
        ],
    )

    assert response.status_code == 400

def test_compare_missing_program_returns_404(
    client,
    sample_data,
):
    response = client.get(
        "/api/v1/programs/compare/",
        params=[
            ("ids", 1),
            ("ids", 9999),
        ],
    )
    assert response.status_code == 404

def test_compare_too_many_programs(client):
    response = client.get(
        "/api/v1/programs/compare/",
        params=[
            ("ids", 1),
            ("ids", 2),
            ("ids", 3),
            ("ids", 4),
            ("ids", 5),
        ],
    )

    assert response.status_code == 400