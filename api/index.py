"""
api/index.py — Entry point para Vercel
Vercel necesita un handler en /api/index.py
"""
import sys
import os

# Asegurar que el raíz del proyecto esté en el path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Cargar .env si existe (desarrollo local)
from dotenv import load_dotenv
load_dotenv()

from app.main import app  # noqa: F401 — Vercel detecta `app` automáticamente

# Handler para Vercel
handler = app
