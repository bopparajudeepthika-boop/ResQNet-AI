class WeatherIntelligenceAgent:
    name = "Weather Intelligence Agent"

    def execute(self, weather):
        if not weather:
            return {"name": self.name, "status": "Complete", "success": True,
                    "decision": "Safe to schedule review", "reasoning": "No simulated weather record was found; emergency personnel must verify conditions.", "risk": "Unknown"}
        classification = str(weather.get("classification") or "Warning")
        risk_map = {"Safe": 10, "Warning": 55, "Dangerous": 85}
        return {"name": self.name, "status": "Complete", "success": True,
                "decision": "Route restriction warning" if classification == "Dangerous" else "Proceed with caution" if classification == "Warning" else "No weather restriction",
                "reasoning": f"Simulated weather is {classification}: rainfall {weather.get('rainfall_mm')} mm, wind {weather.get('wind_speed_kph')} km/h.",
                "risk": classification, "risk_score": risk_map.get(classification, 55)}

