"""
services/task_service.py
Toda la lógica de negocio relacionada con tareas.
Los endpoints NO deben contener lógica, sólo llamar a este servicio.
"""
import uuid
from datetime import datetime
from typing import Optional
from app.repositories import json_repo
from app.models.schemas import Status


def _now_iso() -> str:
    return datetime.now().isoformat()


# ── CRUD ──────────────────────────────────────────────────────────────────────

def create_task(title: str, description: str, priority: str,
                creator_id: str, assigned_to: Optional[str],
                due_date: Optional[str], tags: list = None) -> dict:
    """Crea una nueva tarea con estado inicial 'To Do'."""
    task = {
        "id": str(uuid.uuid4()),
        "title": title.strip(),
        "description": description.strip(),
        "status": Status.TODO,
        "priority": priority,
        "creator_id": creator_id,
        "assigned_to": assigned_to or None,
        "created_at": _now_iso(),
        "due_date": due_date or None,
        "completed_at": None,
        "tags": tags or [],
        "comments": [],
    }
    json_repo.save_task(task)
    return task


def update_task(task_id: str, **kwargs) -> Optional[dict]:
    """Actualiza campos de una tarea existente."""
    task = json_repo.get_task_by_id(task_id)
    if not task:
        return None

    # Campos actualizables
    allowed = {"title", "description", "priority", "assigned_to",
               "due_date", "tags", "status"}
    for key, value in kwargs.items():
        if key in allowed:
            task[key] = value

    # Si cambia a Done → registrar fecha de finalización
    if task.get("status") == Status.DONE and not task.get("completed_at"):
        task["completed_at"] = _now_iso()
    # Si sale de Done → borrar fecha de finalización
    elif task.get("status") != Status.DONE:
        task["completed_at"] = None

    json_repo.save_task(task)
    return task


def change_status(task_id: str, new_status: str) -> Optional[dict]:
    """Cambia el estado de una tarea con lógica de negocio."""
    if new_status not in Status.ALL:
        raise ValueError(f"Estado inválido: {new_status}")
    return update_task(task_id, status=new_status)


def delete_task(task_id: str) -> bool:
    return json_repo.delete_task(task_id)


def get_task(task_id: str) -> Optional[dict]:
    return json_repo.get_task_by_id(task_id)


def get_all_tasks(status: Optional[str] = None,
                  assigned_to: Optional[str] = None,
                  priority: Optional[str] = None) -> list[dict]:
    return json_repo.get_tasks_filtered(status, assigned_to, priority)


# ── Comentarios ───────────────────────────────────────────────────────────────

def add_comment(task_id: str, author_id: str, text: str) -> Optional[dict]:
    task = json_repo.get_task_by_id(task_id)
    if not task:
        return None
    comment = {
        "id": str(uuid.uuid4()),
        "author_id": author_id,
        "text": text.strip(),
        "created_at": _now_iso(),
    }
    task.setdefault("comments", []).append(comment)
    json_repo.save_task(task)
    return task


# ── Kanban view ───────────────────────────────────────────────────────────────

def get_kanban_board(assigned_to: Optional[str] = None,
                     priority: Optional[str] = None) -> dict:
    """Retorna tareas agrupadas por estado para el tablero Kanban."""
    tasks = get_all_tasks(assigned_to=assigned_to, priority=priority)
    board = {s: [] for s in Status.ALL}
    for task in tasks:
        board.setdefault(task["status"], []).append(task)
    return board


# ── Métricas ─────────────────────────────────────────────────────────────────

def get_metrics() -> dict:
    tasks = json_repo.get_all_tasks()
    now   = datetime.now()

    total     = len(tasks)
    by_status = {s: 0 for s in Status.ALL}
    by_user   = {}
    overdue   = 0
    resolution_hours = []

    for t in tasks:
        # por estado
        by_status[t["status"]] = by_status.get(t["status"], 0) + 1

        # por usuario asignado
        uid = t.get("assigned_to")
        if uid:
            by_user[uid] = by_user.get(uid, 0) + 1

        # vencidas
        if t.get("due_date") and t["status"] != Status.DONE:
            try:
                if datetime.fromisoformat(t["due_date"]) < now:
                    overdue += 1
            except ValueError:
                pass

        # tiempo de resolución
        if t.get("completed_at") and t.get("created_at"):
            try:
                start = datetime.fromisoformat(t["created_at"])
                end   = datetime.fromisoformat(t["completed_at"])
                hours = (end - start).total_seconds() / 3600
                resolution_hours.append(hours)
            except ValueError:
                pass

    avg_resolution = (
        round(sum(resolution_hours) / len(resolution_hours), 1)
        if resolution_hours else 0
    )

    # Productividad simple: % de tareas completadas
    productivity = round((by_status[Status.DONE] / total * 100), 1) if total else 0

    return {
        "total": total,
        "by_status": by_status,
        "by_user": by_user,
        "overdue": overdue,
        "avg_resolution_hours": avg_resolution,
        "productivity_pct": productivity,
    }
