def test_landing_page_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Almirah" in response.content


def test_login_page_loads(client):
    assert client.get("/accounts/login/").status_code == 200
