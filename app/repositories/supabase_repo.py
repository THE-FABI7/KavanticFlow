"""
repositories/supabase_repo.py
Capa de persistencia con Supabase (PostgreSQL).
Reemplaza json_repo.py — misma interfaz pública.
"""
import os
from typing import Optional
from supabase import create_client, Client

SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_KEY", "")   # service_role key (admin)

_client: Optional[Client] = None


def get_client() -> Client:
    global _client
    if _client is None:
        if not SUPABASE_URL or not SUPABASE_KEY:
            raise RuntimeError(
                "Variables SUPABASE_URL y SUPABASE_SERVICE_KEY no configuradas"
            )
        _client = create_client(SUPABASE_URL, SUPABASE_KEY)
    return _client


# ── Users ─────────────────────────────────────────────────────────────────────

def get_all_users() -> list[dict]:
    res = get_client().table("users").select("*").order("created_at").execute()
    return res.data or []


def get_user_by_id(user_id: str) -> Optional[dict]:
    res = get_client().table("users").select("*").eq("id", user_id).single().execute()
    return res.data


def get_user_by_username(username: str) -> Optional[dict]:
    res = get_client().table("users").select("*").eq("username", username).execute()
    data = res.data
    return data[0] if data else None


def save_user(user_dict: dict) -> None:
    """Inserta o actualiza (upsert) un usuario."""
    get_client().table("users").upsert(user_dict).execute()


def delete_user(user_id: str) -> bool:
    res = get_client().table("users").delete().eq("id", user_id).execute()
    return bool(res.data)


def update_user_status(user_id: str, active: bool) -> bool:
    res = (get_client().table("users")
           .update({"active": active})
           .eq("id", user_id)
           .execute())
    return bool(res.data)


# ── Tasks ─────────────────────────────────────────────────────────────────────

def get_all_tasks() -> list[dict]:
    res = get_client().table("tasks").select("*").order("created_at", desc=True).execute()
    return res.data or []


def get_task_by_id(task_id: str) -> Optional[dict]:
    res = get_client().table("tasks").select("*").eq("id", task_id).single().execute()
    return res.data


def save_task(task_dict: dict) -> None:
    get_client().table("tasks").upsert(task_dict).execute()


def delete_task(task_id: str) -> bool:
    res = get_client().table("tasks").delete().eq("id", task_id).execute()
    return bool(res.data)


def get_tasks_filtered(status: Optional[str] = None,
                       assigned_to: Optional[str] = None,
                       priority: Optional[str] = None) -> list[dict]:
    q = get_client().table("tasks").select("*")
    if status:
        q = q.eq("status", status)
    if assigned_to:
        q = q.eq("assigned_to", assigned_to)
    if priority:
        q = q.eq("priority", priority)
    res = q.order("created_at", desc=True).execute()
    return res.data or []
