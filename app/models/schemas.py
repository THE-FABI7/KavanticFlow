"""
models/schemas.py
Definición de modelos de datos (sin ORM, usando dataclasses/dicts)
"""
from dataclasses import dataclass, field, asdict
from typing import Optional
from datetime import datetime
import uuid


# ── Constantes ────────────────────────────────────────────────────────────────

class Status:
    TODO       = "To Do"
    IN_PROGRESS = "In Progress"
    DONE       = "Done"
    ALL        = [TODO, IN_PROGRESS, DONE]

class Priority:
    HIGH   = "Alta"
    MEDIUM = "Media"
    LOW    = "Baja"
    ALL    = [HIGH, MEDIUM, LOW]


# ── Dataclasses ───────────────────────────────────────────────────────────────

@dataclass
class User:
    id: str
    username: str
    password_hash: str
    full_name: str
    email: str
    avatar_color: str = "#6366f1"
    role: str = "member"          # admin | member

    def to_dict(self) -> dict:
        return asdict(self)

    def safe_dict(self) -> dict:
        """Retorna dict sin password_hash"""
        d = self.to_dict()
        d.pop("password_hash", None)
        return d


@dataclass
class Task:
    id: str
    title: str
    description: str
    status: str
    priority: str
    creator_id: str
    assigned_to: Optional[str]        # user id
    created_at: str                   # ISO string
    due_date: Optional[str]           # ISO date string YYYY-MM-DD
    completed_at: Optional[str]       # ISO string, set when → Done
    tags: list = field(default_factory=list)
    comments: list = field(default_factory=list)  # list of comment dicts

    def to_dict(self) -> dict:
        return asdict(self)

    @property
    def is_overdue(self) -> bool:
        if self.due_date and self.status != Status.DONE:
            try:
                return datetime.fromisoformat(self.due_date) < datetime.now()
            except ValueError:
                return False
        return False

    @property
    def resolution_hours(self) -> Optional[float]:
        """Horas desde creación hasta completado"""
        if self.completed_at:
            try:
                start = datetime.fromisoformat(self.created_at)
                end   = datetime.fromisoformat(self.completed_at)
                return round((end - start).total_seconds() / 3600, 2)
            except ValueError:
                return None
        return None
