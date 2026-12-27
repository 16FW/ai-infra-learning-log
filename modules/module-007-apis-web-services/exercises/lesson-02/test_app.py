import pytest
from fastapi.testclient import TestClient

from app import app, get_model


class FakeModel:
    def predict(self, text, top_k):
        return ["fake"] * top_k


@pytest.fixture
def client():
    app.dependency_overrides[get_model] = lambda: FakeModel()
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_predict_uses_fake_model(client):
    r = client.post("/predict", json={"text": "hi", "top_k": 1})
    assert r.status_code == 200
    assert r.json() == {"labels": ["fake"]}


@pytest.mark.parametrize("top_k", [0, 4, "abc"])
def test_invalid_top_k_returns_400(client, top_k):
    r = client.post("/predict", json={"text": "hi", "top_k": top_k})
    assert r.status_code == 400
    assert r.json()["code"] == "INVALID_PARAMETER"

def test_broken_json_returns_invalid_json(client):
    r = client.post("/predict", content="{bad", headers={"Content-Type": "application/json"})
    assert r.status_code == 400
    assert r.json()["code"] == "INVALID_JSON"
