import hashlib
import os
import secrets
from datetime import UTC, datetime, timedelta
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import APIKeyHeader, HTTPAuthorizationCredentials, HTTPBearer

JWT_SECRET = os.environ["JWT_SECRET"]
ALGORITHM = "HS256"
TOKEN_SECONDS = int(os.environ.get("TOKEN_SECONDS", "300"))


def sha256(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


KEY_HASHES = {
    "viewer": sha256(os.environ["VIEWER_KEY"]),
    "admin": sha256(os.environ["ADMIN_KEY"]),
}

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)
bearer = HTTPBearer(auto_error=False)


def unauthorized(message: str) -> HTTPException:
    return HTTPException(401, message, headers={"WWW-Authenticate": "Bearer"})


def role_from_api_key(key: Annotated[str | None, Depends(api_key_header)]) -> str:
    if key is None:
        raise unauthorized("API key is missing")
    for role, key_hash in KEY_HASHES.items():
        if secrets.compare_digest(sha256(key), key_hash):
            return role
    raise unauthorized("API key is invalid")


def create_token(role: str) -> str:
    expires = datetime.now(UTC) + timedelta(seconds=TOKEN_SECONDS)
    return jwt.encode({"sub": f"{role}-client", "role": role, "exp": expires}, JWT_SECRET, ALGORITHM)


def current_user(cred: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]) -> dict:
    if cred is None:
        raise unauthorized("token is missing")
    try:
        return jwt.decode(
            cred.credentials, JWT_SECRET, algorithms=[ALGORITHM], options={"require": ["exp"]}
        )
    except jwt.ExpiredSignatureError:
        raise unauthorized("token has expired")
    except jwt.InvalidTokenError:
        raise unauthorized("token is invalid")


def require_admin(user: Annotated[dict, Depends(current_user)]) -> dict:
    if user.get("role") != "admin":
        raise HTTPException(403, "admin role is required")
    return user
