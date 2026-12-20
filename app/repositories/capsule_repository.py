class CapsuleRepository:
    def __init__(self):
        self.capsules={}
    def save(self,capsule):
        self.capsules[capsule.capsule_id]=capsule
        return capsule 
    def get_by_id(self,capsule_id):
        return self.capsules.get(capsule_id)
