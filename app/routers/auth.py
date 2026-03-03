"""
routers/auth.py
Login / Logout con JWT en cookie HttpOnly.
"""
from fastapi import APIRouter, Request, Form, Response
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from app.services import auth_service

router    = APIRouter()
templates = Jinja2Templates(directory="app/templates")

COOKIE_NAME = "kf_token"


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    if request.cookies.get(COOKIE_NAME):
        payload = auth_service.decode_token(request.cookies[COOKIE_NAME])
        if payload:
            return RedirectResponse("/", status_code=302)
    return templates.TemplateResponse("login.html", {"request": request, "error": None})


@router.post("/login")
async def login_action(request: Request, response: Response,
                       username: str = Form(...),
                       password: str = Form(...)):
    user = auth_service.authenticate(username, password)
    if not user:
        return templates.TemplateResponse(
            "login.html",
            {"request": request, "error": "Usuario o contraseña incorrectos"},
            status_code=401,
        )
    token = auth_service.create_access_token(user)
    resp  = RedirectResponse("/", status_code=302)
    resp.set_cookie(
        key=COOKIE_NAME,
        value=token,
        httponly=True,
        samesite="lax",
        max_age=3600 * 8,
        secure=True,   # Se ignora en localhost automáticamente
    )
    return resp


@router.get("/logout")
async def logout():
    resp = RedirectResponse("/login", status_code=302)
    resp.delete_cookie(COOKIE_NAME)
    return resp
