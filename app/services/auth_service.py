"""
services/auth_service.py
Autenticación con bcrypt + JWT firmado.
Trabaja sobre Supabase (supabase_repo).
"""
import os
import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional

import bcrypt
from jose import JWTError, jwt

from app.repositories import supabase_repo as repo

# ── Configuración JWT ─────────────────────────────────────────────────────────
SECRET_KEY   = os.getenv("SECRET_KEY", "changeme-in-production-use-long-random-string")
ALGORITHM    = "HS256"
EXPIRE_HOURS = 8


def _hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def _verify_password(password: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode(), hashed.encode())
    except Exception:
        return False


def create_access_token(user: dict) -> str:
    payload = {
        "sub":       user["id"],
        "username":  user["username"],
        "full_name": user["full_name"],
        "role":      user.get("role", "member"),
        "exp":       datetime.now(timezone.utc) + timedelta(hours=EXPIRE_HOURS),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> Optional[dict]:
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        return None


def authenticate(username: str, password: str) -> Optional[dict]:
    user = repo.get_user_by_username(username)
    if not user:
        return None
    if not _verify_password(password, user.get("password_hash", "")):
        return None
    if not user.get("active", True):
        return None
    return _safe(user)


def get_current_user(user_id: str) -> Optional[dict]:
    user = repo.get_user_by_id(user_id)
    return _safe(user) if user else None


def create_user(username: str, password: str, full_name: str,
                email: str, role: str = "member",
                avatar_color: str = "#6366f1") -> dict:
    if repo.get_user_by_username(username):
        raise ValueError(f"El usuario '{username}' ya existe")
    user = {
        "id":            str(uuid.uuid4()),
        "username":      username,
        "password_hash": _hash_password(password),
        "full_name":     full_name,
        "email":         email,
        "avatar_color":  avatar_color,
        "role":          role,
        "active":        True,
        "created_at":    datetime.now(timezone.utc).isoformat(),
    }
    repo.save_user(user)
    return _safe(user)


def change_password(user_id: str, new_password: str) -> bool:
    user = repo.get_user_by_id(user_id)
    if not user:
        return False
    user["password_hash"] = _hash_password(new_password)
    repo.save_user(user)
    return True


def set_user_active(user_id: str, active: bool) -> bool:
    return repo.update_user_status(user_id, active)


def get_all_users() -> list[dict]:
    return [_safe(u) for u in repo.get_all_users()]


def _safe(user: dict) -> dict:
    d = dict(user)
    d.pop("password_hash", None)
    return d
