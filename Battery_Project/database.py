import sqlite3
from pathlib import Path


class DatabaseManager:

    def __init__(self):
        self.db_path = Path("db/battery_health.db")
        self.db_path.parent.mkdir(exist_ok=True)

        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row

        self.create_tables()
        self.seed_data()

    def create_tables(self):
        cursor = self.conn.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS batteries (
            battery_id TEXT PRIMARY KEY,
            label TEXT,
            chemistry TEXT,
            nominal_capacity_mah REAL
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS readings (
            reading_id INTEGER PRIMARY KEY AUTOINCREMENT,
            battery_id TEXT,
            cycle_count INTEGER,
            capacity_mah REAL,
            voltage_oc REAL,
            voltage_under_load REAL,
            internal_resistance_mohm REAL,
            temperature_c REAL,
            state_of_health REAL,
            state_of_charge REAL,
            timestamp TEXT
        )
        """)

        self.conn.commit()

    # 🔥 NEW CLEAN SEED DATA
    def seed_data(self):
        cursor = self.conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM batteries")
        if cursor.fetchone()[0] > 0:
            return  # already seeded

        batteries = [
            ("BAT-001", "Cell Alpha", "Li-Ion", 3000),
            ("BAT-002", "Cell Beta", "Li-Ion", 3200),
            ("BAT-003", "Cell Gamma", "Li-Ion", 2800),
        ]

        cursor.executemany("INSERT INTO batteries VALUES (?, ?, ?, ?)", batteries)

        import random

        for b in batteries:
            battery_id = b[0]

            for i in range(200):
                # 🔥 each battery behaves differently
                base = 1 - (i * random.uniform(0.001, 0.003))

                self.conn.execute("""
                INSERT INTO readings (
                    battery_id, cycle_count, capacity_mah,
                    voltage_oc, voltage_under_load,
                    internal_resistance_mohm, temperature_c,
                    state_of_health, state_of_charge, timestamp
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
                """, (
                    battery_id,
                    i,
                    b[3] * base,
                    3.7 + random.uniform(-0.05, 0.05),
                    3.5 + random.uniform(-0.05, 0.05),
                    20 + i * random.uniform(0.05, 0.15),
                    25 + random.uniform(-5, 5),
                    base,
                    random.uniform(0.3, 1.0)
                ))

        self.conn.commit()

    def add_battery(self, battery_id, label, chemistry, capacity):
        try:
            self.conn.execute(
                "INSERT INTO batteries VALUES (?, ?, ?, ?)",
                (battery_id, label, chemistry, capacity)
            )
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    def add_reading(self, **kwargs):
        self.conn.execute("""
        INSERT INTO readings (
            battery_id, cycle_count, capacity_mah,
            voltage_oc, voltage_under_load,
            internal_resistance_mohm, temperature_c,
            state_of_health, state_of_charge, timestamp
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
        """, (
            kwargs["battery_id"],
            kwargs["cycle_count"],
            kwargs["capacity_mah"],
            kwargs["voltage_oc"],
            kwargs["voltage_under_load"],
            kwargs["internal_resistance_mohm"],
            kwargs["temperature_c"],
            kwargs["state_of_health"],
            kwargs["state_of_charge"]
        ))

        self.conn.commit()

    def get_all_batteries(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM batteries")
        return [dict(row) for row in cursor.fetchall()]

    def get_all_readings(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM readings")
        return [dict(row) for row in cursor.fetchall()]