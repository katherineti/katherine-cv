"""Accessible, ATS-friendly PDF resume generation."""

from __future__ import annotations

import html
import re
from io import BytesIO
from typing import Any
from urllib.parse import urlparse

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

INK = colors.HexColor("#172235")
MUTED = colors.HexColor("#5B6678")
ACCENT = colors.HexColor("#087E8B")
PALE = colors.HexColor("#EAF4F5")
LINE = colors.HexColor("#DCE3E8")
WHITE = colors.white


def _linkify(text: Any) -> str:
    """Escape plain text and turn embedded URLs into compact PDF links."""
    raw = str(text or "")
    url_pattern = re.compile(r'https?://[^\s<>"\']+', re.IGNORECASE)
    output: list[str] = []
    cursor = 0

    for match in url_pattern.finditer(raw):
        output.append(html.escape(raw[cursor : match.start()]))
        url = match.group(0)
        trailing = ""
        while url and url[-1] in ".,;:!?)":
            trailing = url[-1] + trailing
            url = url[:-1]
        if url:
            parsed = urlparse(url)
            label = parsed.netloc or "Project link"
            output.append(
                f'<link href="{html.escape(url, quote=True)}" '
                f'color="#087E8B"><u>{html.escape(label)}</u></link>'
            )
        output.append(html.escape(trailing))
        cursor = match.end()

    output.append(html.escape(raw[cursor:]))
    return "".join(output).replace("\n", " ")


def _styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "name": ParagraphStyle(
            "ResumeName",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=25,
            leading=29,
            textColor=WHITE,
            alignment=TA_LEFT,
            spaceAfter=2,
        ),
        "role": ParagraphStyle(
            "ResumeRole",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=9,
            leading=13,
            textColor=colors.HexColor("#B9E4E6"),
            tracking=1.2,
            spaceAfter=6,
        ),
        "contact": ParagraphStyle(
            "ResumeContact",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.2,
            leading=12,
            textColor=WHITE,
        ),
        "summary": ParagraphStyle(
            "ResumeSummary",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=9,
            leading=13.2,
            textColor=INK,
            spaceAfter=3,
        ),
        "section": ParagraphStyle(
            "ResumeSection",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=11,
            leading=14,
            textColor=ACCENT,
            spaceBefore=10,
            spaceAfter=5,
            keepWithNext=True,
        ),
        "company": ParagraphStyle(
            "ResumeCompany",
            parent=base["Heading3"],
            fontName="Helvetica-Bold",
            fontSize=9.4,
            leading=12,
            textColor=INK,
            spaceAfter=1,
        ),
        "position": ParagraphStyle(
            "ResumePosition",
            parent=base["Normal"],
            fontName="Helvetica-Oblique",
            fontSize=8.2,
            leading=11,
            textColor=MUTED,
            spaceAfter=3,
        ),
        "date": ParagraphStyle(
            "ResumeDate",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=7.6,
            leading=10,
            textColor=ACCENT,
            alignment=TA_RIGHT,
        ),
        "body": ParagraphStyle(
            "ResumeBody",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=8.3,
            leading=11.5,
            textColor=INK,
            spaceAfter=2,
            bulletIndent=9,
            leftIndent=10,
            firstLineIndent=-7,
            splitLongWords=True,
        ),
        "small": ParagraphStyle(
            "ResumeSmall",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=8,
            leading=11,
            textColor=MUTED,
            spaceAfter=2,
        ),
        "skill": ParagraphStyle(
            "ResumeSkill",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=8,
            leading=11,
            textColor=INK,
        ),
        "footer": ParagraphStyle(
            "ResumeFooter",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=7,
            leading=9,
            textColor=MUTED,
        ),
    }


