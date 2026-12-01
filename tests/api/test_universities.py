def test_get_universities(
        client,
        sample_data,
):
    response = client.get(
        "api/v1/universities",
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2

def test_get_universities_not_found(
        client,
        sample_data,
):
    response = client.get(
        "api/v1/universities/9999",
    )

    assert response.status_code == 404
