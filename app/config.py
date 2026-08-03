from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "DocuMind API"
    app_env: str = Field(default="development", validation_alias="APP_ENV")
    debug: bool = Field(default=True, validation_alias="APP_DEBUG")

    storage_backend: str = Field(
        default="local",
        validation_alias="STORAGE_BACKEND",
    )

    aws_region: str = Field(
        default="ap-south-1",
        validation_alias="AWS_REGION",
    )

    s3_bucket_name: str = Field(
        default="",
        validation_alias="S3_BUCKET_NAME",
    )

    aws_access_key_id: str = Field(
        default="",
        validation_alias="AWS_ACCESS_KEY_ID",
    )

    aws_secret_access_key: str = Field(
        default="",
        validation_alias="AWS_SECRET_ACCESS_KEY",
    )

    chat_model: str = Field(
        default="gpt-4.1-mini",
        validation_alias="CHAT_MODEL",
    )

    database_url: str = Field(
        default="postgresql+asyncpg://documind:documind@localhost:15432/documind",
        validation_alias="DATABASE_URL",
    )
    upload_storage_dir: str = Field(
        default="storage/uploads",
        validation_alias="UPLOAD_STORAGE_DIR",
    )
    redis_url: str = Field(
        default="redis://localhost:6379/0",
        validation_alias="REDIS_URL",
    )
    celery_broker_url: str = Field(
        default="redis://localhost:6379/0",
        validation_alias="CELERY_BROKER_URL",
    )
    celery_result_backend: str = Field(
        default="redis://localhost:6379/1",
        validation_alias="CELERY_RESULT_BACKEND",
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    openai_api_key: str = Field(
        default="",
        validation_alias="OPENAI_API_KEY",
    )

    embedding_model: str = Field(
        default="text-embedding-3-small",
        validation_alias="EMBEDDING_MODEL",
    )

    embedding_dimensions: int = Field(
        default=1536,
        validation_alias="EMBEDDING_DIMENSIONS",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
