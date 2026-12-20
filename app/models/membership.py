
import datetime


class Membership:
    VALID_ROLES = {"creator", "member"}

    def __init__(self, membership_id, capsule_id, user_id, role, joined_at):

        if not isinstance(membership_id, str) or not membership_id.strip():
            raise ValueError("Invalid membership ID")

        if not isinstance(capsule_id, str) or not capsule_id.strip():
            raise ValueError("Invalid capsule ID")

        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError("Invalid user ID")

        if not isinstance(role, str) or role not in self.VALID_ROLES:
            raise ValueError("Invalid membership role")

        if not isinstance(joined_at, datetime.datetime):
            raise TypeError("joined_at must be a datetime object")

        if joined_at.tzinfo is None or joined_at.utcoffset() is None:
            raise ValueError("joined_at must be timezone-aware")

        self.membership_id = membership_id
        self.capsule_id = capsule_id
        self.user_id = user_id
        self.role = role
        self.joined_at = joined_at
