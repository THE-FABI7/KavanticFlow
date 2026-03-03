"""
app/main.py — KavanticFlow con Supabase + JWT
"""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.routers import auth, tasks, reports, admin
import os

app = FastAPI(title="KavanticFlow", version="2.0.0")

# Static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Routers
app.include_router(auth.router)
app.include_router(tasks.router)
app.include_router(reports.router)
app.include_router(admin.router)


@app.on_event("startup")
async def seed_data():
    """Crea usuario admin si la tabla está vacía."""
    try:
        from app.repositories import supabase_repo as repo
        from app.services import auth_service

        users = repo.get_all_users()
        if not users:
            colors = ["#6366f1", "#ec4899", "#14b8a6", "#f97316"]
            demo = [
                ("admin",  "admin123",  "Administrador",  "admin@kavanticflow.io",  "admin",  colors[0]),
                ("ana",    "ana123",    "Ana García",     "ana@kavanticflow.io",    "member", colors[1]),
                ("carlos", "carlos123", "Carlos López",   "carlos@kavanticflow.io", "member", colors[2]),
                ("lucia",  "lucia123",  "Lucía Martínez", "lucia@kavanticflow.io",  "member", colors[3]),
            ]
            for u in demo:
                auth_service.create_user(u[0], u[1], u[2], u[3], u[4], u[5])

        tasks = repo.get_all_tasks()
        if not tasks:
            from app.services import task_service
            uid_map = {u["username"]: u["id"] for u in repo.get_all_users()}
            sample_tasks = [
                ("Configurar entorno CI/CD",       "Configurar GitHub Actions para build y deploy automático.", "Alta",  "admin",  "carlos", "2025-12-31"),
                ("Diseño UI del dashboard",         "Crear wireframes y mockups del dashboard principal.",        "Alta",  "admin",  "ana",    "2025-12-15"),
                ("Implementar autenticación OAuth", "Integrar login con Google y GitHub.",                       "Media", "ana",    "carlos", "2026-01-10"),
                ("Optimizar consultas",             "Revisar y optimizar las lecturas de la base de datos.",      "Baja",  "carlos", "lucia",  "2026-01-20"),
                ("Documentar API REST",             "Generar documentación Swagger para todos los endpoints.",    "Media", "admin",  "ana",    "2025-12-20"),
                ("Testing unitario",                "Escribir tests para los servicios principales.",             "Alta",  "lucia",  "carlos", None),
                ("Soporte i18n",                    "Añadir soporte para inglés y español.",                     "Baja",  "ana",    "lucia",  "2026-02-01"),
            ]
            for title, desc, prio, creator, assignee, due in sample_tasks:
                task_service.create_task(
                    title=title, description=desc, priority=prio,
                    creator_id=uid_map.get(creator, list(uid_map.values())[0]),
                    assigned_to=uid_map.get(assignee),
                    due_date=due,
                )
            all_t = repo.get_all_tasks()
            if len(all_t) >= 3:
                task_service.change_status(all_t[0]["id"], "In Progress")
                task_service.change_status(all_t[1]["id"], "In Progress")
                task_service.change_status(all_t[2]["id"], "Done")
    except Exception as e:
        print(f"[seed] Error al inicializar datos: {e}")
