from datetime import datetime
import uuid

class BookingService:
    def __init__(self, file_handler):
        self.files = file_handler

    def create_booking(self, customer_id, pickup, dropoff, date, time, duration):
        if not all([pickup.strip(), dropoff.strip(), date.strip(), time.strip()]):
            raise ValueError("All journey details are required.")
        try:
            start = datetime.strptime(date + " " + time, "%Y-%m-%d %H:%M")
            duration = int(duration)
            if duration <= 0 or duration > 1440:
                raise ValueError
        except ValueError:
            raise ValueError("Use date YYYY-MM-DD, time HH:MM and duration 1-1440 minutes.")
        if start < datetime.now():
            raise ValueError("The booking must be in the future.")

        booking = {
            "booking_id": "B-" + uuid.uuid4().hex[:8].upper(),
            "customer_id": customer_id,
            "pickup": pickup.strip(),
            "dropoff": dropoff.strip(),
            "date": date,
            "time": time,
            "duration_minutes": duration,
            "status": "Pending",
            "driver_id": None
        }
        self.files.append("bookings", booking)
        return booking

    def customer_bookings(self, customer_id):
        return [b for b in self.files.read("bookings")
                if b["customer_id"] == customer_id]

    def update_booking(self, booking_id, customer_id, pickup, dropoff, date, time, duration):
        bookings = self.files.read("bookings")
        for booking in bookings:
            if booking["booking_id"] == booking_id and booking["customer_id"] == customer_id:
                if booking["status"] == "Cancelled":
                    raise ValueError("A cancelled booking cannot be edited.")
                if booking["driver_id"] is not None:
                    raise ValueError("Ask the administrator before editing an assigned booking.")
                # Reuse validation and date checks without creating a second record.
                if not all([pickup.strip(), dropoff.strip()]):
                    raise ValueError("Pickup and drop-off are required.")
                try:
                    start = datetime.strptime(date + " " + time, "%Y-%m-%d %H:%M")
                    duration = int(duration)
                    if start < datetime.now() or not 0 < duration <= 1440:
                        raise ValueError
                except ValueError:
                    raise ValueError("Enter a future date, valid time and duration from 1 to 1440.")
                booking.update({"pickup": pickup.strip(), "dropoff": dropoff.strip(),
                                "date": date, "time": time, "duration_minutes": duration})
                self.files.write("bookings", bookings)
                return booking
        raise ValueError("Booking not found.")

    def cancel_booking(self, booking_id, customer_id):
        bookings = self.files.read("bookings")
        for booking in bookings:
            if booking["booking_id"] == booking_id and booking["customer_id"] == customer_id:
                if booking["status"] == "Cancelled":
                    raise ValueError("Booking is already cancelled.")
                booking["status"] = "Cancelled"
                self.files.write("bookings", bookings)
                return
        raise ValueError("Booking not found.")
