class InventoryManagementAgent:
    name = "Inventory Management Agent"

    def execute(self, inventory, item, quantity):
        try:
            qty = int(quantity)
            stock = next((row for row in inventory if row["item_name"].lower() == str(item).lower()), None)
            if not stock:
                return {"name": self.name, "status": "Failed", "success": False, "decision": "Supply unavailable",
                        "reasoning": f"{item} is not recorded in inventory.", "sufficient": False}
            sufficient = stock["quantity"] >= qty
            shortage = max(0, qty - stock["quantity"])
            return {"name": self.name, "status": "Complete", "success": True,
                    "decision": "Requested quantity available" if sufficient else "Insufficient stock",
                    "reasoning": f"{stock['quantity']} {stock['unit']} of {item} are available; {qty} are requested.",
                    "sufficient": sufficient, "shortage": shortage, "warehouse_id": stock["warehouse_id"], "unit": stock["unit"]}
        except Exception:
            return {"name": self.name, "status": "Failed", "success": False, "decision": "Unable to validate stock",
                    "reasoning": "Supply or quantity data was invalid.", "sufficient": False}

