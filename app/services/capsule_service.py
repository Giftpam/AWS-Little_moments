import uuid
from app.models.capsule import Capsule 
from app.exceptions import CapsuleNotFoundError
class CapsuleService:
    def __init__(self,repository):
        self.repository=repository
    def create_capsule(self,creator_id,name,description ,start_date,end_date,cover_image):
        capsule_id = str(uuid.uuid4())
        capsule = Capsule(
            name=name,
            creator_id=creator_id,
            capsule_id=capsule_id,
            description=description,
            start_date=start_date,
            end_date=end_date,
            cover_image=cover_image,
        )
        self.repository.save(capsule)
        return capsule 
    def get_capsule(self,capsule_id):
        capsule=self.repository.get_by_id(capsule_id)
        if capsule is None:
            raise CapsuleNotFoundError(
                f"Capsule with ID {capsule_id} was not found"
            )
        return capsule
