"""
routers/tasks.py  — Mismo comportamiento, ahora con JWT cookie.
"""
from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from typing import Optional
from app.services import task_service
from app.models.schemas import Status, Priority
from app.dependencies import require_auth, ctx_base

router    = APIRouter()
templates = Jinja2Templates(directory="app/templates")


# ── Board Kanban ───────────────────────────────────────────────────────────────
# ── Board Kanban ───────────────────────────────────────────────────────────────
@router.get("/", response_class=HTMLResponse)
async def board(request: Request,
                assigned_to: Optional[str] = None,
                priority: Optional[str] = None):
    session = require_auth(request)
    if not session:
        return RedirectResponse("/login", status_code=302)
        
    board_data = task_service.get_kanban_board(assigned_to=assigned_to, priority=priority)
    metrics    = task_service.get_metrics()
    
    # IMPORTANTE: Necesitas importar el repo para sacar los usuarios
    from app.repositories import supabase_repo as repo
    
    ctx = ctx_base(request)
    ctx.update({
        "board":           board_data,
        "metrics":         metrics,
        "filter_user":     assigned_to or "",
        "filter_priority": priority or "",
        "statuses":        Status.ALL,
        "priorities":      Priority.ALL,
        # ESTA ES LA LÍNEA QUE FALTA:
        "users_map":       {u["id"]: u for u in repo.get_all_users()},
    })
    return templates.TemplateResponse("board.html", ctx)

# ── Lista de tareas ────────────────────────────────────────────────────────────
@router.get("/tasks", response_class=HTMLResponse)
async def task_list(request: Request,
                    status_filter: Optional[str] = None,
                    assigned_to: Optional[str] = None,
                    priority: Optional[str] = None):
    session = require_auth(request)
    if not session:
        return RedirectResponse("/login", status_code=302)
    tasks = task_service.get_all_tasks(status=status_filter, assigned_to=assigned_to, priority=priority)
    from app.repositories import supabase_repo as repo
    ctx = ctx_base(request)
    ctx.update({
        "tasks":           tasks,
        "filter_status":   status_filter or "",
        "filter_user":     assigned_to or "",
        "filter_priority": priority or "",
        "statuses":        Status.ALL,
        "priorities":      Priority.ALL,
        "users_map":       {u["id"]: u for u in repo.get_all_users()},
    })
    return templates.TemplateResponse("task_list.html", ctx)


# ── Detalle ────────────────────────────────────────────────────────────────────
@router.get("/tasks/{task_id}", response_class=HTMLResponse)
async def task_detail(request: Request, task_id: str):
    session = require_auth(request)
    if not session:
        return RedirectResponse("/login", status_code=302)
    task = task_service.get_task(task_id)
    if not task:
        return RedirectResponse("/tasks", status_code=302)
    from app.repositories import supabase_repo as repo
    ctx = ctx_base(request)
    ctx.update({
        "task":       task,
        "statuses":   Status.ALL,
        "priorities": Priority.ALL,
        "users_map":  {u["id"]: u for u in repo.get_all_users()},
    })
    return templates.TemplateResponse("task_detail.html", ctx)


# ── Crear ──────────────────────────────────────────────────────────────────────
@router.post("/tasks/create")
async def create_task(request: Request,
                      title: str = Form(...),
                      description: str = Form(""),
                      priority: str = Form("Media"),
                      assigned_to: str = Form(""),
                      due_date: str = Form(""),
                      tags: str = Form("")):
    session = require_auth(request)
    if not session:
        return RedirectResponse("/login", status_code=302)
    tag_list = [t.strip() for t in tags.split(",") if t.strip()]
    task_service.create_task(
        title=title, description=description, priority=priority,
        creator_id=session["sub"], assigned_to=assigned_to or None,
        due_date=due_date or None, tags=tag_list,
    )
    return RedirectResponse("/", status_code=302)


# ── Editar ─────────────────────────────────────────────────────────────────────
@router.post("/tasks/{task_id}/edit")
async def edit_task(request: Request, task_id: str,
                    title: str = Form(...), description: str = Form(""),
                    priority: str = Form("Media"), status_field: str = Form("To Do"),
                    assigned_to: str = Form(""), due_date: str = Form(""),
                    tags: str = Form("")):
    session = require_auth(request)
    if not session:
        return RedirectResponse("/login", status_code=302)
    tag_list = [t.strip() for t in tags.split(",") if t.strip()]
    task_service.update_task(
        task_id, title=title, description=description, priority=priority,
        status=status_field, assigned_to=assigned_to or None,
        due_date=due_date or None, tags=tag_list,
    )
    referer = request.headers.get("referer", "/")
    return RedirectResponse(referer, status_code=302)


# ── Cambiar estado ─────────────────────────────────────────────────────────────
@router.post("/tasks/{task_id}/status")
async def change_status(request: Request, task_id: str,
                        new_status: str = Form(...)):
    session = require_auth(request)
    if not session:
        return JSONResponse({"error": "Not authenticated"}, status_code=401)
    task_service.change_status(task_id, new_status)
    return RedirectResponse("/", status_code=302)


# ── Eliminar ───────────────────────────────────────────────────────────────────
@router.post("/tasks/{task_id}/delete")
async def delete_task(request: Request, task_id: str):
    session = require_auth(request)
    if not session:
        return RedirectResponse("/login", status_code=302)
    task_service.delete_task(task_id)
    return RedirectResponse("/tasks", status_code=302)


# ── Comentario ─────────────────────────────────────────────────────────────────
@router.post("/tasks/{task_id}/comment")
async def add_comment(request: Request, task_id: str, text: str = Form(...)):
    session = require_auth(request)
    if not session:
        return RedirectResponse("/login", status_code=302)
    task_service.add_comment(task_id, session["sub"], text)
    return RedirectResponse(f"/tasks/{task_id}", status_code=302)
