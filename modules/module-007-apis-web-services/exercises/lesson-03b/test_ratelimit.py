import pytest
from fastapi.testclient import TestClient

from app import app, buckets
from ratelimit import TokenBucket


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


@pytest.fixture
def client():
    buckets.clear()
    yield TestClient(app)
    buckets.clear()


def test_burst_then_limited():
    clock = FakeClock()
    bucket = TokenBucket(capacity=3, refill_per_second=1.0, clock=clock)
    assert [bucket.try_take() for _ in range(3)] == [0, 0, 0]
    assert bucket.try_take() == 1.0


def test_refill_after_one_second():
    clock = FakeClock()
    bucket = TokenBucket(capacity=3, refill_per_second=1.0, clock=clock)
    for _ in range(3):
        bucket.try_take()
    assert bucket.try_take() > 0
    clock.now = 1.0
    assert bucket.try_take() == 0
    assert bucket.try_take() > 0


def test_api_limits_each_client_separately(client):
    responses = [client.post("/predict", headers={"X-Client-ID": "alice"}) for _ in range(6)]
    assert [r.status_code for r in responses] == [200, 200, 200, 200, 200, 429]
    assert responses[-1].headers["Retry-After"] == "1"
    assert client.post("/predict", headers={"X-Client-ID": "bob"}).status_code == 200
