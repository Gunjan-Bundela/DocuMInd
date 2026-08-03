import uuid
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db_session
from app.models import Document, DocumentStatus
from app.tasks.document_tasks import process_document
from pydantic import BaseModel
from app.services.vector_search import search_similar_chunks
from app.services.qa import answer_question_from_chunks
from app.services.storage import save_upload_file

router = APIRouter(prefix="/documents", tags=["documents"])


@router.get("/{document_id}/status")
async def get_document_status(
    document_id: uuid.UUID,
    db: AsyncSession = Depends(get_db_session),
) -> dict[str, str]:
    result = await db.execute(select(Document).where(Document.id == document_id))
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

    # settings = get_settings()
    # document_id = uuid.uuid4()
    # document_dir = Path(settings.upload_storage_dir) / str(document_id)
    # document_dir.mkdir(parents=True, exist_ok=True)
    # storage_path = document_dir / "original.pdf"
    # file_bytes = await file.read()
    # storage_path.write_bytes(file_bytes)
    document_id = uuid.uuid4()
    storage_path = await save_upload_file(file, document_id)

    document = Document(
        id=document_id,
        original_filename=file.filename or "original.pdf",
        content_type=file.content_type,
        file_size=None,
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


class SearchRequest(BaseModel):
    question: str
    limit: int = 5


@router.post("/{document_id}/search")
async def search_document_chunks(
    document_id: uuid.UUID,
    request: SearchRequest,
    db: AsyncSession = Depends(get_db_session),
):
    chunks = await search_similar_chunks(
        db=db,
        document_id=document_id,
        question=request.question,
        limit=request.limit,
    )

    return {
        "document_id": document_id,
        "question": request.question,
        "chunks": [
            {
                "chunk_index": chunk.chunk_index,
                "content": chunk.content,
            }
            for chunk in chunks
        ],
    }


class AskRequest(BaseModel):
    question: str
    limit: int = 5


@router.post("/{document_id}/ask")
async def ask_document(
    document_id: uuid.UUID,
    request: AskRequest,
    db: AsyncSession = Depends(get_db_session),
):
    chunks = await search_similar_chunks(
        db=db,
        document_id=document_id,
        question=request.question,
        limit=request.limit,
    )

    answer = answer_question_from_chunks(
        question=request.question,
        chunks=chunks,
    )

    return {
        "document_id": document_id,
        "question": request.question,
        "answer": answer,
        "source_chunks": [
            {
                "chunk_index": chunk.chunk_index,
                "content": chunk.content,
            }
            for chunk in chunks
        ],
    }
