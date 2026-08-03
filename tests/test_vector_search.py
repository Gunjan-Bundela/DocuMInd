import uuid
from unittest.mock import AsyncMock, Mock

import pytest

from app.services import vector_search


@pytest.mark.asyncio
async def test_vector_search_embeds_question_and_scopes_query_to_document(monkeypatch):
    document_id = uuid.uuid4()
    chunks = [Mock(chunk_index=0, content="Relevant text")]
    result = Mock()
    result.scalars.return_value.all.return_value = chunks
    db = Mock()
    db.execute = AsyncMock(return_value=result)
    embedding = [0.1] * 1536

    monkeypatch.setattr(vector_search, "generate_embedding", Mock(return_value=embedding))

    found = await vector_search.search_similar_chunks(
        db=db,
        document_id=document_id,
        question="What is this document about?",
        limit=3,
    )

    assert found == chunks
    vector_search.generate_embedding.assert_called_once_with(
        "What is this document about?"
    )
    statement = str(db.execute.call_args.args[0])
    assert "document_chunks.document_id" in statement
    assert "LIMIT" in statement
