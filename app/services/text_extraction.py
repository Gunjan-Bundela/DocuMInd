from pathlib import Path
from pypdf import PdfReader


def extract_text_from_pdf(file_path: str | Path) -> str:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"PDF file not found: {path}")

    reader = PdfReader(str(path))
    pages_text: list[str] = []

    for page_number, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text() or ""

        if page_text.strip():
            pages_text.append(page_text.strip())

    extracted_text = "\n\n".join(pages_text).strip()

    if not extracted_text:
        raise ValueError("No readable text found in PDF.")

    return extracted_text