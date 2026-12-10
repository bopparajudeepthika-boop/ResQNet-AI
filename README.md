# ResQNet AI

**Intelligent Disaster Response & Relief Supply Chain Platform**

ResQNet AI is a local hackathon prototype for monitoring simulated disasters, coordinating relief requests, and demonstrating transparent human-approved delivery planning. It uses React + Vite, Python Flask, and SQLite and does not require paid APIs or cloud services.

## Safety notice

- Weather readings, locations, GPS positions, and routes are **simulated**.
- The application must not be used for real emergency decisions.
- Approval creates a demo delivery record only.
- Emergency personnel must verify routes and conditions before real operations.

## Project structure

```text
DisasterReliefAI/
├── backend/
│   ├── app.py
│   ├── database.py
│   ├── seed.py
│   ├── requirements.txt
│   └── agents/
│       ├── disaster_assessment.py
│       ├── weather_intelligence.py
│       ├── inventory_management.py
│       ├── fleet_management.py
│       ├── route_planning.py
│       └── coordinator.py
└── frontend/
    ├── package.json
    ├── index.html
    └── src/
        ├── main.jsx
        ├── App.jsx
        └── style.css
```

## Windows setup

### 1. Open the project

In VS Code:

1. Choose **File > Open Folder**.
2. Open `DisasterReliefAI`.
3. Open a terminal with **Terminal > New Terminal**.

### 2. Start the Flask backend

```powershell
cd backend
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

If PowerShell activation is blocked:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

Expected output includes:

```text
Running on http://127.0.0.1:5000
```

The SQLite database is created at `backend/resqnet.db`. Demo records are inserted automatically on first startup.

### 3. Start the React frontend

Open a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the URL printed by Vite, normally `http://localhost:5173`.

## Acceptance workflow

1. Open the dashboard and review the critical flood incident.
2. Open **Relief Requests** and click **Create request**.
3. Enter a location, affected population, supply, quantity, and urgency.
4. Click **Coordinate** for a request.
5. Review all specialist agent decisions and the route-risk explanation.
6. Open **Delivery Plans** and approve or reject the proposed plan.
7. Approval deducts inventory, assigns the vehicle, and creates a demo delivery.
8. Open **Deliveries** and advance simulated progress to 100%.
9. Verify that the inventory and vehicle status update correctly.
10. Review **AI Agent Center** and **Notifications**.

Inventory and vehicles are unchanged until a plan is approved. Repeated approval of a reviewed plan is rejected by the backend.

## Demo workflow architecture

```text
Relief Request
      |
      v
Disaster Assessment Agent
      |
      v
Weather Intelligence Agent
      |
      v
Inventory Management Agent
      |
      v
Fleet Management Agent
      |
      v
Route Planning Agent
      |
      v
Relief Coordination Agent
      |
      v
Human Approval
  /         \
Reject      Approve
  |             |
Rejected     SQLite transaction:
             - deduct stock
             - assign vehicle
             - create delivery
             - update request
```

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Health check |
| GET | `/api/dashboard` | Dashboard statistics and data |
| GET/POST | `/api/disasters` | List or create incidents |
| PUT | `/api/disasters/<id>` | Update an incident |
| GET | `/api/weather` | Simulated weather readings |
| GET/POST | `/api/inventory` | List or add inventory |
| PUT/DELETE | `/api/inventory/<id>` | Update or remove inventory |
| GET/POST | `/api/vehicles` | List or add vehicles |
| PUT | `/api/vehicles/<id>` | Update vehicle |
| GET/POST | `/api/requests` | List or create relief requests |
| POST | `/api/requests/<id>/coordinate` | Run six-agent workflow |
| GET | `/api/plans` | List delivery plans |
| POST | `/api/plans/<id>/approve` | Approve plan |
| POST | `/api/plans/<id>/reject` | Reject plan |
| GET | `/api/deliveries` | Delivery history |
| POST | `/api/deliveries/<id>/progress` | Advance simulated progress |
| GET | `/api/agents` | Agent execution logs |
| GET | `/api/notifications` | Alerts |
| POST | `/api/notifications/<id>/read` | Mark alert read |

### Example: create a request

```json
POST /api/requests
Content-Type: application/json

{
  "location": "Riverside Relief Camp",
  "disaster_id": 1,
  "affected_people": 200,
  "required_supplies": "Drinking water",
  "quantities": 300,
  "urgency": "Critical"
}
```

Response:

```json
{
  "message": "Relief request created.",
  "id": 5
}
```

### Example: coordinate a request

```text
POST /api/requests/5/coordinate
```

The response contains each agent's status, decision, reasoning, and a proposed warehouse, vehicle, route, and supply allocation.

### Example: approve a plan

```text
POST /api/plans/1/approve
```

This operation is transactional. A stock or vehicle race causes an error and rollback; a success deducts stock and creates a simulated delivery record.

## Database tables

- warehouses
- disasters
- weather_conditions
- inventory
- vehicles
- relief_requests
- delivery_plans
- deliveries
- agent_logs
- notifications

## Troubleshooting

### Backend will not start

- Confirm Python is installed: `python --version`.
- Activate the virtual environment.
- Reinstall dependencies: `pip install -r requirements.txt`.
- Ensure port 5000 is not being used.

### Frontend cannot connect

- Confirm Flask is running at `http://127.0.0.1:5000`.
- Open `http://127.0.0.1:5000/api/health`.
- Confirm the Vite terminal is running.
- Restart Vite after dependency changes.

### Port already in use

Find and stop only the specific process after inspecting it with:

```powershell
netstat -ano | findstr :5000
tasklist /FI "PID eq <PID>"
```

Stop the process using VS Code's terminal or a PID-specific command.

### Reset demo data

Stop the backend, delete `backend/resqnet.db`, and start the backend again.

## Future improvements

- Official weather, road-traffic, flood, and satellite integrations
- Verified live GPS with privacy and security controls
- Real authentication and role-based administration
- Maps with Leaflet/OpenStreetMap
- Persistent WebSocket notifications
- Replaced rule-based agents with audited LLM tools
- PostgreSQL migration for multi-region deployment
- Docker Compose deployment
- Automated tests and CI/CD
