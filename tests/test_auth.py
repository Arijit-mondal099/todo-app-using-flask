from app.models import User


def test_register_creates_user(client, db):
    response = client.post(
        "/auth/register",
        data={
            "email": "new@example.com",
            "password": "supersecret",
            "confirm": "supersecret",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert User.query.filter_by(email="new@example.com").first() is not None


def test_register_rejects_mismatched_passwords(client, db):
    response = client.post(
        "/auth/register",
        data={
            "email": "mismatch@example.com",
            "password": "supersecret",
            "confirm": "different1",
        },
    )
    assert response.status_code == 200
    assert User.query.filter_by(email="mismatch@example.com").first() is None


def test_login_valid_credentials(client, user):
    response = client.post(
        "/auth/login",
        data={"email": user.email, "password": "password123"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Your todos" in response.data


def test_login_invalid_credentials(client, user):
    response = client.post(
        "/auth/login",
        data={"email": user.email, "password": "wrong-password"},
    )
    assert response.status_code == 200
    assert b"Invalid email or password" in response.data


def test_logout_requires_login(client):
    response = client.post("/auth/logout", follow_redirects=False)
    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]
