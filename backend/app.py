from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime
import json

from database import init_db, connect, rows, one
from seed import seed
from agents.coordinator import ReliefCoordinationAgent

app = Flask(__name__)
CORS(app)
init_db()
seed()


def error(message, code=400):
    return jsonify({"error": message}), code


def positive_int(value, name, minimum=1):
    try:
        value = int(value)
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be a whole number.")
    if value < minimum:
        raise ValueError(f"{name} must be at least {minimum}.")
    return value


@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "service": "ResQNet AI", "database": "SQLite", "mode": "SIMULATED DEMO"})


@app.get("/api/dashboard")
def dashboard():
    stats = {
        "active_disasters": one("SELECT COUNT(*) AS n FROM disasters WHERE status='Active'")["n"],
        "open_requests": one("SELECT COUNT(*) AS n FROM relief_requests WHERE status IN ('Pending','Approved','Processing')")["n"],
        "available_stock": one("SELECT COALESCE(SUM(quantity),0) AS n FROM inventory")["n"],
        "active_vehicles": one("SELECT COUNT(*) AS n FROM vehicles WHERE availability='Available'")["n"],
        "completed_deliveries": one("SELECT COUNT(*) AS n FROM deliveries WHERE status='Delivered'")["n"],
        "critical_alerts": one("SELECT COUNT(*) AS n FROM notifications WHERE severity='critical' AND read=0")["n"],
    }
    return jsonify({
        "stats": stats,
        "disasters": rows("SELECT * FROM disasters ORDER BY created_at DESC"),
        "weather": rows("SELECT * FROM weather_conditions ORDER BY updated_at DESC"),
        "inventory": rows("""
            SELECT i.*, w.name AS warehouse_name
            FROM inventory i JOIN warehouses w ON w.id=i.warehouse_id
            ORDER BY i.item_name
        """),
        "vehicles": rows("SELECT * FROM vehicles ORDER BY vehicle_code"),
        "requests": rows("SELECT r.*, d.name AS disaster_name FROM relief_requests r LEFT JOIN disasters d ON d.id=r.disaster_id ORDER BY r.created_at DESC"),
        "deliveries": rows("SELECT * FROM deliveries ORDER BY created_at DESC"),
        "notifications": rows("SELECT * FROM notifications ORDER BY created_at DESC LIMIT 20"),
        "agent_logs": rows("SELECT * FROM agent_logs ORDER BY executed_at DESC LIMIT 30"),
    })


@app.get("/api/disasters")
def disasters():
    return jsonify(rows("SELECT * FROM disasters ORDER BY created_at DESC"))


@app.post("/api/disasters")
def create_disaster():
    d = request.get_json(silent=True) or {}
    required = ("name", "location", "disaster_type", "severity")
    if any(not str(d.get(k, "")).strip() for k in required):
        return error("Name, location, disaster type, and severity are required.")
    try:
        people = positive_int(d.get("affected_population"), "Affected population", 0)
        lat = float(d.get("latitude"))
        lon = float(d.get("longitude"))
    except (TypeError, ValueError) as exc:
        return error(str(exc))
    with connect() as conn:
        cur = conn.execute("""
            INSERT INTO disasters (name,location,disaster_type,severity,affected_population,latitude,longitude,status)
            VALUES (?,?,?,?,?,?,?,?)
        """, (d["name"].strip(), d["location"].strip(), d["disaster_type"].strip(), d["severity"], people, lat, lon, d.get("status", "Active")))
    return jsonify({"message": "Disaster incident added.", "id": cur.lastrowid}), 201


@app.put("/api/disasters/<int:disaster_id>")
def update_disaster(disaster_id):
    d = request.get_json(silent=True) or {}
    if not one("SELECT id FROM disasters WHERE id=?", (disaster_id,)):
        return error("Disaster not found.", 404)
    with connect() as conn:
        conn.execute("""
            UPDATE disasters SET name=COALESCE(?,name), location=COALESCE(?,location),
            disaster_type=COALESCE(?,disaster_type), severity=COALESCE(?,severity),
            affected_population=COALESCE(?,affected_population), status=COALESCE(?,status)
            WHERE id=?
        """, (d.get("name"), d.get("location"), d.get("disaster_type"), d.get("severity"),
              d.get("affected_population"), d.get("status"), disaster_id))
    return jsonify({"message": "Disaster incident updated."})


@app.get("/api/weather")
def weather():
    return jsonify(rows("SELECT w.*, d.name AS disaster_name FROM weather_conditions w LEFT JOIN disasters d ON d.id=w.disaster_id"))


@app.get("/api/inventory")
def inventory():
    return jsonify(rows("SELECT i.*,w.name AS warehouse_name,w.location AS warehouse_location FROM inventory i JOIN warehouses w ON w.id=i.warehouse_id ORDER BY i.item_name"))


