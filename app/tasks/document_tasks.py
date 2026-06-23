import asyncio
import uuid

from sqlalchemy import select

from app.celery_app import celery_app
from app.database import AsyncSessionLocal
from app.models import Document, DocumentStatus
from app.services.process_document import extract_and_chunk_pdf


@celery_app.task(name="process_document")
def process_document(document_id: str) -> dict[str, str | int]:
    return asyncio.run(_process_document_async(document_id))


async def _process_document_async(document_id: str) -> dict[str, str | int]:
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(Document).where(Document.id == uuid.UUID(document_id))
        )
        document = result.scalar_one_or_none()

        if document is None:
            return {
                "document_id": document_id,
                "status": "failed",
                "error": "Document not found.",

            }

        try:
            document.status = DocumentStatus.processing
            await db.commit()

            chunks = extract_and_chunk_pdf(document.storage_path)

            document.status = DocumentStatus.ready
            await db.commit()

            return {
                "document_id": document_id,
                "status": "ready",
                "chunks": len(chunks),
            }

        except Exception as exc:
            document.status = DocumentStatus.failed
            document.error_message = str(exc)
            await db.commit()

            return {
                "document_id": document_id,
                "status": "failed",
                "error": str(exc),
            }
        



        