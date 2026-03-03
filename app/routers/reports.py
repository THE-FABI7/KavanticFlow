"""
routers/reports.py — mismo comportamiento con JWT.
"""
from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse, RedirectResponse
from app.services import report_service
from app.dependencies import require_auth
import io

router = APIRouter(prefix="/reports")


@router.get("/csv")
async def download_csv(request: Request):
    if not require_auth(request):
        return RedirectResponse("/login", status_code=302)
    csv_content = report_service.generate_csv()
    return StreamingResponse(
        iter([csv_content]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=kavanticflow_report.csv"},
    )


@router.get("/pdf")
async def download_pdf(request: Request):
    if not require_auth(request):
        return RedirectResponse("/login", status_code=302)
    pdf_bytes = report_service.generate_pdf()
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=kavanticflow_report.pdf"},
    )
