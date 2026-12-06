"""PDF generator tests."""

from data import data_dict
from resume_pdf import build_resume_pdf


def test_resume_pdf_is_generated_from_resume_data():
    pdf = build_resume_pdf(data_dict)
    assert pdf.read(5) == b"%PDF-"
    assert pdf.getbuffer().nbytes > 5_000
