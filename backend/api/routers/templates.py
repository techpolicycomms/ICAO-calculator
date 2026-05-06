"""Downloadable CSV/XLSX templates for the upload flow."""
from __future__ import annotations

from io import BytesIO

from fastapi import APIRouter
from fastapi.responses import Response
from openpyxl import Workbook


router = APIRouter(prefix="/v1/templates", tags=["templates"])


CSV_TEMPLATE = (
    "origin,destination,cabin_class,passengers,traveller_id,dept,cost_centre\n"
    "JFK,LHR,Y,1,emp-001,Programmes,CC-100\n"
    "LHR,DXB,J,1,emp-002,Operations,CC-201\n"
    "FRA,SIN,W,2,emp-003,HR,CC-310\n"
)


@router.get("/csv")
def csv_template() -> Response:
    return Response(
        content=CSV_TEMPLATE,
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="icec-template.csv"'},
    )


@router.get("/xlsx")
def xlsx_template() -> Response:
    wb = Workbook()
    ws = wb.active
    ws.title = "flights"
    ws.append(
        ["origin", "destination", "cabin_class", "passengers", "traveller_id", "dept", "cost_centre"]
    )
    ws.append(["JFK", "LHR", "Y", 1, "emp-001", "Programmes", "CC-100"])
    ws.append(["LHR", "DXB", "J", 1, "emp-002", "Operations", "CC-201"])
    ws.append(["FRA", "SIN", "W", 2, "emp-003", "HR", "CC-310"])
    buf = BytesIO()
    wb.save(buf)
    buf.seek(0)
    return Response(
        content=buf.getvalue(),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="icec-template.xlsx"'},
    )
