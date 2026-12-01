import pytest


def test_get_programs(client):
    response = client.get("/api/v1/programs")

    assert response.status_code == 200

def test_get_programs_returns_all_programs(
        client,
        sample_data,
):
    response = client.get(
        "/api/v1/programs"
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2
    assert data[0]["program_name"]
    assert "degree" in data[0]
    assert "credits" in data[0]

def test_get_program_by_id(
        client,
        sample_data,
):
    response = client.get(
        "/api/v1/programs/1"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == 1

def test_get_program_not_found(
        client,
        sample_data,
):
    response = client.get(
        "api/v1/programs/9999"
    )

    assert response.status_code == 404

    assert response.json()["detail"] == "Program not found"

def test_search_programs_by_name(
        client,
        sample_data,
):
    response = client.get(
        "/api/v1/programs",
        params={
            "search": "computer",
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["program_name"] == "Computer Science (Informatik)"

def test_search_is_case_insensitive(
        client,
        sample_data,
):
    response = client.get(
        "/api/v1/programs",
        params={
            "search": "COMPUTER",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1

def test_filter_by_university(
        client,
        sample_data,
):
    response = client.get(
        "/api/v1/programs",
        params={
            "university": "TUM",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1

def test_filter_by_credits(
        client,
        sample_data,
):
    response = client.get(
        "/api/v1/programs",
        params={
            "credits": 120,
        },
    )

    assert response.status_code == 200

def test_combined_filters(
        client,
        sample_data,
):
    response = client.get(
        "/api/v1/programs",
        params={
            "university": "TUM",
            "language": "English",
            "credits": 120,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1

def test_filters_with_no_match_return_empty_list(
        client,
        sample_data,
):
    response = client.get(
        "/api/v1/programs",
        params={
            "language": "Chinese",
        },
    )

    assert response.status_code == 200
    assert response.json() == []

def test_negative_credits_are_rejected(client):
    response = client.get(
        "/api/v1/programs",
        params={
            "credits": -120,
        },
    )

    assert response.status_code == 422

def test_limit_zero_is_rejected(client):
    response = client.get(
        "/api/v1/programs",
        params={
            "limit": 0,
        },
    )

    assert response.status_code == 422

def test_limit_too_large_is_rejected(client):
    response = client.get(
        "/api/v1/programs",
        params={
            "limit": 1000,
        },
    )

    assert response.status_code == 422

def test_sort_by_program_name_ascending(
    client,
    sample_data,
):
    response = client.get(
        "/api/v1/programs",
        params={
            "sort_order": "asc",
        },
    )

    assert response.status_code == 200

    data = response.json()

    names = [
        program["program_name"]
        for program in data
    ]

    assert names == sorted(names)

def test_sort_by_credits_descending(
    client,
    sample_data,
):
    response = client.get(
        "/api/v1/programs",
        params={
            "sort_order": "desc",
        },
    )

    assert response.status_code == 200

    data = response.json()

    names = [
        program["program_name"]
        for program in data
    ]

    assert names == sorted(
        names,
        reverse=True,
    )

def test_program_pagination(
    client,
    sample_data,
):
    response = client.get(
        "/api/v1/programs",
        params={
            "limit": 1,
            "offset": 0,
        },
    )

    assert response.status_code == 200
    assert len(response.json()) == 1

def test_programs_pagination_offset(
    client,
    sample_data,
):
    first = client.get(
        "/api/v1/programs",
        params={
            "limit": 1,
            "offset": 0,
        },
    ).json()

    second = client.get(
        "/api/v1/programs",
        params={
            "limit": 1,
            "offset": 1,
        },
    ).json()

    assert first[0]["id"] != second[0]["id"]

@pytest.mark.parametrize(
    ("parameter", "value"),
    [
        ("credits", -1),
        ("limit", 0),
        ("limit", 101),
    ],
)
def test_invalid_query_parameters(
    client,
    parameter,
    value,
):
    response = client.get(
        "/api/v1/programs",
        params={
            parameter: value,
        },
    )

    assert response.status_code == 422
