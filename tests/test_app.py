"""Smoke tests for portfolio routes and PDF generation."""

import re

from app import app


def test_homepage_renders_english_portfolio():
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200

    # Extrae el texto visible sin etiquetas HTML y colapsa espacios/saltos de línea
    visible_text = re.sub(r"<[^>]+>", " ", response.get_data(as_text=True))
    normalized_text = " ".join(visible_text.split())

    assert "Work experience" in normalized_text
    assert "Download Resume" in normalized_text
    assert "Katherine" in normalized_text


def test_resume_download_returns_pdf_attachment():
    client = app.test_client()
    response = client.get("/download-resume")
    assert response.status_code == 200
    assert response.mimetype == "application/pdf"
    assert "attachment" in response.headers.get("Content-Disposition", "")
    assert response.data.startswith(b"%PDF-")
