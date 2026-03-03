"""
services/report_service.py
Generación de reportes CSV y PDF.
"""
import csv
import io
from datetime import datetime
from typing import List
from app.repositories import json_repo


def _enrich_tasks(tasks: list) -> list:
    """Agrega nombre de usuario a cada tarea."""
    users = {u["id"]: u["full_name"] for u in json_repo.get_all_users()}
    enriched = []
    for t in tasks:
        row = dict(t)
        row["assigned_name"] = users.get(t.get("assigned_to", ""), "Sin asignar")
        row["creator_name"]  = users.get(t.get("creator_id", ""), "Desconocido")
        enriched.append(row)
    return enriched


def generate_csv() -> str:
    """Retorna string CSV con todas las tareas."""
    tasks = _enrich_tasks(json_repo.get_all_tasks())
    output = io.StringIO()
    fields = ["id", "title", "status", "priority", "assigned_name",
              "creator_name", "created_at", "due_date", "completed_at", "description"]
    writer = csv.DictWriter(output, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(tasks)
    return output.getvalue()


def generate_pdf() -> bytes:
    """Retorna bytes de un PDF con el reporte de tareas."""
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib import colors
    from reportlab.platypus import (SimpleDocTemplate, Table, TableStyle,
                                    Paragraph, Spacer)
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import cm

    tasks = _enrich_tasks(json_repo.get_all_tasks())
    buffer = io.BytesIO()

    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4),
                            leftMargin=1*cm, rightMargin=1*cm,
                            topMargin=1.5*cm, bottomMargin=1*cm)
    styles = getSampleStyleSheet()
    story  = []

    # Título
    story.append(Paragraph("TaskFlow — Reporte de Tareas",
                            styles["Title"]))
    story.append(Paragraph(f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M')}",
                            styles["Normal"]))
    story.append(Spacer(1, 0.5*cm))

    # Tabla
    headers = ["Título", "Estado", "Prioridad", "Asignado a",
               "Creado por", "Fecha límite", "Completado"]
    data = [headers]
    priority_colors = {"Alta": colors.HexColor("#fee2e2"),
                       "Media": colors.HexColor("#fef9c3"),
                       "Baja": colors.HexColor("#dcfce7")}

    row_colors = []
    for i, t in enumerate(tasks, start=1):
        data.append([
            t["title"][:40],
            t["status"],
            t["priority"],
            t["assigned_name"],
            t["creator_name"],
            t.get("due_date") or "—",
            t.get("completed_at", "")[:10] if t.get("completed_at") else "—",
        ])
        color = priority_colors.get(t["priority"], colors.white)
        row_colors.append(("BACKGROUND", (0, i), (-1, i), color))

    table = Table(data, colWidths=[6*cm, 2.5*cm, 2*cm, 3*cm, 3*cm, 2.5*cm, 2.5*cm])
    style = TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4f46e5")),
        ("TEXTCOLOR",  (0, 0), (-1, 0), colors.white),
        ("FONTNAME",   (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",   (0, 0), (-1, 0), 10),
        ("FONTSIZE",   (0, 1), (-1, -1), 8),
        ("GRID",       (0, 0), (-1, -1), 0.5, colors.HexColor("#e5e7eb")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f9fafb")]),
        ("VALIGN",     (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ] + row_colors)
    table.setStyle(style)
    story.append(table)

    doc.build(story)
    return buffer.getvalue()
