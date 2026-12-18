from models.user import User

class Customer(User):
    def __init__(self, user_id, username, password_hash, name, address, phone, email):
        super().__init__(user_id, username, password_hash, "customer")
        self.name = name
        self.address = address
        self.phone = phone
        self.email = email
