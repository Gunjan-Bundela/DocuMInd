from openai import OpenAI

from app.config import get_settings


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    settings = get_settings()

    if not settings.openai_api_key:
        raise ValueError("OPENAI_API_KEY is not configured.")

    if not texts:
        return []

    client = OpenAI(api_key=settings.openai_api_key)

    response = client.embeddings.create(
        model=settings.embedding_model,
        input=texts,
        dimensions=settings.embedding_dimensions,
    )

    return [item.embedding for item in response.data]


def generate_embedding(text: str) -> list[float]:
    if not text.strip():
        raise ValueError("Cannot generate embedding for empty text.")

    response = generate_embeddings([text])

    if not response:
        raise ValueError("Embedding response was empty.")

    return response[0]
