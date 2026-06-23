import uuid
from pathlib import Path
from app.tasks.document_tasks import process_document
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.config import get_settings
from app.database import get_db_session
from app.models import Document, DocumentStatus
from sqlalchemy import select

router = APIRouter(prefix="/documents", tags=["documents"])

@router.get("/{document_id}/status")
async def get_document_status(
    document_id: uuid.UUID,
    db: AsyncSession = Depends(get_db_session),
) -> dict[str, str]:
    result = await db.execute(
        select(Document).where(Document.id == document_id)
    )
    document = result.scalar_one_or_none()

    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found.",
        )

    return {
        "document_id": str(document.id),
        "status": document.status.value,
        "filename": document.original_filename,
    }

@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db_session),
) -> dict[str, str]:
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF uploads are supported right now.",
        )

    settings = get_settings()
    document_id = uuid.uuid4()

    document_dir = Path(settings.upload_storage_dir) / str(document_id)
    document_dir.mkdir(parents=True, exist_ok=True)

    storage_path = document_dir / "original.pdf"

    file_bytes = await file.read()
    storage_path.write_bytes(file_bytes)

    document = Document(
        id=document_id,
        original_filename=file.filename or "original.pdf",
        content_type=file.content_type,
        file_size=len(file_bytes),
        storage_path=str(storage_path),
        status=DocumentStatus.uploaded,
    )

    db.add(document)
    await db.commit()
    process_document.delay(str(document.id))
    return {
        "document_id": str(document.id),
        "status": document.status.value,
        "filename": document.original_filename,
    }