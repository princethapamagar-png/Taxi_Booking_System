from storage.file_handler import FileHandler
from services.authentication import AuthenticationService
from services.booking_service import BookingService
from services.driver_service import DriverService
import uuid

files = FileHandler()
auth = AuthenticationService(files)
booking_service = BookingService(files)
driver_service = DriverService(files)

def seed_accounts():
    # Demonstration accounts. Change these passwords before any real use.
    if not files.read("admins"):
        files.append("admins", {
            "user_id": "A-001", "username": "admin",
            "password_hash": auth.hash_password("Admin123!"), "role": "admin"
        })
    if not files.read("drivers"):
        files.append("drivers", {
            "user_id": "D-001", "username": "driver1",
            "password_hash": auth.hash_password("Driver123!"),
            "role": "driver", "name": "Demo Driver", "phone": "9800000000"
        })

def show_bookings(bookings):
    if not bookings:
        print("No bookings found.")
        return
    for b in bookings:
        print(f'\nID: {b["booking_id"]} | {b["date"]} {b["time"]}')
        print(f'{b["pickup"]} -> {b["dropoff"]} | {b["duration_minutes"]} minutes')
        print(f'Status: {b["status"]} | Driver: {b.get("driver_id") or "Not assigned"}')

def customer_menu(user):
    while True:
        print("\nCUSTOMER MENU\n1. Book taxi\n2. View bookings\n3. Edit booking\n4. Cancel booking\n5. Logout")
        choice = input("Choose: ").strip()
        try:
            if choice == "1":
                pickup = input("Pickup: ")
                dropoff = input("Drop-off: ")
                date = input("Date (YYYY-MM-DD): ")
                time = input("Time (HH:MM, 24-hour): ")
                duration = input("Estimated duration in minutes: ")
                b = booking_service.create_booking(user["user_id"], pickup, dropoff, date, time, duration)
                print("Booking created. ID:", b["booking_id"])
            elif choice == "2":
                show_bookings(booking_service.customer_bookings(user["user_id"]))
            elif choice == "3":
                show_bookings(booking_service.customer_bookings(user["user_id"]))
                bid = input("Booking ID to edit: ").strip()
                booking_service.update_booking(bid, user["user_id"],
                    input("New pickup: "), input("New drop-off: "),
                    input("New date (YYYY-MM-DD): "), input("New time (HH:MM): "),
                    input("New duration in minutes: "))
                print("Booking updated.")
            elif choice == "4":
                show_bookings(booking_service.customer_bookings(user["user_id"]))
                booking_service.cancel_booking(input("Booking ID to cancel: ").strip(), user["user_id"])
                print("Booking cancelled.")
            elif choice == "5":
                break
            else:
                print("Invalid choice.")
        except (ValueError, KeyError) as error:
            print("Error:", error)

def driver_menu(user):
    while True:
        print("\nDRIVER MENU\n1. View assigned trips\n2. Logout")
        choice = input("Choose: ").strip()
        if choice == "1":
            show_bookings(driver_service.driver_trips(user["user_id"]))
        elif choice == "2":
            break
        else:
            print("Invalid choice.")

def admin_menu(user):
    while True:
        print("\nADMIN MENU\n1. View all bookings\n2. Assign driver\n3. View drivers\n4. Logout")
        choice = input("Choose: ").strip()
        try:
            if choice == "1":
                show_bookings(files.read("bookings"))
            elif choice == "2":
                show_bookings(files.read("bookings"))
                print("\nAvailable drivers:")
                for d in files.read("drivers"):
                    print(d["user_id"], "-", d["name"])
                bid = input("Booking ID: ").strip()
                did = input("Driver ID: ").strip()
                driver_service.assign_driver(bid, did)
                print("Driver assigned successfully.")
            elif choice == "3":
                for d in files.read("drivers"):
                    print(d["user_id"], d["name"], d["username"])
            elif choice == "4":
                break
            else:
                print("Invalid choice.")
        except (ValueError, KeyError) as error:
            print("Error:", error)

def register_customer():
    print("\nCUSTOMER REGISTRATION")
    try:
        customer = auth.register_customer(
            input("Full name: "), input("Address: "), input("Phone: "),
            input("Email: "), input("Username: "), input("Password: ")
        )
        print("Registration successful. Your customer ID is", customer["user_id"])
    except ValueError as error:
        print("Error:", error)

def login():
    role = input("Role (customer/driver/admin): ").strip().lower()
    if role not in ("customer", "driver", "admin"):
        print("Unknown role.")
        return
    username = input("Username: ").strip()
    password = input("Password: ")
    user = auth.login(username, password, role)
    if not user:
        print("Invalid username or password.")
        return
    print("Welcome,", user.get("name", user["username"]))
    if role == "customer":
        customer_menu(user)
    elif role == "driver":
        driver_menu(user)
    else:
        admin_menu(user)

def main():
    seed_accounts()
    while True:
        print("\n===== TAXI BOOKING SYSTEM =====")
        print("1. Customer registration\n2. Login\n3. Exit")
        choice = input("Choose: ").strip()
        if choice == "1":
            register_customer()
        elif choice == "2":
            login()
        elif choice == "3":
            print("Thank you for using the Taxi Booking System.")
            break
        else:
            print("Invalid choice. Try again.")

if __name__ == "__main__":
    main()
