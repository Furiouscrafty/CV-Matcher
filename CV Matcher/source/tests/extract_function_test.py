"""Tests for extract.py. Each test creates its own temporary CV file."""

# Test functions return nothing: a test passes if every assert is true
# and no error is raised.
# tmp_path is a temporary folder that pytest creates for each test.
# capsys captures anything printed, so a test can check error messages.

import sys
from pathlib import Path

from docx import Document
from pypdf import PdfWriter

# Let Python find extract.py, in the project folder or in Scripts
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "Scripts")]

from extract import extract_text, open_file  # noqa: E402


# Helper, not a test. Writes a one-page PDF containing `text` to `path`.
# Returns nothing. The text shouldn't contain brackets or backslashes.
def make_pdf(path, text):
    """Write a minimal one-page PDF containing the given text."""
    # PDF instructions: use font F1 at size 12 and draw the text
    stream = f"BT /F1 12 Tf 72 720 Td ({text}) Tj ET"
    # The building blocks of a PDF: catalog, page list, page, font, content
    objects = [
        "<< /Type /Catalog /Pages 2 0 R >>",
        "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        "/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        f"<< /Length {len(stream)} >>\nstream\n{stream}\nendstream",
    ]
    pdf = "%PDF-1.4\n"
    # Number each object and remember where it starts in the file
    offsets = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf += f"{number} 0 obj\n{body}\nendobj\n"
    # The cross-reference table lists those positions for PDF readers
    xref = len(pdf)
    pdf += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n"
    pdf += "".join(f"{offset:010d} 00000 n \n" for offset in offsets)
    pdf += f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
    pdf += f"startxref\n{xref}\n%%EOF\n"
    path.write_bytes(pdf.encode("ascii"))


# Checks that text is extracted from a PDF
def test_reads_pdf(tmp_path):
    path = tmp_path / "cv.pdf"
    make_pdf(path, "Python and SQL")
    assert "Python and SQL" in extract_text(str(path))


# Checks that Word paragraphs come back joined by new lines
def test_reads_docx(tmp_path):
    path = tmp_path / "cv.docx"
    document = Document()
    document.add_paragraph("Python")
    document.add_paragraph("SQL")
    document.save(str(path))
    assert extract_text(str(path)) == "Python\nSQL"


# Checks that a capital extension (.PDF) is still accepted
def test_extension_in_capitals(tmp_path):
    path = tmp_path / "CV.PDF"
    make_pdf(path, "Python")
    assert "Python" in extract_text(str(path))


# Checks that a .png returns None and prints an error
def test_rejects_other_file_types(tmp_path, capsys):
    path = tmp_path / "cv.png"
    path.write_bytes(b"not a cv")
    assert extract_text(str(path)) is None
    assert "PDF or .docx" in capsys.readouterr().out


# Checks that a blank PDF returns None and prints an error
def test_pdf_with_no_text(tmp_path, capsys):
    path = tmp_path / "blank.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)
    writer.write(str(path))
    assert extract_text(str(path)) is None
    assert "can't read any text" in capsys.readouterr().out


# Checks that a missing file returns None from both functions
def test_missing_file(tmp_path, capsys):
    path = str(tmp_path / "missing.pdf")
    assert open_file(path) is None
    assert extract_text(path) is None
    assert "does not exist" in capsys.readouterr().out


# Checks that text inside a Word table is extracted
def test_reads_docx_table(tmp_path):
    path = tmp_path / "table.docx"
    document = Document()
    table = document.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "Python"
    table.cell(0, 1).text = "SQL"
    document.save(str(path))
    text = extract_text(str(path))
    assert "Python" in text and "SQL" in text


# Folder holding the made-up CVs you created yourself
DATA = Path(__file__).parent / "data"


# Checks that your own sample PDF can be read and mentions Python
def test_real_pdf():
    text = extract_text(str(DATA / "sample_cv.pdf"))
    assert text is not None
    assert "Python" in text


# Checks that your own sample Word file can be read and mentions Python
def test_real_docx():
    text = extract_text(str(DATA / "sample_cv.docx"))
    assert text is not None
    assert "Python" in text
    assert "PostgreSQL" in text


# Checks that the second sample CV can be read in both formats
def test_business_cv():
    for name in ("sample_cv_2.pdf", "sample_cv_2.docx"):
        text = extract_text(str(DATA / name))
        assert text is not None
        assert "Excel" in text