@app.post("/api/inventory")
def add_inventory():
    d = request.get_json(silent=True) or {}
    try:
        qty = positive_int(d.get("quantity"), "Quantity", 0)
        minimum = positive_int(d.get("minimum_stock"), "Minimum stock", 0)
        warehouse_id = positive_int(d.get("warehouse_id"), "Warehouse")
    except ValueError as exc:
        return error(str(exc))
    if not d.get("item_name") or not d.get("unit"):
        return error("Item name and unit are required.")
    with connect() as conn:
        cur = conn.execute("INSERT INTO inventory (item_name,quantity,unit,warehouse_id,minimum_stock) VALUES (?,?,?,?,?)",
                           (d["item_name"].strip(), qty, d["unit"].strip(), warehouse_id, minimum))
    return jsonify({"message": "Inventory item added.", "id": cur.lastrowid}), 201


@app.put("/api/inventory/<int:item_id>")
def update_inventory(item_id):
    d = request.get_json(silent=True) or {}
    if not one("SELECT id FROM inventory WHERE id=?", (item_id,)):
        return error("Inventory item not found.", 404)
    try:
        qty = positive_int(d.get("quantity"), "Quantity", 0)
        minimum = positive_int(d.get("minimum_stock"), "Minimum stock", 0)
    except (TypeError, ValueError) as exc:
        return error(str(exc))
    with connect() as conn:
        conn.execute("UPDATE inventory SET quantity=?, minimum_stock=? WHERE id=?", (qty, minimum, item_id))
    return jsonify({"message": "Inventory updated."})


@app.delete("/api/inventory/<int:item_id>")
def delete_inventory(item_id):
    with connect() as conn:
        cur = conn.execute("DELETE FROM inventory WHERE id=?", (item_id,))
    if cur.rowcount == 0:
        return error("Inventory item not found.", 404)
    return jsonify({"message": "Inventory item removed."})


@app.get("/api/vehicles")
def vehicles():
    return jsonify(rows("SELECT * FROM vehicles ORDER BY vehicle_code"))


@app.post("/api/vehicles")
@app.put("/api/vehicles/<int:vehicle_id>")
def save_vehicle(vehicle_id=None):
    d = request.get_json(silent=True) or {}
    if request.method == "POST":
        if not all(d.get(k) for k in ("vehicle_code", "vehicle_type", "driver_name", "current_location")):
            return error("Vehicle code, type, driver, and location are required.")
        try:
            capacity = positive_int(d.get("capacity"), "Capacity")
            lat, lon = float(d.get("latitude", 20.2961)), float(d.get("longitude", 85.8245))
        except (TypeError, ValueError) as exc:
            return error(str(exc))
        with connect() as conn:
            cur = conn.execute("""
                INSERT INTO vehicles (vehicle_code,vehicle_type,driver_name,capacity,current_location,latitude,longitude,availability,status)
                VALUES (?,?,?,?,?,?,?,?,?)
            """, (d["vehicle_code"].strip(), d["vehicle_type"].strip(), d["driver_name"].strip(), capacity,
                  d["current_location"].strip(), lat, lon, d.get("availability", "Available"), d.get("status", "Available")))
        return jsonify({"message": "Vehicle added.", "id": cur.lastrowid}), 201
    if not one("SELECT id FROM vehicles WHERE id=?", (vehicle_id,)):
        return error("Vehicle not found.", 404)
    with connect() as conn:
        conn.execute("""
            UPDATE vehicles SET vehicle_type=COALESCE(?,vehicle_type), driver_name=COALESCE(?,driver_name),
            current_location=COALESCE(?,current_location), availability=COALESCE(?,availability), status=COALESCE(?,status)
            WHERE id=?
        """, (d.get("vehicle_type"), d.get("driver_name"), d.get("current_location"), d.get("availability"), d.get("status"), vehicle_id))
    return jsonify({"message": "Vehicle updated."})


@app.get("/api/requests")
def requests_api():
    return jsonify(rows("SELECT r.*,d.name AS disaster_name FROM relief_requests r LEFT JOIN disasters d ON d.id=r.disaster_id ORDER BY r.created_at DESC"))


@app.post("/api/requests")
def create_request():
    d = request.get_json(silent=True) or {}
    if not all(d.get(k) for k in ("location", "required_supplies", "quantities", "urgency")):
        return error("Location, required supplies, quantity, and urgency are required.")
    try:
        people = positive_int(d.get("affected_people"), "Affected people")
        qty = positive_int(d.get("quantities"), "Quantity")
    except ValueError as exc:
        return error(str(exc))
    with connect() as conn:
        cur = conn.execute("""
            INSERT INTO relief_requests (disaster_id,location,affected_people,required_supplies,quantities,urgency,status)
            VALUES (?,?,?,?,?,?, 'Pending')
        """, (d.get("disaster_id"), d["location"].strip(), people, d["required_supplies"].strip(), str(qty), d["urgency"]))
    return jsonify({"message": "Relief request created.", "id": cur.lastrowid}), 201


