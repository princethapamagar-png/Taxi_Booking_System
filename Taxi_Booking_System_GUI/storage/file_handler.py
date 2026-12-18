import json
from pathlib import Path

class FileHandler:
    def __init__(self):
        self.data_dir = Path(__file__).resolve().parent.parent / "data"
        self.data_dir.mkdir(exist_ok=True)
        self.names = {
            "customers": "customers.txt",
            "drivers": "drivers.txt",
            "admins": "admins.txt",
            "bookings": "bookings.txt"
        }
        for filename in self.names.values():
            (self.data_dir / filename).touch(exist_ok=True)

    def read(self, name):
        path = self.data_dir / self.names[name]
        records = []
        with path.open("r", encoding="utf-8") as file:
            for line in file:
                if line.strip():
                    records.append(json.loads(line))
        return records

    def write(self, name, records):
        path = self.data_dir / self.names[name]
        with path.open("w", encoding="utf-8") as file:
            for record in records:
                file.write(json.dumps(record, ensure_ascii=False) + "\n")

    def append(self, name, record):
        records = self.read(name)
        records.append(record)
        self.write(name, records)
