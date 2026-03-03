"""
dependencies.py
Helpers para extraer el usuario autenticado desde la cookie JWT.
"""
from fastapi import Request
from fastapi.responses import RedirectResponse
from app.services import auth_service

COOKIE_NAME = "kf_token"


def get_session(request: Request) -> dict | None:
    """Devuelve el payload JWT o None si no está autenticado."""
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        return None
    return auth_service.decode_token(token)


def require_auth(request: Request):
    """Devuelve payload si autenticado, lanza redirect si no."""
    session = get_session(request)
    if not session:
        return None
    return session


def require_admin(request: Request):
    """Devuelve payload si es admin, None en caso contrario."""
    session = get_session(request)
    if not session or session.get("role") != "admin":
        return None
    return session


def ctx_base(request: Request) -> dict:
    """Contexto base para todos los templates."""
    from datetime import datetime
    from app.repositories import supabase_repo as repo
    session = get_session(request)
    return {
        "request":           request,
        "session_user_id":   session["sub"]       if session else None,
        "session_user_name": session["full_name"]  if session else None,
        "session_role":      session.get("role", "member") if session else None,
        "all_users":         repo.get_all_users(),
        "now_date":          datetime.now().strftime("%Y-%m-%d"),
    }
