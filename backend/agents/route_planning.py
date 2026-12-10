class RoutePlanningAgent:
    name = "Route Planning Agent"

    def execute(self, warehouse, destination, weather, road_condition="Good"):
        if not warehouse:
            return {"name": self.name, "status": "Failed", "success": False,
                    "decision": "No route available", "reasoning": "A warehouse was not selected.", "risk_score": 100}
        classification = (weather or {}).get("classification", "Warning")
        base = 20 if classification == "Safe" else 55 if classification == "Warning" else 85
        road_penalty = {"Good": 0, "Poor": 25, "Closed": 100}.get(str(road_condition), 15)
        risk = min(100, base + road_penalty)
        eligible = risk < 100
        return {"name": self.name, "status": "Complete", "success": True,
                "decision": "Illustrative route recommended" if eligible else "Route unsafe",
                "reasoning": f"Risk score {risk}/100 combines simulated {classification} weather and {road_condition.lower()} road conditions.",
                "route": f"{warehouse['name']} \u2192 Main Road \u2192 {destination}",
                "risk_score": risk, "eligible": eligible,
                "alternatives": [
                    {"route": f"{warehouse['name']} \u2192 Main Road \u2192 {destination}", "risk": risk, "status": "Selected"},
                    {"route": f"{warehouse['name']} \u2192 Northern Bypass \u2192 {destination}", "risk": min(100, risk + 12), "status": "Alternative"}
                ]}
