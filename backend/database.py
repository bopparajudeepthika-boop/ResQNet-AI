import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("resqnet.db")


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with connect() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS warehouses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            location TEXT NOT NULL,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS disasters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            location TEXT NOT NULL,
            disaster_type TEXT NOT NULL,
            severity TEXT NOT NULL,
            affected_population INTEGER NOT NULL CHECK(affected_population >= 0),
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            status TEXT NOT NULL DEFAULT 'Active',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS weather_conditions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            disaster_id INTEGER,
            location TEXT NOT NULL,
            rainfall_mm REAL NOT NULL,
            wind_speed_kph REAL NOT NULL,
            flood_risk TEXT NOT NULL,
            classification TEXT NOT NULL,
            description TEXT NOT NULL,
            is_simulated INTEGER NOT NULL DEFAULT 1,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(disaster_id) REFERENCES disasters(id)
        );
        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT NOT NULL,
            quantity INTEGER NOT NULL CHECK(quantity >= 0),
            unit TEXT NOT NULL,
            warehouse_id INTEGER NOT NULL,
            minimum_stock INTEGER NOT NULL CHECK(minimum_stock >= 0),
            FOREIGN KEY(warehouse_id) REFERENCES warehouses(id)
        );
        CREATE TABLE IF NOT EXISTS vehicles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_code TEXT NOT NULL UNIQUE,
            vehicle_type TEXT NOT NULL,
            driver_name TEXT NOT NULL,
            capacity INTEGER NOT NULL CHECK(capacity >= 0),
            current_location TEXT NOT NULL,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            availability TEXT NOT NULL DEFAULT 'Available',
            status TEXT NOT NULL DEFAULT 'Available'
        );
        CREATE TABLE IF NOT EXISTS relief_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            disaster_id INTEGER,
            location TEXT NOT NULL,
            affected_people INTEGER NOT NULL CHECK(affected_people > 0),
            required_supplies TEXT NOT NULL,
            quantities TEXT NOT NULL,
            urgency TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(disaster_id) REFERENCES disasters(id)
        );
        CREATE TABLE IF NOT EXISTS delivery_plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            request_id INTEGER NOT NULL UNIQUE,
            warehouse_id INTEGER,
            vehicle_id INTEGER,
            route_summary TEXT,
            route_risk REAL,
            allocated_supplies TEXT,
            recommendation TEXT,
            status TEXT NOT NULL DEFAULT 'Proposed',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(request_id) REFERENCES relief_requests(id),
            FOREIGN KEY(warehouse_id) REFERENCES warehouses(id),
            FOREIGN KEY(vehicle_id) REFERENCES vehicles(id)
        );
        CREATE TABLE IF NOT EXISTS deliveries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            plan_id INTEGER NOT NULL UNIQUE,
            request_id INTEGER NOT NULL,
            vehicle_id INTEGER NOT NULL,
            warehouse_id INTEGER NOT NULL,
            destination TEXT NOT NULL,
            allocated_supplies TEXT NOT NULL,
            dispatch_time TEXT,
            status TEXT NOT NULL DEFAULT 'Awaiting approval',
            progress INTEGER NOT NULL DEFAULT 0 CHECK(progress BETWEEN 0 AND 100),
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(plan_id) REFERENCES delivery_plans(id),
            FOREIGN KEY(request_id) REFERENCES relief_requests(id),
            FOREIGN KEY(vehicle_id) REFERENCES vehicles(id),
            FOREIGN KEY(warehouse_id) REFERENCES warehouses(id)
        );
        CREATE TABLE IF NOT EXISTS agent_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            agent_name TEXT NOT NULL,
            request_id INTEGER,
            status TEXT NOT NULL,
            input_summary TEXT,
            decision TEXT,
            reasoning TEXT,
            success INTEGER NOT NULL DEFAULT 1,
            executed_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT NOT NULL,
            title TEXT NOT NULL,
            message TEXT NOT NULL,
            severity TEXT NOT NULL,
            read INTEGER NOT NULL DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        """)
        conn.commit()


def rows(query, params=()):
    with connect() as conn:
        return [dict(r) for r in conn.execute(query, params).fetchall()]


def one(query, params=()):
    with connect() as conn:
        result = conn.execute(query, params).fetchone()
        return dict(result) if result else None


def execute(query, params=()):
    with connect() as conn:
        cur = conn.execute(query, params)
        conn.commit()
        return cur.lastrowid
