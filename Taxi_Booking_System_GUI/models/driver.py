from models.user import User

class Driver(User):
    def __init__(self, user_id, username, password_hash, name, phone):
        super().__init__(user_id, username, password_hash, "driver")
        self.name = name
        self.phone = phone
