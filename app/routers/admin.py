"""
routers/admin.py
Panel de administración: gestión de usuarios (solo rol admin).
"""
from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from app.services import auth_service
from app.dependencies import require_admin, ctx_base

router    = APIRouter(prefix="/admin")
templates = Jinja2Templates(directory="app/templates")

AVATAR_COLORS = ["#6366f1", "#ec4899", "#14b8a6", "#f97316", "#8b5cf6",
                 "#ef4444", "#3b82f6", "#10b981", "#f59e0b", "#06b6d4"]


def _admin_or_redirect(request: Request):
    session = require_admin(request)
    if not session:
        return None, RedirectResponse("/", status_code=302)
    return session, None


# ── Lista de usuarios ──────────────────────────────────────────────────────────
@router.get("/users", response_class=HTMLResponse)
async def user_list(request: Request, msg: str = "", error: str = ""):
    session, redir = _admin_or_redirect(request)
    if redir:
        return redir
    users = auth_service.get_all_users()
    ctx = ctx_base(request)
    ctx.update({
        "users":         users,
        "avatar_colors": AVATAR_COLORS,
        "msg":           msg,
        "error":         error,
    })
    return templates.TemplateResponse("admin_users.html", ctx)


# ── Crear usuario ──────────────────────────────────────────────────────────────
@router.post("/users/create")
async def create_user(request: Request,
                      username:     str = Form(...),
                      password:     str = Form(...),
                      full_name:    str = Form(...),
                      email:        str = Form(...),
                      role:         str = Form("member"),
                      avatar_color: str = Form("#6366f1")):
    session, redir = _admin_or_redirect(request)
    if redir:
        return redir
    try:
        auth_service.create_user(username, password, full_name, email, role, avatar_color)
        return RedirectResponse("/admin/users?msg=Usuario+creado+exitosamente", status_code=302)
    except ValueError as e:
        users = auth_service.get_all_users()
        ctx = ctx_base(request)
        ctx.update({"users": users, "avatar_colors": AVATAR_COLORS,
                    "msg": "", "error": str(e)})
        return templates.TemplateResponse("admin_users.html", ctx, status_code=400)


# ── Activar / Desactivar usuario ───────────────────────────────────────────────
@router.post("/users/{user_id}/toggle")
async def toggle_user(request: Request, user_id: str):
    session, redir = _admin_or_redirect(request)
    if redir:
        return redir
    # No se puede desactivar a sí mismo
    if user_id == session["sub"]:
        return RedirectResponse("/admin/users?error=No+puedes+desactivarte+a+ti+mismo", status_code=302)
    from app.repositories import supabase_repo as repo
    user = repo.get_user_by_id(user_id)
    if user:
        new_state = not user.get("active", True)
        auth_service.set_user_active(user_id, new_state)
    return RedirectResponse("/admin/users", status_code=302)


# ── Eliminar usuario ───────────────────────────────────────────────────────────
@router.post("/users/{user_id}/delete")
async def delete_user(request: Request, user_id: str):
    session, redir = _admin_or_redirect(request)
    if redir:
        return redir
    if user_id == session["sub"]:
        return RedirectResponse("/admin/users?error=No+puedes+eliminarte+a+ti+mismo", status_code=302)
    from app.repositories import supabase_repo as repo
    repo.delete_user(user_id)
    return RedirectResponse("/admin/users?msg=Usuario+eliminado", status_code=302)


# ── Cambiar contraseña ─────────────────────────────────────────────────────────
@router.post("/users/{user_id}/password")
async def change_password(request: Request, user_id: str,
                          new_password: str = Form(...)):
    session, redir = _admin_or_redirect(request)
    if redir:
        return redir
    auth_service.change_password(user_id, new_password)
    return RedirectResponse("/admin/users?msg=Contraseña+actualizada", status_code=302)
