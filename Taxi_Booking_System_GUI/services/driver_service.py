from datetime import datetime, timedelta

class DriverService:
    def __init__(self, file_handler):
        self.files = file_handler

    def _interval(self, booking):
        start = datetime.strptime(booking["date"] + " " + booking["time"], "%Y-%m-%d %H:%M")
        end = start + timedelta(minutes=int(booking["duration_minutes"]))
        return start, end

    def is_available(self, driver_id, candidate):
        new_start, new_end = self._interval(candidate)
        for booking in self.files.read("bookings"):
            if (booking.get("driver_id") == driver_id
                    and booking["status"] not in ("Cancelled", "Declined")
                    and booking["booking_id"] != candidate.get("booking_id")):
                old_start, old_end = self._interval(booking)
                if new_start < old_end and old_start < new_end:
                    return False
        return True

    def assign_driver(self, booking_id, driver_id):
        drivers = self.files.read("drivers")
        if not any(d["user_id"] == driver_id for d in drivers):
            raise ValueError("Driver not found.")
        bookings = self.files.read("bookings")
        for booking in bookings:
            if booking["booking_id"] == booking_id:
                if booking["status"] == "Cancelled":
                    raise ValueError("Cannot assign a driver to a cancelled booking.")
                if not self.is_available(driver_id, booking):
                    raise ValueError("This driver has another trip that overlaps.")
                booking["driver_id"] = driver_id
                booking["status"] = "Assigned"
                self.files.write("bookings", bookings)
                return
        raise ValueError("Booking not found.")

    def respond_to_booking(self, booking_id, driver_id, response):
        if response not in ("Accepted", "Declined"):
            raise ValueError("Response must be Accepted or Declined.")
        bookings = self.files.read("bookings")
        for booking in bookings:
            if booking["booking_id"] == booking_id:
                if booking.get("driver_id") != driver_id:
                    raise ValueError("This booking is not assigned to you.")
                if booking["status"] != "Assigned":
                    raise ValueError("You can only respond to a pending assigned booking.")
                booking["status"] = response
                self.files.write("bookings", bookings)
                return booking
        raise ValueError("Booking not found.")

    def driver_trips(self, driver_id):
        return [b for b in self.files.read("bookings")
                if b.get("driver_id") == driver_id and b["status"] != "Cancelled"]
