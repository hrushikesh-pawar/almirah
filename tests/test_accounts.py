import pytest
from django.contrib.auth import get_user_model

User = get_user_model()

VALID = {
    "username": "hrushi",
    "email": "Hrushi@Example.com",
    "password1": "a-long-Passphrase-42",
    "password2": "a-long-Passphrase-42",
}


@pytest.mark.django_db
def test_signup_creates_user_and_logs_in(client):
    response = client.post("/accounts/signup/", VALID)
    assert response.status_code == 302
    user = User.objects.get(username="hrushi")
    assert user.email == "hrushi@example.com"  # normalised to lower case
    assert client.session["_auth_user_id"] == str(user.pk)


@pytest.mark.django_db
def test_signup_rejects_duplicate_email_case_insensitively(client):
    User.objects.create_user("first", "hrushi@example.com", "x-Passphrase-99")
    response = client.post("/accounts/signup/", VALID)
    assert response.status_code == 200
    assert "already exists" in response.content.decode()
    assert not User.objects.filter(username="hrushi").exists()


@pytest.mark.django_db
def test_signup_rejects_weak_password(client):
    response = client.post("/accounts/signup/", {**VALID, "password1": "123", "password2": "123"})
    assert response.status_code == 200
    assert not User.objects.filter(username="hrushi").exists()
