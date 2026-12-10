class DisasterAssessmentAgent:
    name = "Disaster Assessment Agent"

    def execute(self, disaster, request):
        try:
            people = int(request.get("affected_people") or 0)
            severity = str(disaster.get("severity") if disaster else "Unknown")
            urgency = str(request.get("urgency") or "Low")
            score = {"Low": 1, "Medium": 2, "High": 3, "Critical": 4}.get(urgency, 1)
            score += {"Low": 0, "Medium": 1, "High": 2, "Critical": 3}.get(severity, 0)
            priority = "Critical" if score >= 6 or people >= 1000 else "High" if score >= 4 else "Medium" if score >= 2 else "Low"
            return {"name": self.name, "status": "Complete", "success": True,
                    "decision": f"{priority} operational priority",
                    "reasoning": f"Urgency {urgency}, severity {severity}, and {people} affected people produce a {priority.lower()} priority.", "score": score}
        except Exception:
            return {"name": self.name, "status": "Failed", "success": False,
                    "decision": "Unable to assess", "reasoning": "The disaster or request input was missing or invalid.", "score": 0}

