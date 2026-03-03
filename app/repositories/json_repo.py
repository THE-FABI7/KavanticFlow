"""
repositories/json_repo.py  — DEPRECATED
Ahora apunta a supabase_repo para mantener compatibilidad con imports existentes.
"""
from app.repositories.supabase_repo import (
    get_all_users,
    get_user_by_id,
    get_user_by_username,
    save_user,
    delete_user,
    get_all_tasks,
    get_task_by_id,
    save_task,
    delete_task,
    get_tasks_filtered,
)

__all__ = [
    "get_all_users", "get_user_by_id", "get_user_by_username",
    "save_user", "delete_user",
    "get_all_tasks", "get_task_by_id", "save_task", "delete_task",
    "get_tasks_filtered",
]