@app.post("/api/requests/<int:request_id>/coordinate")
def coordinate(request_id):
    req = one("SELECT * FROM relief_requests WHERE id=?", (request_id,))
    if not req:
        return error("Relief request not found.", 404)
    if req["status"] in ("Dispatched", "Delivered"):
        return error("This request is already dispatched or delivered.", 409)
    disaster = one("SELECT * FROM disasters WHERE id=?", (req["disaster_id"],)) if req["disaster_id"] else None
    weather = one("SELECT * FROM weather_conditions WHERE disaster_id=? ORDER BY updated_at DESC", (req["disaster_id"],)) if req["disaster_id"] else rows("SELECT * FROM weather_conditions LIMIT 1")[0]
    inv = rows("SELECT i.*,w.name AS warehouse_name,w.location AS warehouse_location FROM inventory i JOIN warehouses w ON w.id=i.warehouse_id")
    vehicles_list = rows("SELECT * FROM vehicles")
    warehouses = rows("SELECT * FROM warehouses")
    result = ReliefCoordinationAgent().execute(req, disaster, weather, inv, vehicles_list, warehouses)
    plan = result["plan"]
    with connect() as conn:
        conn.execute("UPDATE relief_requests SET status='Processing' WHERE id=?", (request_id,))
        vehicle_id = plan["vehicle"]["id"] if plan["vehicle"] else None
        warehouse_id = plan["warehouse"]["id"] if plan["warehouse"] else None
        conn.execute("""
            INSERT INTO delivery_plans (request_id,warehouse_id,vehicle_id,route_summary,route_risk,allocated_supplies,recommendation,status)
            VALUES (?,?,?,?,?,?,?,?)
            ON CONFLICT(request_id) DO UPDATE SET warehouse_id=excluded.warehouse_id,vehicle_id=excluded.vehicle_id,
            route_summary=excluded.route_summary,route_risk=excluded.route_risk,allocated_supplies=excluded.allocated_supplies,
            recommendation=excluded.recommendation,status='Proposed'
        """, (request_id, warehouse_id, vehicle_id, plan["route"].get("route"), plan["route"].get("risk_score"),
              json.dumps(plan["allocated_supplies"]), plan["recommendation"], "Proposed"))
        for agent in result["agents"]:
            conn.execute("""
                INSERT INTO agent_logs (agent_name,request_id,status,input_summary,decision,reasoning,success)
                VALUES (?,?,?,?,?,?,?)
            """, (agent["name"], request_id, agent["status"], f"Request REQ-{request_id}", agent["decision"], agent["reasoning"], 1 if agent["success"] else 0))
    return jsonify({"request_id": request_id, "agents": result["agents"], "plan": {
        "warehouse": plan["warehouse"], "vehicle": plan["vehicle"], "route": plan["route"],
        "allocated_supplies": plan["allocated_supplies"], "recommendation": plan["recommendation"], "can_dispatch": plan["can_dispatch"]
    }})


@app.get("/api/plans")
def plans():
    return jsonify(rows("""
        SELECT p.*,r.location,r.required_supplies,r.quantities,r.affected_people,r.status AS request_status,
        w.name AS warehouse_name,v.vehicle_code
        FROM delivery_plans p
        JOIN relief_requests r ON r.id=p.request_id
        LEFT JOIN warehouses w ON w.id=p.warehouse_id
        LEFT JOIN vehicles v ON v.id=p.vehicle_id
        ORDER BY p.created_at DESC
    """))


