from typing import Annotated

from fastapi import Depends, FastAPI

from auth import create_token, current_user, require_admin, role_from_api_key

app = FastAPI(title="Secured Model API")


@app.post("/token")
def issue_token(role: Annotated[str, Depends(role_from_api_key)]):
    return {"access_token": create_token(role), "token_type": "bearer"}


@app.post("/predict")
def predict(user: Annotated[dict, Depends(current_user)]):
    return {"label": "positive", "requested_by": user["sub"]}


@app.delete("/models/{model_id}", status_code=204)
def delete_model(model_id: int, user: Annotated[dict, Depends(require_admin)]):
    print(f"model {model_id} deleted by {user['sub']}")
