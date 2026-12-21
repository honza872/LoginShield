import os
import secrets

import pytest
from werkzeug.security import generate_password_hash

from app import create_app

TEST_PASSWORD = "test-password-only"


@pytest.fixture
def client(tmp_path):
    app = create_app({
        "TESTING": True,
        "SECRET_KEY": os.getenv("SECRET_KEY") or secrets.token_hex(32),
        "PASSWORD_HASH": generate_password_hash(TEST_PASSWORD),
        "DATABASE": str(tmp_path / "test.db"),
    })
    return app.test_client()


@pytest.fixture
def sign_in(client):
    def submit(password, username="admin"):
        client.get("/")
        with client.session_transaction() as session:
            csrf = session["csrf"]
        return client.post("/", data={
            "username": username,
            "password": password,
            "csrf": csrf,
        })
    return submit
