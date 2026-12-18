import hashlib
import uuid

class AuthenticationService:
    def __init__(self, file_handler):
        self.files = file_handler

    @staticmethod
    def hash_password(password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def register_customer(self, name, address, phone, email, username, password):
        customers = self.files.read("customers")
        if any(c["username"].lower() == username.lower() for c in customers):
            raise ValueError("That username is already registered.")
        if not all([name.strip(), address.strip(), phone.strip(), email.strip(),
                    username.strip(), password]):
            raise ValueError("All fields are required.")
        customer = {
            "user_id": "C-" + uuid.uuid4().hex[:8].upper(),
            "username": username.strip(),
            "password_hash": self.hash_password(password),
            "role": "customer",
            "name": name.strip(),
            "address": address.strip(),
            "phone": phone.strip(),
            "email": email.strip()
        }
        self.files.append("customers", customer)
        return customer

    def login(self, username, password, role):
        records = self.files.read(role + "s" if role != "admin" else "admins")
        password_hash = self.hash_password(password)
        for record in records:
            if (record["username"].lower() == username.lower()
                    and record["password_hash"] == password_hash):
                return record
        return None
