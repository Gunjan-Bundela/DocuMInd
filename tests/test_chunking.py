import pytest

from app.services.chunking import chunk_text


def test_chunk_text_returns_chunks():
    text = "This is a test sentence. " * 200

    chunks = chunk_text(text)

    assert len(chunks) > 1
    assert all(isinstance(chunk, str) for chunk in chunks)
    assert all(chunk.strip() for chunk in chunks)


def test_chunk_text_rejects_empty_text():
    with pytest.raises(ValueError, match="Cannot chunk empty text"):
        chunk_text("")
