"""XLSX / PDF / JSON-LD inventory exports.

XLSX layout mirrors the ICEC v6 tabs (presentation, license, info,
passenger air travel emissions, supplementary, charter aircraft,
charter passenger, charter fuel, aircraft list) so it is drop-in
compatible with current Greening-the-Blue reporting.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from ..models import CharterFlight, Flight, Inventory


_HEADER = Font(bold=True, color="FFFFFF")
_HEADER_FILL = PatternFill("solid", fgColor="0F172A")


def render_xlsx(inv: Inventory, flights: list[Flight], charter: list[CharterFlight]) -> bytes:
    wb = Workbook()
    _presentation_tab(wb, inv)
    _license_tab(wb, inv)
    _info_tab(wb, inv)
    _flights_tab(wb, flights)
    _supplementary_tab(wb, flights)
    _charter_tab(wb, charter, "aircraft")
    _charter_tab(wb, charter, "passenger")
    _charter_tab(wb, charter, "fuel")
    _aircraft_list_tab(wb)
    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()


def render_pdf(inv: Inventory, flights: list[Flight]) -> bytes:
    styles = getSampleStyleSheet()
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, title=f"icec-web · {inv.reporting_period}")
    story: list = []
    story.append(Paragraph(f"<b>ICEC v{inv.icec_version} Emissions Report</b>", styles["Title"]))
    story.append(Paragraph(f"Reporting period: {inv.reporting_period}", styles["Normal"]))
    story.append(Spacer(1, 12))
    total = sum(f.co2_kg or 0 for f in flights)
    story.append(Paragraph(f"<b>Total CO₂:</b> {total / 1000:.2f} t", styles["Normal"]))
    story.append(Paragraph(f"<b>Flights:</b> {len(flights)}", styles["Normal"]))
    story.append(Paragraph(f"<b>Methodology:</b> 4-cabin (Y/W/C/F)", styles["Normal"]))
    story.append(Spacer(1, 12))

    top = sorted(flights, key=lambda f: f.co2_kg or 0, reverse=True)[:20]
    if top:
        data = [["Origin", "Dest", "Cabin", "Pax", "CO₂ (kg)"]]
        for f in top:
            data.append([f.origin, f.destination, f.mapped_cabin or "—", f.passengers, f"{f.co2_kg or 0:.0f}"])
        t = Table(data, colWidths=[60, 60, 50, 50, 80])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
        ]))
        story.append(Paragraph("<b>Top 20 routes by CO₂</b>", styles["Heading3"]))
        story.append(t)
        story.append(Spacer(1, 12))

    story.append(Paragraph(
        "<i>Unofficial implementation of ICAO ICEC v6 methodology. "
        "For official UN reporting, consult icao.int.</i>",
        styles["Italic"],
    ))
    doc.build(story)
    return buf.getvalue()


def render_jsonld(inv: Inventory, flights: list[Flight]) -> bytes:
    doc = {
        "@context": [
            "https://www.w3.org/ns/activitystreams",
            {"icec": "https://icec.example/schemas/icec-inventory-v1.json#"},
        ],
        "@type": "icec:Inventory",
        "icec:reporting_period": inv.reporting_period,
        "icec:icec_version": inv.icec_version,
        "icec:methodology": "v6.0-four-cabin",
        "icec:exported_at": datetime.now(timezone.utc).isoformat(),
        "icec:total_co2_kg": sum(f.co2_kg or 0 for f in flights),
        "icec:flights": [
            {
                "icec:row": f.row_number,
                "icec:origin": f.origin,
                "icec:destination": f.destination,
                "icec:cabin": f.mapped_cabin,
                "icec:passengers": f.passengers,
                "icec:distance_km": f.distance_km,
                "icec:co2_kg": f.co2_kg,
            }
            for f in flights
        ],
    }
    return json.dumps(doc, indent=2).encode("utf-8")


# --- XLSX tabs ---------------------------------------------------------

def _heading(ws, row: int, headers: list[str]) -> None:
    for col, h in enumerate(headers, start=1):
        c = ws.cell(row=row, column=col, value=h)
        c.font = _HEADER
        c.fill = _HEADER_FILL
        c.alignment = Alignment(horizontal="left")


def _presentation_tab(wb: Workbook, inv: Inventory) -> None:
    ws = wb.active
    ws.title = "presentation"
    ws["A1"] = "icec-web · Inventory Report"
    ws["A1"].font = Font(bold=True, size=16)
    ws["A3"] = "Reporting period"
    ws["B3"] = inv.reporting_period
    ws["A4"] = "ICEC version"
    ws["B4"] = inv.icec_version
    ws["A5"] = "Status"
    ws["B5"] = inv.status
    ws["A7"] = "Unofficial implementation of ICAO ICEC v6 methodology."
    ws["A8"] = "For official UN reporting, consult icao.int."


def _license_tab(wb: Workbook, _: Inventory) -> None:
    ws = wb.create_sheet("license")
    ws["A1"] = "License"
    ws["A1"].font = Font(bold=True)
    ws["A2"] = "icec-web is licensed under AGPL-3.0-or-later. See LICENSE in the repository."


def _info_tab(wb: Workbook, inv: Inventory) -> None:
    ws = wb.create_sheet("info")
    _heading(ws, 1, ["Field", "Value"])
    rows = [
        ("Reporting period", inv.reporting_period),
        ("ICEC version", inv.icec_version),
        ("Status", inv.status),
        ("Created at", inv.created_at.isoformat()),
        ("Note", inv.note or ""),
    ]
    for i, (k, v) in enumerate(rows, start=2):
        ws.cell(row=i, column=1, value=k)
        ws.cell(row=i, column=2, value=v)


def _flights_tab(wb: Workbook, flights: list[Flight]) -> None:
    ws = wb.create_sheet("passenger air travel emissions")
    _heading(ws, 1, ["Row", "Origin", "Destination", "Raw cabin", "Mapped cabin", "Passengers", "Distance (km)", "CO2 (kg)"])
    for i, f in enumerate(flights, start=2):
        ws.cell(row=i, column=1, value=f.row_number)
        ws.cell(row=i, column=2, value=f.origin)
        ws.cell(row=i, column=3, value=f.destination)
        ws.cell(row=i, column=4, value=f.raw_cabin)
        ws.cell(row=i, column=5, value=f.mapped_cabin)
        ws.cell(row=i, column=6, value=f.passengers)
        ws.cell(row=i, column=7, value=f.distance_km)
        ws.cell(row=i, column=8, value=f.co2_kg)


def _supplementary_tab(wb: Workbook, flights: list[Flight]) -> None:
    ws = wb.create_sheet("supplementary")
    _heading(ws, 1, ["Cabin", "Flights", "Total CO2 (kg)"])
    by_cabin: dict[str, list[Flight]] = {}
    for f in flights:
        by_cabin.setdefault(f.mapped_cabin or "—", []).append(f)
    for i, (k, fs) in enumerate(sorted(by_cabin.items()), start=2):
        ws.cell(row=i, column=1, value=k)
        ws.cell(row=i, column=2, value=len(fs))
        ws.cell(row=i, column=3, value=sum(f.co2_kg or 0 for f in fs))


def _charter_tab(wb: Workbook, charter: list[CharterFlight], mode: str) -> None:
    ws = wb.create_sheet(f"charter {mode}")
    _heading(ws, 1, ["Aircraft", "Origin", "Destination", "Load factor", "Fuel (kg)", "Fuel type", "CO2 (kg)"])
    for i, c in enumerate([c for c in charter if c.mode == mode], start=2):
        ws.cell(row=i, column=1, value=c.aircraft_code)
        ws.cell(row=i, column=2, value=c.origin)
        ws.cell(row=i, column=3, value=c.destination)
        ws.cell(row=i, column=4, value=c.load_factor)
        ws.cell(row=i, column=5, value=c.fuel_kg)
        ws.cell(row=i, column=6, value=c.fuel_type)
        ws.cell(row=i, column=7, value=c.co2_kg)


def _aircraft_list_tab(wb: Workbook) -> None:
    from icec_engine import load_reference_data

    ws = wb.create_sheet("aircraft list")
    _heading(ws, 1, ["IATA", "Name", "Y", "W", "C", "F", "Range (km)"])
    data = load_reference_data()
    for i, ac in enumerate(sorted(data.aircraft.values(), key=lambda a: a.iata), start=2):
        ws.cell(row=i, column=1, value=ac.iata)
        ws.cell(row=i, column=2, value=ac.name)
        ws.cell(row=i, column=3, value=ac.seats_y)
        ws.cell(row=i, column=4, value=ac.seats_w)
        ws.cell(row=i, column=5, value=ac.seats_c)
        ws.cell(row=i, column=6, value=ac.seats_f)
        ws.cell(row=i, column=7, value=ac.max_range_km)
