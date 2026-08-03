from unittest.mock import Mock

import pytest

from app.services import text_extraction


def test_extract_text_from_pdf_combines_readable_pages(monkeypatch, tmp_path):
    pdf_path = tmp_path / "document.pdf"
    pdf_path.write_bytes(b"placeholder")
    reader = Mock()
    reader.pages = [
        Mock(extract_text=Mock(return_value="First page")),
        Mock(extract_text=Mock(return_value="  ")),
        Mock(extract_text=Mock(return_value="Second page")),
    ]
    monkeypatch.setattr(text_extraction, "PdfReader", Mock(return_value=reader))

    assert text_extraction.extract_text_from_pdf(pdf_path) == "First page\n\nSecond page"


def test_extract_text_from_pdf_rejects_unreadable_pdf(monkeypatch, tmp_path):
    pdf_path = tmp_path / "empty.pdf"
    pdf_path.write_bytes(b"placeholder")
    reader = Mock()
    reader.pages = [Mock(extract_text=Mock(return_value=""))]
    monkeypatch.setattr(text_extraction, "PdfReader", Mock(return_value=reader))

    with pytest.raises(ValueError, match="No readable text"):
        text_extraction.extract_text_from_pdf(pdf_path)
