import datetime 
class Capsule: 
    def __init__(self,capsule_id,creator_id,name,description,start_date,end_date,cover_image):
        if start_date >= end_date:
            raise ValueError("enter a valid timeline")
        if not isinstance(name,str) or not name.strip():
                raise ValueError("not a valid name")
        if not isinstance(capsule_id,str) or not capsule_id.strip():
                raise ValueError("not a valid capsule id")
        if not isinstance(creator_id,str) or not creator_id.strip():
            raise ValueError("not a valid creator id")
        if not isinstance(start_date, datetime.datetime):
            raise TypeError("start_date must be a datetime object")

        if not isinstance(end_date, datetime.datetime):
            raise TypeError("end_date must be a datetime object")

        if start_date.tzinfo is None or start_date.utcoffset() is None:
            raise ValueError("start_date must be timezone-aware")

        if end_date.tzinfo is None or end_date.utcoffset() is None:
            raise ValueError("end_date must be timezone-aware")

        if start_date >= end_date:
            raise ValueError("End date must be later than start date")

        self.capsule_id=capsule_id
        self.creator_id=creator_id
        self.name=name.strip()
        self.description=description
        self.start_date=start_date
        self.end_date=end_date
        self.status='upcoming'
        self.created_at=datetime.datetime.now(datetime.timezone.utc)
        self.cover_image=cover_image

    def update_status(self,current_time):
        if self.status =='closed':
            return
        if current_time < self.start_date:
            self.status="upcoming"
        elif current_time<self.end_date:
            self.status="active"
        else:
            self.status='closed'
    def can_accept_memories(self,current_time):
        return(self.start_date<=current_time<self.end_date) 