from typing import Annotated

from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

app = FastAPI(title="Predict API")


class PredictIn(BaseModel):
    text: str = Field(min_length=1, examples=["great movie"])
    top_k: int = Field(default=2, ge=1, le=3)


class PredictOut(BaseModel):
    labels: list[str]


class ErrorOut(BaseModel):
    code: str
    message: str


class Model:
    def predict(self, text: str, top_k: int) -> list[str]:
        return ["positive", "neutral", "negative"][:top_k]


model = Model()


def get_model():
    print("[1] dependency: get_model")
    return model


@app.exception_handler(RequestValidationError)
async def handle_validation_error(request: Request, exc: RequestValidationError):
    first = exc.errors()[0]
    if first["type"] == "json_invalid":
        return JSONResponse(
            status_code=400,
            content={"code": "INVALID_JSON", "message": "request body is not valid JSON"},
        )
    field = first["loc"][-1]
    return JSONResponse(
        status_code=400,
        content={"code": "INVALID_PARAMETER", "message": f"{field}: {first['msg']}"},
    )

@app.post("/predict", response_model=PredictOut, responses={"4XX": {"model": ErrorOut}})
def predict(body: PredictIn, model: Annotated[Model, Depends(get_model)]):
    print("[2] handler: predict")
    labels = model.predict(body.text, body.top_k)
    return {"labels": labels, "model_path": "/srv/models/secret.pt"}
