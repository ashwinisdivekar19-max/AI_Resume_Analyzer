# report_generator.py
import os
from datetime import datetime
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors

OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def generate_pdf_report(extracted, ats_score, missing, matched):
    """
    extracted: dict from extract_info
    ats_score: int
    missing: list
    matched: list
    Returns filepath of generated PDF
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"Resume_Report_{timestamp}.pdf"
    path = os.path.join(OUTPUT_DIR, filename)

    doc = SimpleDocTemplate(path, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("AI Resume Analyzer — ATS Report", styles["Title"]))
    story.append(Spacer(1, 12))

    story.append(Paragraph(f"<b>Name:</b> {extracted.get('name')}", styles["Normal"]))
    story.append(Paragraph(f"<b>Email:</b> {extracted.get('email')}", styles["Normal"]))
    story.append(Paragraph(f"<b>Phone:</b> {extracted.get('phone')}", styles["Normal"]))
    story.append(Spacer(1, 12))

    story.append(Paragraph(f"<b>ATS Score:</b> {ats_score}%", styles["Heading2"]))
    story.append(Spacer(1, 12))

    data = [
        ["Detected Skills", ", ".join(extracted.get("skills", [])) or "None"],
        ["Matched Skills", ", ".join(matched) or "None"],
        ["Missing Skills", ", ".join(missing) or "None"]
    ]
    table = Table(data, colWidths=[140, 360])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("BOX", (0, 0), (-1, -1), 0.5, colors.grey),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
    ]))
    story.append(table)
    story.append(Spacer(1, 18))

    story.append(Paragraph("<b>Resume Extract (short):</b>", styles["Heading3"]))
    raw = extracted.get("raw_text", "")
    short = raw.strip()[:1500]  # avoid huge PDF
    story.append(Paragraph(short.replace("\n", "<br/>"), styles["Normal"]))

    doc.build(story)
    return path
