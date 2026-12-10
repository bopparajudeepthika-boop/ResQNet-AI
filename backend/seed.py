from database import init_db, connect


def seed():
    init_db()
    with connect() as conn:
        if conn.execute("SELECT COUNT(*) FROM disasters").fetchone()[0]:
            return

        conn.execute("BEGIN")
        warehouses = [
            ("Central Relief Warehouse", "Bhubaneswar, Odisha", 20.2961, 85.8245),
            ("Coastal Response Depot", "Kakinada, Andhra Pradesh", 16.9891, 82.2475),
            ("North Flood Store", "Patna, Bihar", 25.5941, 85.1376),
        ]
        conn.executemany("INSERT INTO warehouses (name,location,latitude,longitude) VALUES (?,?,?,?)", warehouses)

        disasters = [
            ("Riverside Flood Emergency", "Riverside Colony, Bhubaneswar", "Flood", "Critical", 1250, 20.2954, 85.8179, "Active"),
            ("Northern Cyclone Watch", "Kakinada Coastal Ward", "Cyclone", "High", 860, 16.9861, 82.2408, "Monitoring"),
            ("Patna Heavy Rainfall", "Ganga Floodplain, Patna", "Heavy Rainfall", "Warning", 520, 25.6004, 85.1247, "Active"),
            ("Himalayan Earthquake Alert", "Kalimpong District", "Earthquake", "High", 640, 27.0590, 88.4692, "Monitoring"),
        ]
        conn.executemany("""
            INSERT INTO disasters (name,location,disaster_type,severity,affected_population,latitude,longitude,status)
            VALUES (?,?,?,?,?,?,?,?)
        """, disasters)

        conn.executemany("""
            INSERT INTO weather_conditions (disaster_id,location,rainfall_mm,wind_speed_kph,flood_risk,classification,description,is_simulated)
            VALUES (?,?,?,?,?,?,?,1)
        """, [
            (1, "Bhubaneswar", 96.5, 42.0, "High", "Dangerous", "Simulated heavy rainfall and low-road flood risk.",),
            (2, "Kakinada", 48.0, 78.0, "High", "Dangerous", "Simulated cyclone winds and coastal flooding risk.",),
            (3, "Patna", 38.0, 24.0, "Moderate", "Warning", "Simulated persistent rainfall and rising water risk.",),
            (4, "Kalimpong", 12.0, 18.0, "Low", "Safe", "Simulated stable post-earthquake conditions.",),
        ])

        inventory = [
            ("Drinking water", 520, "bottles", 1, 150),
            ("Food packets", 310, "packets", 1, 100),
            ("Medicines", 95, "kits", 1, 30),
            ("First-aid kits", 42, "kits", 1, 50),
            ("Blankets", 180, "pieces", 2, 40),
            ("Tents", 65, "units", 2, 20),
            ("Hygiene kits", 220, "kits", 3, 60),
        ]
        conn.executemany("INSERT INTO inventory (item_name,quantity,unit,warehouse_id,minimum_stock) VALUES (?,?,?,?,?)", inventory)

        vehicles = [
            ("VAN-01", "Relief van", "Arjun Das", 300, "Central Warehouse", 20.2961, 85.8245, "Available", "Available"),
            ("TRK-02", "Supply truck", "Meera Patnaik", 1200, "Coastal Depot", 16.9891, 82.2475, "Assigned", "Assigned"),
            ("AMB-03", "Medical van", "Dr. Sanjay Rao", 450, "District Hospital", 20.2706, 85.8332, "Available", "Available"),
            ("TRK-04", "Supply truck", "Ravi Kumar", 1000, "North Depot", 25.5941, 85.1376, "Available", "Available"),
        ]
        conn.executemany("""
            INSERT INTO vehicles (vehicle_code,vehicle_type,driver_name,capacity,current_location,latitude,longitude,availability,status)
            VALUES (?,?,?,?,?,?,?,?,?)
        """, vehicles)

        requests = [
            (1, "Riverside Colony, Bhubaneswar", 1250, "Drinking water", "240", "Critical", "Pending"),
            (1, "Old Market Area, Bhubaneswar", 45, "First-aid kits", "45", "High", "Pending"),
            (2, "Kakinada Coastal Ward", 860, "Food packets", "400", "Critical", "Pending"),
            (3, "Ganga Floodplain, Patna", 520, "Blankets", "160", "High", "Approved"),
        ]
        conn.executemany("""
            INSERT INTO relief_requests (disaster_id,location,affected_people,required_supplies,quantities,urgency,status)
            VALUES (?,?,?,?,?,?,?)
        """, requests)

        conn.executemany("INSERT INTO notifications (type,title,message,severity,read) VALUES (?,?,?,?,0)", [
            ("disaster", "Critical flood alert", "Riverside Flood Emergency is marked Critical.", "critical"),
            ("inventory", "Low-stock warning", "First-aid kits are below the configured minimum.", "warning"),
            ("approval", "Approval pending", "Two relief requests require human review.", "info"),
        ])
        conn.commit()


if __name__ == "__main__":
    seed()
    print("ResQNet SQLite database seeded successfully.")
