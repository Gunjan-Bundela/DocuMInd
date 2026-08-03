import uuid
from unittest.mock import AsyncMock, Mock

import pytest
from fastapi import HTTPException

from app.api.routes import documents


class FakeUpload:
    def __init__(self, filename: str, content_type: str, contents: bytes):
        self.filename = filename
        self.content_type = content_type
        self._contents = contents

    async def read(self) -> bytes:
        return self._contents


@pytest.mark.asyncio
async def test_upload_document_creates_record_and_queues_processing(monkeypatch):
    document_id = uuid.uuid4()
    db = Mock()
    db.add = Mock()
    db.commit = AsyncMock()
    queued = Mock()

    monkeypatch.setattr(documents.uuid, "uuid4", lambda: document_id)
    monkeypatch.setattr(
        documents,
        "save_upload_file",
        AsyncMock(return_value="storage/uploads/example.pdf"),
    )
    monkeypatch.setattr(documents.process_document, "delay", queued)

    response = await documents.upload_document(
        FakeUpload("example.pdf", "application/pdf", b"%PDF-1.4"), db
    )

    assert response == {
        "document_id": str(document_id),
        "status": "uploaded",
        "filename": "example.pdf",
    }
    assert db.add.call_args.args[0].storage_path == "storage/uploads/example.pdf"
    db.commit.assert_awaited_once()
    queued.assert_called_once_with(str(document_id))


@pytest.mark.asyncio
async def test_upload_document_rejects_non_pdf():
    with pytest.raises(HTTPException, match="Only PDF uploads") as error:
        await documents.upload_document(
            FakeUpload("notes.txt", "text/plain", b"notes"), Mock()
        )

    assert error.value.status_code == 400
