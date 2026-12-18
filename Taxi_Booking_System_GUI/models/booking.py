class Booking:
    def __init__(self, booking_id, customer_id, pickup, dropoff, date, time,
                 duration_minutes, status="Pending", driver_id=None):
        self.booking_id = booking_id
        self.customer_id = customer_id
        self.pickup = pickup
        self.dropoff = dropoff
        self.date = date
        self.time = time
        self.duration_minutes = int(duration_minutes)
        self.status = status
        self.driver_id = driver_id

    def to_dict(self):
        return {
            "booking_id": self.booking_id,
            "customer_id": self.customer_id,
            "pickup": self.pickup,
            "dropoff": self.dropoff,
            "date": self.date,
            "time": self.time,
            "duration_minutes": self.duration_minutes,
            "status": self.status,
            "driver_id": self.driver_id
        }