def _draw_page(canvas: Any, document: Any) -> None:
    canvas.saveState()
    page_width, _ = A4
    canvas.setFillColor(ACCENT)
    canvas.rect(0, 0, 5 * mm, A4[1], fill=1, stroke=0)
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.5)
    canvas.line(18 * mm, 14 * mm, page_width - 17 * mm, 14 * mm)
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(MUTED)
    canvas.drawString(18 * mm, 9 * mm, "KATHERINE GUTIERREZ  |  PROFESSIONAL RESUME")
    canvas.drawRightString(page_width - 17 * mm, 9 * mm, f"PAGE {document.page}")
    canvas.restoreState()


def build_resume_pdf(data: dict[str, Any]) -> BytesIO:
    """Build a clean multi-page PDF from the unchanged data dictionary."""
    buffer = BytesIO()
    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=17 * mm,
        leftMargin=18 * mm,
        topMargin=15 * mm,
        bottomMargin=20 * mm,
        title=f"Resume - {data['first_name']} {data['last_name']}",
        author=f"{data['first_name']} {data['last_name']}",
        subject="Professional resume",
    )
    styles = _styles()
    story: list[Any] = []

    full_name = f"{data['first_name']} {data['last_name']}"
    contact = data.get("contact", {})
    contact_parts = []
    if contact.get("email"):
        email = html.escape(str(contact["email"]))
        contact_parts.append(
            f'<link href="mailto:{email}" color="#FFFFFF"><u>{email}</u></link>'
        )

    raw_phones = contact.get("phone")
    if raw_phones:
        phones = (
            [str(raw_phones).strip()]
            if isinstance(raw_phones, (str, int, float))
            else [str(p).strip() for p in raw_phones if str(p).strip()]
        )
        phone_links = []
        for idx, phone in enumerate(phones):
            escaped_phone = html.escape(phone)
            formatted_phone = re.sub(r"[\s+\-]", "", phone)
            label = f"{escaped_phone} (Alt)" if idx > 0 else escaped_phone
            phone_links.append(
                f'<link href="https://wa.me/{html.escape(formatted_phone, quote=True)}?text=Hello%2C%20Katherine%21%20I%E2%80%99ve%20seen%20your%20resume%20and%20would%20like%20to%20talk%20about%20a%20potential%20project%20or%20opportunity." '
                f'color="#FFFFFF"><u>{label}</u></link>'
            )
        if phone_links:
            contact_parts.append(" / ".join(phone_links))

    header_content = [
        Paragraph(html.escape(full_name), styles["name"]),
        Paragraph("FULL-STACK DEVELOPER", styles["role"]),
        Paragraph(" &nbsp; | &nbsp; ".join(contact_parts), styles["contact"]),
    ]
    header = Table([[header_content]], colWidths=[174 * mm])
    header.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), INK),
                ("BOX", (0, 0), (-1, -1), 0, INK),
                ("LEFTPADDING", (0, 0), (-1, -1), 7 * mm),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7 * mm),
                ("TOPPADDING", (0, 0), (-1, -1), 6 * mm),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6 * mm),
            ]
        )
    )
    story.extend([header, Spacer(1, 5 * mm)])

    story.append(Paragraph("PROFILE", styles["section"]))
    story.append(
        Paragraph(
            _linkify(data.get("description", {}).get("long_description", "")),
            styles["summary"],
        )
    )

    skill_groups = [
        ("Project Management", "Jira, Notion, Trello, Asana"),
        ("Programming languages", "TypeScript, JavaScript, Python, PHP, SQL"),
        ("Frontend", "Angular, Next.js, React, HTML5, CSS3, Bootstrap, Tailwind CSS"),
        (
            "Backend and APIs",
            "NestJS, Node.js, Express, Flask, REST APIs, TypeORM, Drizzle ORM, SQLAlchemy",
        ),
        (
            "Databases and Storage",
            "PostgreSQL, PL/PgSQL, MySQL, SQLite, SQL Server, MongoDB, Amazon DynamoDB.",
        ),
        (
            "Cloud, DevOps, and Deployment",
            "Azure DevOps, AWS (Lambda, S3), Docker, Git, GitHub, CI/CD (GitHub Actions), Vercel, Render.",
        ),
        (
            "Testing and Code Quality",
            "Jest, Karma, Jasmine, Postman, Swagger UI, SonarQube",
        ),
        (
            "Debugging and Monitoring",
            "Chrome DevTools, Angular DevTools, VS Code Debugger, NestJS Logger, Interceptores NestJS/Angular y Exception Filters, Werkzeug Debugger (Flask), Logs de PHP y servidor.",
        ),
        (
            "AI-assisted development",
            "GitHub Copilot, VS Code con IA, Gemini, ChatGPT, Firebase Studio, V0 by Vercel, Lovable, FlutterFlow, Base44, Readdy.",
        ),
        ("CMS / Ecommerce", "Wordpress"),
        ("Design", "Figma"),
    ]
    story.append(Paragraph("TECHNICAL TOOLKIT", styles["section"]))
    skill_rows = []
    for label, value in skill_groups:
        skill_rows.append(
            [
                Paragraph(f"<b>{html.escape(label)}</b>", styles["skill"]),
                Paragraph(html.escape(value), styles["skill"]),
            ]
        )
    skill_table = Table(skill_rows, colWidths=[35 * mm, 139 * mm], hAlign="LEFT")
    skill_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), PALE),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 3 * mm),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3 * mm),
                ("TOPPADDING", (0, 0), (-1, -1), 2 * mm),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2 * mm),
                ("LINEBELOW", (0, 0), (-1, -2), 0.4, WHITE),
            ]
        )
    )
    story.extend([skill_table, Paragraph("PROFESSIONAL EXPERIENCE", styles["section"])])

    experiences = data.get("work_experiencie", {})
    for job in experiences.values():
        company = html.escape(str(job.get("company", "")))
        title = html.escape(str(job.get("job_position", "")))
        period = html.escape(str(job.get("time_period", "")))
        heading = Table(
            [
                [
                    Paragraph(company, styles["company"]),
                    Paragraph(period, styles["date"]),
                ]
            ],
            colWidths=[126 * mm, 48 * mm],
        )
        heading.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                    ("TOPPADDING", (0, 0), (-1, -1), 0),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                ]
            )
        )
        block: list[Any] = [heading, Paragraph(title, styles["position"])]
        for item in job.get("description", []):
            block.append(Paragraph("&#8226; " + _linkify(item), styles["body"]))
        if job.get("contact"):
            contact_text = re.sub(
                r"Sitio web\s*\(visible solo en chile\)",
                "Company website (available in Chile only)",
                str(job["contact"]),
                flags=re.IGNORECASE,
            )
            block.append(
                Paragraph(
                    f"<font color='#5B6678'><b>Contact:</b> {_linkify(contact_text)}</font>",
                    styles["small"],
                )
            )
        block.append(Spacer(1, 2 * mm))
        story.append(KeepTogether(block))

    story.append(Paragraph("EDUCATION", styles["section"]))
    for study in data.get("education", {}).get("studies", []):
        details = (
            f"<b>{html.escape(str(study.get('major', '')))}</b> - "
            f"{html.escape(str(study.get('university', '')))}"
        )
        subdetails = " | ".join(
            html.escape(str(study.get(key, "")))
            for key in ("level", "period", "status")
            if study.get(key)
        )
        story.append(Paragraph(details, styles["company"]))
        story.append(Paragraph(subdetails, styles["small"]))
        story.append(Spacer(1, 1.5 * mm))

    languages = data.get("education", {}).get("languages", {})
    if languages:
        language_text = " &nbsp; | &nbsp; ".join(
            f"<b>{html.escape(str(name))}:</b> {html.escape(str(level))}"
            for name, level in languages.items()
        )
        story.append(Paragraph("LANGUAGES", styles["section"]))
        story.append(Paragraph(language_text, styles["summary"]))

    document.build(story, onFirstPage=_draw_page, onLaterPages=_draw_page)
    buffer.seek(0)
    return buffer
