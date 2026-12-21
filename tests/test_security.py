from conftest import TEST_PASSWORD

def test_dashboard_requires_login(client):
    assert client.get("/dashboard").status_code == 302


def test_csrf_required(client):
    response = client.post("/", data={
        "username": "admin", "password": TEST_PASSWORD,
    })
    assert response.status_code == 400


def test_logout(client, sign_in):
    sign_in(TEST_PASSWORD)
    client.get("/dashboard")
    with client.session_transaction() as session:
        token = session["csrf"]
    assert client.post("/logout", data={"csrf": token}).status_code == 302
    assert client.get("/dashboard").status_code == 302


def test_non_ascii_csrf_is_rejected(client):
    client.get("/")
    response = client.post("/", data={
        "username": "admin", "password": TEST_PASSWORD, "csrf": "é",
    })
    assert response.status_code == 400


def test_wrong_username(sign_in):
    assert sign_in(TEST_PASSWORD, username="someone-else").status_code == 401


def test_failed_attempt_window_resets(sign_in, monkeypatch):
    import app
    now = 1000.0
    monkeypatch.setattr(app.time, "time", lambda: now)
    assert sign_in("wrong").status_code == 401
    assert sign_in("wrong").status_code == 401
    now += app.WINDOW_SECONDS + 1
    assert sign_in("wrong").status_code == 401
