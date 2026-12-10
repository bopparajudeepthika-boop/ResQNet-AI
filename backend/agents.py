"""Six transparent, rule-based agents for the local disaster-relief demo."""

def weather_agent():
    # Simulated data. Replace with an official weather API only after validation.
    return {
        "name": "Weather Agent",
        "status": "Monitoring",
        "finding": "Heavy rainfall warning in the demo region",
        "risk": "High",
        "recommendation": "Avoid low-lying roads and re-check conditions before departure."
    }

def supply_agent(item, quantity, supplies):
    stock = next((s for s in supplies if s["item"].lower() == item.lower()), None)
    if not stock:
        return {"name": "Supply Agent", "status": "Needs attention",
                "finding": f"{item} is not listed in the sample inventory.",
                "available": 0, "sufficient": False}
    return {"name": "Supply Agent",
            "status": "Ready" if stock["available"] >= quantity else "Needs attention",
            "finding": f'{stock["available"]} units of {item} available.',
            "available": stock["available"], "sufficient": stock["available"] >= quantity}

def vehicle_agent(vehicles):
    available = next((v for v in vehicles if v["status"] == "Available"), None)
    return {
        "name": "Vehicle Agent",
        "status": "Ready" if available else "Needs attention",
        "finding": f'{available["id"]} is available.' if available else "No available vehicle in the demo fleet.",
        "vehicle": available
    }

def route_agent(area):
    # Illustrative route labels only; no live traffic, road-closure or safety validation.
    return {
        "name": "Route Agent",
        "status": "Review required",
        "finding": f"Suggested demo route to {area}: Relief Hub → Main Road → {area}.",
        "route": f"Relief Hub → Main Road → {area}",
        "eta": "35–50 min",
        "recommendation": "Confirm road access with local authorities before dispatch."
    }

def relief_order_agent(request):
    return {
        "name": "Relief Order Agent",
        "status": "Prepared",
        "finding": f'Prepared a {request["urgency"].lower()} priority order for {request["quantity"]} units of {request["item"]}.'
    }

def coordinate(request, supplies, vehicles):
    weather = weather_agent()
    supply = supply_agent(request["item"], request["quantity"], supplies)
    vehicle = vehicle_agent(vehicles)
    route = route_agent(request["area"])
    order = relief_order_agent(request)
    ready = supply["sufficient"] and vehicle["vehicle"] is not None
    summary = (
        "A dispatch recommendation is ready for human review."
        if ready else
        "The request needs attention: check stock or vehicle availability before dispatch."
    )
    return {
        "agents": [weather, supply, vehicle, route, order],
        "coordinator": {
            "name": "Coordinator Agent",
            "status": "Recommendation ready" if ready else "Blocked",
            "finding": summary,
            "can_dispatch": ready,
        },
        "vehicle": vehicle.get("vehicle"),
        "route": route,
        "supply": supply
    }
