import os
import boto3
from pathlib import Path
from uuid import uuid4

STORAGE_BACKEND = os.getenv("STORAGE_BACKEND", "local")
UPLOAD_DIR = Path(os.getenv("LOCAL_UPLOAD_DIR", "uploads"))
BUCKET_NAME = os.getenv("S3_BUCKET_NAME")
AWS_REGION = os.getenv("AWS_REGION", "ap-south-1")
S3_ENDPOINT_URL = os.getenv("S3_ENDPOINT_URL")


def save_image(image_bytes: bytes, content_type: str) -> str:
    extensions = {
        "image/jpeg": ".jpg",
        "image/png": ".png",
        "image/webp": ".webp",
    }

    if content_type not in extensions:
        raise ValueError("Unsupported image type")

    image_key = f"memories/{uuid4()}{extensions[content_type]}"

    if STORAGE_BACKEND == "local":
        file_path = UPLOAD_DIR / image_key
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_bytes(image_bytes)

    elif STORAGE_BACKEND == "s3":
        if not BUCKET_NAME:
            raise RuntimeError("S3_BUCKET_NAME is not configured")

        s3_client = boto3.client(
            "s3",
            region_name=AWS_REGION,
            endpoint_url=S3_ENDPOINT_URL or None,
        )
        s3_client.put_object(
            Bucket=BUCKET_NAME,
            Key=image_key,
            Body=image_bytes,
            ContentType=content_type,
        )

    else:
        raise ValueError("Invalid storage backend")

    return image_key


def delete_image(image_key: str) -> None:
    if STORAGE_BACKEND == "local":
        file_path = UPLOAD_DIR / image_key
        file_path.unlink(missing_ok=True)

    elif STORAGE_BACKEND == "s3" and BUCKET_NAME:
        s3_client = boto3.client(
            "s3",
            region_name=AWS_REGION,
            endpoint_url=S3_ENDPOINT_URL or None,
        )
        s3_client.delete_object(
            Bucket=BUCKET_NAME,
            Key=image_key,
        )


def get_image_url(image_key: str) -> str:
    if STORAGE_BACKEND == "local":
        return f"/uploads/{image_key}"

    elif STORAGE_BACKEND == "s3":
        if not BUCKET_NAME:
            raise RuntimeError("S3_BUCKET_NAME is not configured")

        s3_client = boto3.client(
            "s3",
            region_name=AWS_REGION,
            endpoint_url=S3_ENDPOINT_URL or None,
        )

        return s3_client.generate_presigned_url(
            "get_object",
            Params={
                "Bucket": BUCKET_NAME,
                "Key": image_key,
            },
            ExpiresIn=3600,
        )

    raise ValueError("Invalid storage backend")