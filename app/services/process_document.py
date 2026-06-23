from pathlib import Path

from app.services.text_extraction import extract_text_from_pdf
from app.services.chunking import chunk_text


def extract_and_chunk_pdf(file_path: str | Path) -> list[str]:
    text = extract_text_from_pdf(file_path)
    chunks = chunk_text(text)

    return chunks
