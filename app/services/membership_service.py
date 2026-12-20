
import uuid
import datetime

from app.models.membership import Membership
from app.exceptions import CapsuleNotFoundError


class MembershipService:
    def __init__(self, membership_repository, capsule_repository):
        self.membership_repository = membership_repository
        self.capsule_repository = capsule_repository

    def add_member(self, capsule_id, user_id, role="member"):
        # Verify that the capsule exists
        capsule = self.capsule_repository.get_by_id(capsule_id)

        if capsule is None:
            raise CapsuleNotFoundError("Capsule not found")

        # Do not allow joining a closed capsule
        if capsule.status == "closed":
            raise ValueError("Cannot join a closed capsule")

        # Prevent duplicate membership
        existing_members = self.membership_repository.get_by_capsule(capsule_id)

        for member in existing_members:
            if member.user_id == user_id:
                raise ValueError("User is already a member of this capsule")

        # Create membership
        membership = Membership(
            membership_id=str(uuid.uuid4()),
            capsule_id=capsule_id,
            user_id=user_id,
            role=role,
            joined_at=datetime.datetime.now(datetime.timezone.utc)
        )

        return self.membership_repository.save(membership)

    def get_capsule_members(self, capsule_id):
        capsule = self.capsule_repository.get_by_id(capsule_id)

        if capsule is None:
            raise CapsuleNotFoundError("Capsule not found")

        return self.membership_repository.get_by_capsule(capsule_id)
 
    def get_user_memberships(self, user_id):
        return self.membership_repository.get_by_user(user_id)