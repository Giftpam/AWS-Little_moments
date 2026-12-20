from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.memory import Memory


class MemoryRepository:

    def __init__(self, db: Session):
        self.db = db

    def save(self, memory: Memory):
        self.db.add(memory)
        self.db.commit()
        self.db.refresh(memory)
        return memory

    def get_by_id(self, memory_id):
        return self.db.get(Memory, memory_id)

    def get_by_capsule(self, capsule_id: str, skip: int = 0, limit: int = 20):
        statement = (
            select(Memory)
            .where(Memory.capsule_id == capsule_id)
            .order_by(Memory.created_at.desc(), Memory.memory_id.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.scalars(statement).all())

    def delete(self, memory: Memory):
        self.db.delete(memory)
        self.db.commit()