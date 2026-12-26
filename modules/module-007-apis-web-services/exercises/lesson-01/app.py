from itertools import count

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel

app = FastAPI(title="Model Registry")


class ModelIn(BaseModel):
    name: str
    version: str


models: dict[int, dict] = {}
next_id = count(1)


@app.get("/models")
def list_models():
    return list(models.values())


@app.get("/models/{model_id}")
def get_model(model_id: int):
    if model_id not in models:
        raise HTTPException(status_code=404, detail="model not found")
    return models[model_id]


@app.post("/models", status_code=201)
def create_model(body: ModelIn, response: Response):
    model_id = next(next_id)
    models[model_id] = {"id": model_id, **body.model_dump()}
    response.headers["Location"] = f"/models/{model_id}"
    return models[model_id]


@app.put("/models/{model_id}")
def replace_model(model_id: int, body: ModelIn):
    if model_id not in models:
        raise HTTPException(status_code=404, detail="model not found")
    models[model_id] = {"id": model_id, **body.model_dump()}
    return models[model_id]


@app.delete("/models/{model_id}", status_code=204)
def delete_model(model_id: int):
    if model_id not in models:
        raise HTTPException(status_code=404, detail="model not found")
    del models[model_id]
