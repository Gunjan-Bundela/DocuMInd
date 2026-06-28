from openai import OpenAI

from app.config import get_settings
from app.models import DocumentChunk


def answer_question_from_chunks(
    question: str,
    chunks: list[DocumentChunk],
) -> str:
    settings = get_settings()

    if not settings.openai_api_key:
        raise ValueError("OPENAI_API_KEY is not configured.")

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    if not chunks:
        return "I could not find relevant content in this document to answer that question."

    context = "\n\n".join(
        f"Source chunk {chunk.chunk_index}:\n{chunk.content}" for chunk in chunks
    )

    client = OpenAI(api_key=settings.openai_api_key)
    response = client.chat.completions.create(
        model=settings.chat_model,
        messages=[
            {
                "role": "system",
                "content": (
                    "Answer the user's question using only the provided document "
                    "chunks. If the answer is not present in the chunks, say that "
                    "the document content does not contain enough information."
                ),
            },
            {
                "role": "user",
                "content": f"Document chunks:\n{context}\n\nQuestion: {question}",
            },
        ],
        temperature=0,
    )

    answer = response.choices[0].message.content
    if not answer:
        raise ValueError("Question answering response was empty.")

    return answer
