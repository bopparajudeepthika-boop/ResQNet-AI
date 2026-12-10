class FleetManagementAgent:
    name = "Fleet Management Agent"

    def execute(self, vehicles, required_capacity=300):
        eligible = [v for v in vehicles if str(v["availability"]).lower() == "available" and int(v["capacity"]) >= int(required_capacity)]
        if not eligible:
            eligible = [v for v in vehicles if str(v["availability"]).lower() == "available"]
        if eligible:
            chosen = sorted(eligible, key=lambda v: int(v["capacity"]))[0]
            return {"name": self.name, "status": "Complete", "success": True,
                    "decision": f"Recommended {chosen['vehicle_code']}",
                    "reasoning": f"{chosen['vehicle_code']} is available with {chosen['capacity']} unit capacity.",
                    "vehicle": chosen}
        return {"name": self.name, "status": "Failed", "success": False,
                "decision": "No available suitable vehicle", "reasoning": "The demo fleet has no available vehicle.", "vehicle": None}

