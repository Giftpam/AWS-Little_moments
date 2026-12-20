from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.memory import Memory
from app.schemas.memory import MemoryResponse

from app.services.storage import save_image, delete_image, get_image_url

from PIL import Image, UnidentifiedImageError
from io import BytesIO




router = APIRouter(tags=["Memories"])


@router.get(
    "/capsules/{capsule_id}/memories",
    response_model=list[MemoryResponse]
)
def get_memories(
    capsule_id: str,
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    if skip < 0 or limit < 1 or limit > 50:
        raise HTTPException(
            status_code=400,
            detail="Invalid pagination values"
        )

    statement = (
        select(Memory)
        .where(Memory.capsule_id == capsule_id)
        .order_by(
            Memory.created_at.desc(),
            Memory.memory_id.desc()
        )
        .offset(skip)
        .limit(limit)
    )

    memories = db.scalars(statement).all()

    return [
        {
            "memory_id": memory.memory_id,
            "capsule_id": memory.capsule_id,
            "contributor_id": memory.contributor_id,
            "caption": memory.caption,
            "image_key": memory.image_key,
            "image_url": get_image_url(memory.image_key),
            "created_at": memory.created_at,
        }
        for memory in memories
    ]







@router.get(
    "/capsules/{capsule_id}/memories/latest",
    response_model=list[MemoryResponse]
)
def get_latest_memories(
    capsule_id: str,
    db: Session = Depends(get_db)
):
    statement = (
        select(Memory)
        .where(Memory.capsule_id == capsule_id)
        .order_by(
            Memory.created_at.desc(),
            Memory.memory_id.desc()
        )
        .limit(10)
    )

    memories = db.scalars(statement).all()

    return [
        {
            "memory_id": memory.memory_id,
            "capsule_id": memory.capsule_id,
            "contributor_id": memory.contributor_id,
            "caption": memory.caption,
            "image_key": memory.image_key,
            "image_url": get_image_url(memory.image_key),
            "created_at": memory.created_at,
        }
        for memory in memories
    ]






@router.post(
    "/capsules/{capsule_id}/memories",
    response_model=MemoryResponse
)
async def upload_memory(
    capsule_id: str,
    contributor_id: str = Form(...),
    caption: str | None = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    allowed_types = ["image/jpeg", "image/png", "image/webp"]

    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Only JPG, PNG and WEBP images are allowed"
        )

    # Read the image and enforce the 10 MB limit
    image_bytes = await file.read(10 * 1024 * 1024 + 1)

    if len(image_bytes) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="Image must be smaller than 10 MB"
        )

    # Verify the actual file signature
    valid_signatures = {
        "image/jpeg": image_bytes.startswith(b"\xff\xd8\xff"),
        "image/png": image_bytes.startswith(b"\x89PNG\r\n\x1a\n"),
        "image/webp": (
            len(image_bytes) >= 12
            and image_bytes.startswith(b"RIFF")
            and image_bytes[8:12] == b"WEBP"
        ),
    }

    if not valid_signatures.get(file.content_type, False):
        raise HTTPException(
            status_code=400,
            detail="File contents do not match the declared image type"
        )

    image_key = None

    try:
        image_key = save_image(image_bytes, file.content_type)

        memory = Memory(
            capsule_id=capsule_id,
            contributor_id=contributor_id,
            caption=caption,
            image_key=image_key
        )

        db.add(memory)
        db.commit()
        db.refresh(memory)

        return {
            "memory_id": memory.memory_id,
            "capsule_id": memory.capsule_id,
            "contributor_id": memory.contributor_id,
            "caption": memory.caption,
            "image_key": memory.image_key,
            "image_url": get_image_url(memory.image_key),
            "created_at": memory.created_at,
        }

    except Exception as error:
        db.rollback()

        if image_key:
            try:
                delete_image(image_key)
            except Exception:
                pass

        raise HTTPException(
            status_code=500,
            detail="Unable to upload memory"
        ) from error

    finally:
        await file.close()








@router.get("/memories/{memory_id}/image")
def get_memory_image(
    memory_id: str,
    db: Session = Depends(get_db)
):
    memory = db.get(Memory, memory_id)

    if not memory:
        raise HTTPException(
            status_code=404,
            detail="Memory not found"
        )

    try:
        image_url = get_image_url(memory.image_key)
        return {"image_url": image_url}

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve image"
        ) from error