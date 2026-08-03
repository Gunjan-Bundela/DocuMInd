import tempfile
import uuid
from pathlib import Path

import boto3
from fastapi import UploadFile

from app.config import get_settings


def build_storage_key(document_id: uuid.UUID, filename: str) -> str:
    safe_filename = Path(filename).name
    return f"uploads/{document_id}/{safe_filename}"


def get_s3_client():
    settings = get_settings()

    return boto3.client(
        "s3",
        region_name=settings.aws_region,
        aws_access_key_id=settings.aws_access_key_id or None,
        aws_secret_access_key=settings.aws_secret_access_key or None,
    )


async def save_upload_file(
    file: UploadFile,
    document_id: uuid.UUID,
) -> str:
    settings = get_settings()
    storage_key = build_storage_key(document_id, file.filename or "document.pdf")

    if settings.storage_backend == "s3":
        if not settings.s3_bucket_name:
            raise ValueError("S3_BUCKET_NAME is required when STORAGE_BACKEND=s3.")

        contents = await file.read()

        get_s3_client().put_object(
            Bucket=settings.s3_bucket_name,
            Key=storage_key,
            Body=contents,
            ContentType=file.content_type,
        )

        return f"s3://{settings.s3_bucket_name}/{storage_key}"

    upload_dir = Path(settings.upload_storage_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)

    local_path = (
        upload_dir / f"{document_id}_{Path(file.filename or 'document.pdf').name}"
    )

    contents = await file.read()
    local_path.write_bytes(contents)

    return str(local_path)


def open_stored_file(storage_path: str) -> str:
    settings = get_settings()

    if storage_path.startswith("s3://"):
        if not settings.s3_bucket_name:
            raise ValueError("S3_BUCKET_NAME is required to read from S3.")

        prefix = f"s3://{settings.s3_bucket_name}/"
        storage_key = storage_path.removeprefix(prefix)

        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")

        get_s3_client().download_fileobj(
            settings.s3_bucket_name,
            storage_key,
            temp_file,
        )

        temp_file.close()
        return temp_file.name

    return storage_path
