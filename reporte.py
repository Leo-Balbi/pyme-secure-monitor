import io
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle


def generar_pdf_informe(hallazgos: list[dict], activos: list[dict]) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36,
    )
    styles = getSampleStyleSheet()
    elementos = []

    elementos.append(Paragraph("PYME Secure Monitor - Informe de Riesgos", styles["Title"]))
    elementos.append(
        Paragraph(
            f"Fecha de generación: {datetime.now().strftime('%Y-%m-%d %H:%M')} | "
            "Entorno educativo / sistemas autorizados",
            styles["Normal"],
        )
    )
    elementos.append(Spacer(1, 14))

    total_h = len(hallazgos)
    abiertos_h = sum(1 for h in hallazgos if h.get("estado") == "Abierto")
    criticos_h = sum(1 for h in hallazgos if h.get("riesgo") == "Crítico")
    total_a = len(activos)

    resumen_data = [
        ["Activos registrados", "Total hallazgos", "Abiertos", "Riesgo Crítico"],
        [str(total_a), str(total_h), str(abiertos_h), str(criticos_h)],
    ]
    tabla_resumen = Table(resumen_data, colWidths=[125, 125, 125, 125])
    tabla_resumen.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1B2836")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 10),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    elementos.append(tabla_resumen)
    elementos.append(Spacer(1, 18))

    elementos.append(Paragraph("Detalle de Hallazgos", styles["Heading2"]))
    elementos.append(Spacer(1, 8))

    filas_h = [["ID", "Activo", "Riesgo", "Estado", "Descripción"]]
    for h in hallazgos[:40]:
        desc = (h.get("descripcion") or "")[:95]
        filas_h.append(
            [
                str(h.get("id", "")),
                str(h.get("activo", "")),
                str(h.get("riesgo", "")),
                str(h.get("estado", "")),
                desc,
            ]
        )

    tabla_h = Table(filas_h, colWidths=[35, 85, 65, 75, 250], repeatRows=1)
    tabla_h.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
            ]
        )
    )
    elementos.append(tabla_h)

    doc.build(elementos)
    return buffer.getvalue()