
import pytest


@pytest.mark.asyncio
async def test_login_success(client, seed_user, unique_email):
    email = unique_email("ok")
    password = "Secret123!"

    await seed_user(email=email, password=password)

    res = await client.post("/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, res.text

    body = res.json()
    assert body.get("message") == "Login successful"
    assert isinstance(body.get("user"), dict)
    assert body["user"].get("email") == email
    assert isinstance(body["user"].get("id"), int)


@pytest.mark.asyncio
async def test_login_invalid_password(client, seed_user, unique_email):
    email = unique_email("badpass")
    right_password = "RightPass1"
    wrong_password = "WrongPass"

    await seed_user(email=email, password=right_password)

    res = await client.post("/auth/login", json={"email": email, "password": wrong_password})
    assert res.status_code == 401
    assert res.json().get("detail") == "Invalid credentials"


@pytest.mark.asyncio
async def test_login_unknown_email(client, unique_email):
    res = await client.post("/auth/login", json={"email": unique_email("none"), "password": "anything"})
    assert res.status_code == 401
    assert res.json().get("detail") == "Invalid credentials"