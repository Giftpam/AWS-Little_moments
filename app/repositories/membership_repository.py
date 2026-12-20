class Membership_Repository:
    def __init__(self):
        self.membership_repository={}
    def save(self,membership):
        self.membership_repository[membership.membership_id]=membership
        return membership 
    def get_by_id(self,membership_id):
        return self.membership_repository.get(membership_id)
    def get_by_capsule(self,capsule_id):
        return [membership
                for membership in self.membership_repository.values()
                if membership.capsule_id==capsule_id
        ]
    def get_by_user(self,user_id):
        return [
            membership 
            for membership in self.membership_repository.values()
            if membership.user_id == user_id
        ]
        
