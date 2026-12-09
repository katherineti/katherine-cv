"""Flask application for Katherine Gutierrez's professional resume portfolio."""

from __future__ import annotations

import os
import re
import unicodedata
from pathlib import Path
from typing import Any

from flask import Flask, Response, render_template, send_file

from data import data_dict
from resume_pdf import build_resume_pdf

BASE_DIR = Path(__file__).resolve().parent


def create_app() -> Flask:
    """Create and configure the Flask application."""
    app = Flask(
        __name__,
        template_folder=str(BASE_DIR / "templates"),
        static_folder=str(BASE_DIR / "static"),
    )
    app.config.update(
        TEMPLATES_AUTO_RELOAD=os.getenv("FLASK_DEBUG", "0") == "1",
        SEND_FILE_MAX_AGE_DEFAULT=3600,
    )

    @app.template_filter("english_copy")
    def english_copy(value: Any) -> str:
        """Translate a legacy Spanish contact label without changing data.py."""
        text = str(value or "")
        return re.sub(
            r"Sitio web\s*\(visible solo en chile\)",
            "Company website (available in Chile only)",
            text,
            flags=re.IGNORECASE,
        )

    @app.get("/")
    def index() -> str:
        return render_template("index.html", data=data_dict)

    @app.get("/download-resume")
    def download_resume() -> Response:
        """Generate and return a fresh PDF resume using the source data."""
        pdf_buffer = build_resume_pdf(data_dict)
        pdf_buffer.seek(0)
        full_name = f"{data_dict['first_name']} {data_dict['last_name']}"
        ascii_name = (
            unicodedata.normalize("NFKD", full_name)
            .encode("ascii", "ignore")
            .decode("ascii")
        )
        filename = (
            f"resume-{re.sub(r'[^a-z0-9]+', '-', ascii_name.lower()).strip('-')}.pdf"
        )
        return send_file(
            pdf_buffer,
            mimetype="application/pdf",
            as_attachment=True,
            download_name=filename,
            max_age=0,
        )

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "5000")),
        debug=os.getenv("FLASK_DEBUG", "0") == "1",
    )
