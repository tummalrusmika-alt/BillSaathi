
def analyze_charges(bill_details):

    total_amount = bill_details.get("total_amount")
    units_consumed = bill_details.get("units_consumed")

    if not total_amount or not units_consumed:
        return {
            "status": "Incomplete",
            "message": "Insufficient bill details for charge analysis",
            "warnings": []
        }

    # Convert extracted values into numbers
    amount = float(
        total_amount.replace(",", "").replace("₹", "").strip()
    )

    units = float(
        units_consumed.lower().replace("kwh", "").strip()
    )

    warnings = []

    # Basic bill checks
    if amount < 0 or units <= 0:
        return {
            "status": "Invalid",
            "message": "Invalid bill amount or units",
            "warnings": ["Please verify the extracted bill details"]
        }

    # Calculate average cost per unit
    cost_per_unit = amount / units

    # Flag unusually high average cost for review
    if cost_per_unit > 15:
        warnings.append(
            "Average cost per unit is unusually high. Please verify."
        )

    # Flag unusually low average cost for review
    if cost_per_unit < 1:
        warnings.append(
            "Average cost per unit is unusually low. Please verify."
        )

    if warnings:
        status = "Review Required"
    else:
        status = "Normal"

    return {
        "status": status,
        "total_amount": amount,
        "units_consumed": units,
        "average_cost_per_unit": round(cost_per_unit, 2),
        "warnings": warnings
    }
