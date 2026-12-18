import tempfile
import unittest
from pathlib import Path
from storage.file_handler import FileHandler
from services.authentication import AuthenticationService
from services.booking_service import BookingService
from services.driver_service import DriverService

class TaxiSystemTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.files = FileHandler()
        self.files.data_dir = Path(self.temp.name)
        self.files.data_dir.mkdir(exist_ok=True)
        for name in self.files.names.values():
            (self.files.data_dir / name).touch()
        self.auth = AuthenticationService(self.files)
        self.bookings = BookingService(self.files)
        self.drivers = DriverService(self.files)

    def tearDown(self):
        self.temp.cleanup()

    def test_customer_registration_and_login(self):
        customer = self.auth.register_customer(
            "Test Person", "Kathmandu", "9800000000",
            "test@example.com", "testuser", "Password123"
        )
        logged_in = self.auth.login("testuser", "Password123", "customer")
        self.assertEqual(customer["user_id"], logged_in["user_id"])

    def test_duplicate_username_rejected(self):
        self.auth.register_customer("A", "B", "1", "a@b.com", "same", "pass")
        with self.assertRaises(ValueError):
            self.auth.register_customer("C", "D", "2", "c@d.com", "same", "pass")

    def _add_driver_and_booking(self):
        self.files.append("drivers", {"user_id": "D-TEST", "username": "driver",
                                      "password_hash": "x", "role": "driver"})
        booking = {
            "booking_id": "B-TEST", "customer_id": "C-TEST",
            "pickup": "A", "dropoff": "B", "date": "2099-01-01",
            "time": "10:00", "duration_minutes": 60,
            "status": "Pending", "driver_id": None
        }
        self.files.append("bookings", booking)
        self.drivers.assign_driver("B-TEST", "D-TEST")
        return booking

    def test_driver_can_accept_assigned_booking(self):
        self._add_driver_and_booking()
        result = self.drivers.respond_to_booking("B-TEST", "D-TEST", "Accepted")
        self.assertEqual(result["status"], "Accepted")
        self.assertEqual(self.files.read("bookings")[0]["status"], "Accepted")

    def test_driver_can_decline_assigned_booking(self):
        self._add_driver_and_booking()
        result = self.drivers.respond_to_booking("B-TEST", "D-TEST", "Declined")
        self.assertEqual(result["status"], "Declined")

    def test_driver_cannot_respond_to_another_drivers_booking(self):
        self._add_driver_and_booking()
        with self.assertRaises(ValueError):
            self.drivers.respond_to_booking("B-TEST", "D-OTHER", "Accepted")

if __name__ == "__main__":
    unittest.main()
