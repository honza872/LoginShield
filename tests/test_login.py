from conftest import TEST_PASSWORD


def test_homepage(client):
    assert client.get("/").status_code == 200


def test_correct_login(client, sign_in):
    assert sign_in(TEST_PASSWORD).status_code == 302
    assert b"Successful login" in client.get("/dashboard").data


def test_wrong_password(sign_in):
    response = sign_in("wrong-password")
    assert response.status_code == 401
    assert b"Invalid username or password" in response.data


def test_three_failures_block_login(sign_in):
    assert sign_in("wrong").status_code == 401
    assert sign_in("wrong").status_code == 401
    assert sign_in("wrong").status_code == 429
    assert sign_in(TEST_PASSWORD).status_code == 429


def test_block_expires(client, sign_in, monkeypatch):
    import app
    now = 1000.0
    monkeypatch.setattr(app.time, "time", lambda: now)
    for _ in range(3):
        sign_in("wrong")
    now += app.BLOCK_SECONDS + 1
    assert sign_in(TEST_PASSWORD).status_code == 302
    assert b"Temporary block started" in client.get("/dashboard").data


