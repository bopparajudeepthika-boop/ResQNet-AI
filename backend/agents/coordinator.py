from .disaster_assessment import DisasterAssessmentAgent
from .weather_intelligence import WeatherIntelligenceAgent
from .inventory_management import InventoryManagementAgent
from .fleet_management import FleetManagementAgent
from .route_planning import RoutePlanningAgent


class ReliefCoordinationAgent:
    name = "Relief Coordination Agent"

    def __init__(self):
        self.agents = [
            DisasterAssessmentAgent(),
            WeatherIntelligenceAgent(),
            InventoryManagementAgent(),
            FleetManagementAgent(),
            RoutePlanningAgent(),
        ]

    def execute(self, request, disaster, weather, inventory, vehicles, warehouses):
        assessment = self.agents[0].execute(disaster, request)
        weather_result = self.agents[1].execute(weather)
        item = request.get("required_supplies")
        qty = int(request.get("quantities") or 0)
        inventory_result = self.agents[2].execute(inventory, item, qty)
        fleet_result = self.agents[3].execute(vehicles, max(300, qty))
        warehouse = next((w for w in warehouses if w["id"] == inventory_result.get("warehouse_id")), warehouses[0] if warehouses else None)
        route_result = self.agents[4].execute(warehouse, request.get("location"), weather)
        can_dispatch = inventory_result["sufficient"] and fleet_result["vehicle"] is not None and route_result.get("eligible", False)
        plan = {
            "warehouse": warehouse,
            "vehicle": fleet_result.get("vehicle"),
            "route": route_result,
            "allocated_supplies": {item: qty} if can_dispatch else {},
            "recommendation": "Ready for human approval" if can_dispatch else "Blocked: insufficient stock, fleet, or route safety.",
            "can_dispatch": can_dispatch,
            "rank": assessment["score"],
        }
        outputs = [assessment, weather_result, inventory_result, fleet_result, route_result]
        return {"agents": outputs + [{"name": self.name, "status": "Complete" if can_dispatch else "Blocked",
                "success": True, "decision": plan["recommendation"], "reasoning": "The coordinator combined all five specialist agent decisions."}], "plan": plan}
