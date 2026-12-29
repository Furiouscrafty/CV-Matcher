"""Tests for extract.py. Each test creates its own temporary CV file."""

import sys
from pathlib import Path

from docx import Document
from pypdf import PdfWriter

# Let Python find extract.py, in the project folder or in Scripts
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "Scripts")]

from extract import extract_text, open_file  # noqa: E402


def make_pdf(path, text):
    """Write a minimal one-page PDF containing the given text."""
    stream = f"BT /F1 12 Tf 72 720 Td ({text}) Tj ET"
    objects = [
        "<< /Type /Catalog /Pages 2 0 R >>",
        "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        "/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        f"<< /Length {len(stream)} >>\nstream\n{stream}\nendstream",
    ]
    pdf = "%PDF-1.4\n"
    offsets = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf += f"{number} 0 obj\n{body}\nendobj\n"
    xref = len(pdf)
    pdf += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n"
    pdf += "".join(f"{offset:010d} 00000 n \n" for offset in offsets)
    pdf += f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
    pdf += f"startxref\n{xref}\n%%EOF\n"
    path.write_bytes(pdf.encode("ascii"))


def test_reads_pdf(tmp_path):
    path = tmp_path / "cv.pdf"
    make_pdf(path, "Python and SQL")
    assert "Python and SQL" in extract_text(str(path))


def test_reads_docx(tmp_path):
    path = tmp_path / "cv.docx"
    document = Document()
    document.add_paragraph("Python")
    document.add_paragraph("SQL")
    document.save(str(path))
    assert extract_text(str(path)) == "Python\nSQL"


def test_extension_in_capitals(tmp_path):
    path = tmp_path / "CV.PDF"
    make_pdf(path, "Python")
    assert "Python" in extract_text(str(path))


def test_rejects_other_file_types(tmp_path, capsys):
    path = tmp_path / "cv.png"
    path.write_bytes(b"not a cv")
    assert extract_text(str(path)) is None
    assert "PDF or .docx" in capsys.readouterr().out


def test_pdf_with_no_text(tmp_path, capsys):
    path = tmp_path / "blank.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)
    writer.write(str(path))
    assert extract_text(str(path)) is None
    assert "can't read any text" in capsys.readouterr().out


def test_missing_file(tmp_path, capsys):
    path = str(tmp_path / "missing.pdf")
    assert open_file(path) is None
    assert extract_text(path) is None
    assert "does not exist" in capsys.readouterr().out


def test_reads_docx_table(tmp_path):
    path = tmp_path / "table.docx"
    document = Document()
    table = document.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "Python"
    table.cell(0, 1).text = "SQL"
    document.save(str(path))
    text = extract_text(str(path))
    assert "Python" in text and "SQL" in text