@app.post("/api/plans/<int:plan_id>/<action>")
def review_plan(plan_id, action):
    if action not in ("approve", "reject"):
        return error("Action must be approve or reject.", 404)
    plan = one("SELECT * FROM delivery_plans WHERE id=?", (plan_id,))
    if not plan:
        return error("Delivery plan not found.", 404)
    if plan["status"] != "Proposed":
        return error("This plan has already been reviewed.", 409)
    if action == "reject":
        with connect() as conn:
            conn.execute("UPDATE delivery_plans SET status='Rejected' WHERE id=?", (plan_id,))
            conn.execute("UPDATE relief_requests SET status='Rejected' WHERE id=?", (plan["request_id"],))
            conn.execute("INSERT INTO notifications (type,title,message,severity,read) VALUES ('approval','Plan rejected','A proposed delivery plan was rejected by the administrator.','info',0)")
        return jsonify({"message": "Delivery plan rejected."})

    allocated = json.loads(plan["allocated_supplies"] or "{}")
    if not allocated:
        return error("Cannot approve a plan with no allocated supplies.", 409)
    with connect() as conn:
        try:
            conn.execute("BEGIN")
            req = conn.execute("SELECT * FROM relief_requests WHERE id=?", (plan["request_id"],)).fetchone()
            if not req:
                raise ValueError("Relief request not found")
            item = next(iter(allocated))
            quantity = int(allocated[item])
            stock = conn.execute("SELECT * FROM inventory WHERE item_name=? AND warehouse_id=?", (item, plan["warehouse_id"])).fetchone()
            vehicle = conn.execute("SELECT * FROM vehicles WHERE id=?", (plan["vehicle_id"],)).fetchone()
            if not stock or stock["quantity"] < quantity:
                raise ValueError("Insufficient stock; approval blocked.")
            if not vehicle or vehicle["availability"] != "Available":
                raise ValueError("Vehicle is no longer available; approval blocked.")
            conn.execute("UPDATE inventory SET quantity=quantity-? WHERE id=?", (quantity, stock["id"]))
            conn.execute("UPDATE vehicles SET availability='Assigned',status='Assigned' WHERE id=?", (vehicle["id"],))
            conn.execute("UPDATE delivery_plans SET status='Approved' WHERE id=?", (plan_id,))
            conn.execute("UPDATE relief_requests SET status='Dispatched' WHERE id=?", (plan["request_id"],))
            cur = conn.execute("""
                INSERT INTO deliveries (plan_id,request_id,vehicle_id,warehouse_id,destination,allocated_supplies,dispatch_time,status,progress)
                VALUES (?,?,?,?,?,?,?, 'Dispatched', 10)
            """, (plan_id, plan["request_id"], plan["vehicle_id"], plan["warehouse_id"], req["location"],
                  json.dumps(allocated), datetime.now().isoformat(timespec="seconds")))
            conn.execute("INSERT INTO notifications (type,title,message,severity,read) VALUES ('delivery','Dispatch approved','A simulated delivery was approved and recorded. No real vehicle was dispatched.','success',0)")
            conn.commit()
        except Exception as exc:
            conn.rollback()
            return error(str(exc), 409)
    return jsonify({"message": "Plan approved. Demo inventory and vehicle status updated.", "delivery_id": cur.lastrowid}), 200


@app.get("/api/deliveries")
def deliveries():
    return jsonify(rows("""
        SELECT d.*,r.location,r.required_supplies,r.quantities,v.vehicle_code,w.name AS warehouse_name
        FROM deliveries d
        JOIN relief_requests r ON r.id=d.request_id
        JOIN vehicles v ON v.id=d.vehicle_id
        JOIN warehouses w ON w.id=d.warehouse_id
        ORDER BY d.created_at DESC
    """))


@app.post("/api/deliveries/<int:delivery_id>/progress")
def progress_delivery(delivery_id):
    d = request.get_json(silent=True) or {}
    try:
        progress = positive_int(d.get("progress"), "Progress", 0)
    except ValueError as exc:
        return error(str(exc))
    if progress > 100:
        return error("Progress cannot exceed 100.")
    status = "Delivered" if progress >= 100 else "Dispatched"
    with connect() as conn:
        conn.execute("UPDATE deliveries SET progress=?,status=? WHERE id=?", (progress, status, delivery_id))
        delivery = conn.execute("SELECT * FROM deliveries WHERE id=?", (delivery_id,)).fetchone()
        if delivery and status == "Delivered":
            conn.execute("UPDATE vehicles SET availability='Available',status='Available' WHERE id=?", (delivery["vehicle_id"],))
            conn.execute("UPDATE relief_requests SET status='Delivered' WHERE id=?", (delivery["request_id"],))
            conn.execute("INSERT INTO notifications (type,title,message,severity,read) VALUES ('delivery','Demo delivery completed','A delivery simulation reached its destination.','success',0)")
    if not delivery:
        return error("Delivery not found.", 404)
    return jsonify({"message": "Delivery progress updated."})


@app.get("/api/agents")
def agents():
    return jsonify(rows("SELECT * FROM agent_logs ORDER BY executed_at DESC LIMIT 100"))


@app.get("/api/notifications")
def notifications():
    return jsonify(rows("SELECT * FROM notifications ORDER BY created_at DESC"))


@app.post("/api/notifications/<int:notification_id>/read")
def read_notification(notification_id):
    with connect() as conn:
        conn.execute("UPDATE notifications SET read=1 WHERE id=?", (notification_id,))
    return jsonify({"message": "Notification marked as read."})


@app.errorhandler(404)
def route_not_found(_):
    return error("API endpoint not found.", 404)


@app.errorhandler(500)
def server_error(_):
    return error("An unexpected server error occurred.", 500)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
