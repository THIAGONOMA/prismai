from __future__ import annotations

import hashlib
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from prismai.config import settings


def _prepare_secret(plain: str) -> bytes:
    """SHA-256 pre-hash to avoid bcrypt's 72-byte truncation/error limit."""
    return hashlib.sha256(plain.encode("utf-8")).hexdigest().encode("ascii")


def hash_password(plain: str) -> str:
    return bcrypt.hashpw(_prepare_secret(plain), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    hashed_bytes = hashed.encode("utf-8")
    if bcrypt.checkpw(_prepare_secret(plain), hashed_bytes):
        return True
    # Backward-compatibility for legacy raw-bcrypt hashes (<=72 bytes)
    raw = plain.encode("utf-8")
    if len(raw) <= 72:
        try:
            return bcrypt.checkpw(raw, hashed_bytes)
        except ValueError:
            return False
    return False


def create_access_token(org_id: str, sub: str) -> str:
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=settings.jwt_expires_min)
    payload = {"org_id": org_id, "sub": sub, "iat": now, "exp": expire}
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> dict:
    return jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
