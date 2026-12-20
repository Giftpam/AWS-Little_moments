import logging
from datetime import datetime

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel


from app.repositories.capsule_repository import CapsuleRepository
from app.services.bedrock_client import create_story_client_from_env
from app.services.capsule_service import CapsuleService
from app.services.story_service import StoryService
from app.exceptions import CapsuleNotFoundError
from app.routers.memory import router as memory_router




logger = logging.getLogger(__name__)


app = FastAPI(title="Little Moments API")

# Allow the frontend to communicate with the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Memory routes
app.include_router(memory_router)

# Initialize repositories and services
capsule_repository = CapsuleRepository()
capsule_service = CapsuleService(capsule_repository)
story_service = StoryService(create_story_client_from_env())


# Request models
class CapsuleCreateRequest(BaseModel):
    creator_id: str
    name: str
    description: str = ""
    start_date: datetime
    end_date: datetime
    cover_image: str | None = None


class MemoryRequest(BaseModel):
    memories: list[dict]


# Home endpoint
@app.get("/")
def home():
    return {"message": "Welcome to Little Moments API"}


# Create capsule
@app.post("/capsules")
def create_capsule(request: CapsuleCreateRequest):
    try:
        capsule = capsule_service.create_capsule(
            creator_id=request.creator_id,
            name=request.name,
            description=request.description,
            start_date=request.start_date,
            end_date=request.end_date,
            cover_image=request.cover_image
        )

        return {
            "capsule_id": capsule.capsule_id,
            "creator_id": capsule.creator_id,
            "name": capsule.name,
            "description": capsule.description,
            "start_date": capsule.start_date,
            "end_date": capsule.end_date,
            "status": capsule.status,
            "created_at": capsule.created_at,
            "cover_image": capsule.cover_image
        }

    except (ValueError, TypeError) as error:
        raise HTTPException(status_code=400, detail=str(error))


# Retrieve capsule
@app.get("/capsules/{capsule_id}")
def get_capsule(capsule_id: str):
    try:
        capsule = capsule_service.get_capsule(capsule_id)

        return {
            "capsule_id": capsule.capsule_id,
            "creator_id": capsule.creator_id,
            "name": capsule.name,
            "description": capsule.description,
            "start_date": capsule.start_date,
            "end_date": capsule.end_date,
            "status": capsule.status,
            "created_at": capsule.created_at,
            "cover_image": capsule.cover_image
        }

    except CapsuleNotFoundError:
        raise HTTPException(status_code=404, detail="Capsule not found")


# Generate story
@app.post("/capsules/{capsule_id}/wrap")
def generate_wrap(capsule_id: str, request: MemoryRequest):
    try:
        capsule = capsule_service.get_capsule(capsule_id)
        story = story_service.generate_story(
            capsule,
            request.memories
        )

        return {
            "capsule_id": capsule.capsule_id,
            "capsule_name": capsule.name,
            "story": story
        }

    except CapsuleNotFoundError:
        raise HTTPException(status_code=404, detail="Capsule not found")

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception:
        # Unexpected failure: log the details, return a friendly message.
        # Nothing was saved, so the user can simply try again.
        logger.exception("Story generation failed for capsule %s", capsule_id)
        raise HTTPException(
            status_code=500,
            detail="Story generation failed. Please try again.",
        )
