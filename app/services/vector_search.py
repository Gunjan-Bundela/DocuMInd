import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import DocumentChunk
from app.services.embeddings import generate_embedding


async def search_similar_chunks(
    db: AsyncSession,
    document_id: uuid.UUID,
    question: str,
    limit: int = 5,
) -> list[DocumentChunk]:
    question_embedding = generate_embedding(question)

    result = await db.execute(
        select(DocumentChunk)
        .where(DocumentChunk.document_id == document_id)
        .order_by(DocumentChunk.embedding.cosine_distance(question_embedding))
        .limit(limit)
    )

    return list(result.scalars().all())
