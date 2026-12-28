import os
from datetime import UTC, datetime, timedelta

os.environ.update(JWT_SECRET="t" * 32, VIEWER_KEY="viewer-key", ADMIN_KEY="admin-key")

import jwt
from fastapi.testclient import TestClient

from app import app

client = TestClient(app)


def bearer(key):
    token = client.post("/token", headers={"X-API-Key": key}).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_missing_token_returns_401():
    assert client.post("/predict").status_code == 401


def test_viewer_can_predict():
    assert client.post("/predict", headers=bearer("viewer-key")).status_code == 200


def test_viewer_cannot_delete():
    assert client.delete("/models/1", headers=bearer("viewer-key")).status_code == 403


def test_admin_can_delete():
    assert client.delete("/models/1", headers=bearer("admin-key")).status_code == 204


def test_token_signed_with_other_secret_returns_401():
    token = jwt.encode(
        {"sub": "attacker", "role": "admin", "exp": datetime.now(UTC) + timedelta(minutes=5)},
        "x" * 32,
        "HS256",
    )
    r = client.delete("/models/1", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 401
    assert r.json()["detail"] == "token is invalid"


def test_expired_token_returns_401():
    token = jwt.encode(
        {"sub": "viewer-client", "role": "viewer", "exp": datetime.now(UTC) - timedelta(seconds=1)},
        os.environ["JWT_SECRET"],
        "HS256",
    )
    r = client.post("/predict", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 401
    assert r.json()["detail"] == "token has expired"


def test_token_without_exp_returns_401():
    token = jwt.encode({"sub": "admin-client", "role": "admin"}, os.environ["JWT_SECRET"], "HS256")
    r = client.delete("/models/1", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 401
