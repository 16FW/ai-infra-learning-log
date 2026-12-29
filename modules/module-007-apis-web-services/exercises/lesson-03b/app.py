import math
from collections import defaultdict
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from ratelimit import TokenBucket

CAPACITY = 5
REFILL_PER_SECOND = 1.0

app = FastAPI(title="Rate Limited API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500"],
    allow_methods=["POST"],
    allow_headers=["Content-Type", "X-Client-ID"],
    expose_headers=["Retry-After"],
)

buckets: dict[str, TokenBucket] = defaultdict(lambda: TokenBucket(CAPACITY, REFILL_PER_SECOND))


def rate_limit(x_client_id: Annotated[str, Header()]) -> str:
    wait = buckets[x_client_id].try_take()
    if wait > 0:
        raise HTTPException(429, "rate limit exceeded", headers={"Retry-After": str(math.ceil(wait))})
    return x_client_id


@app.post("/predict")
def predict(client: Annotated[str, Depends(rate_limit)]):
    return {"label": "positive", "client": client}
