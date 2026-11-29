from decimal import Decimal

from .contracts import MachinePlate


def verdict(ticket, plate, line_table):
    failures = []
    limit = line_table[ticket["line"]]
    if ticket["line"] not in plate.lines:
        failures.append("PRESS_MOUNT")
    if plate.stock != ticket["stock"]:
        failures.append("STOCK_MISMATCH")
    if ticket["food_contact"] and not plate.low_migration:
        failures.append("MIGRATION_REPORT_MISSING")
    if plate.die != ticket["die"]:
        failures.append("DIELINE_MISMATCH")
    required_width = Decimal(ticket["width_mm"])
    if not required_width <= plate.width <= Decimal(str(limit["max_width_mm"])):
        failures.append("WEB_WIDTH")
    tolerance = Decimal(str(limit["repeat_tolerance_mm"]))
    if abs(plate.circumference - Decimal(ticket["circumference_mm"])) > tolerance:
        failures.append("REPEAT_TOLERANCE")
    if not set(ticket["colors"]).issubset(plate.inks):
        failures.append("MISSING_INK_UNIT")
    if plate.remaining < ticket["quantity"]:
        failures.append("PLATE_WEAR")
    return failures


def evaluate(case, ticket, editions, recall):
    by_id = {row["plate_id"]: row for row in editions["plates"]}
    line_table = case["presses"]
    if ticket["line"] not in line_table:
        raise ValueError("工单机台无有效规格")
    pass_rows = []
    rejections = []
    for entry in recall["candidates"]:
        source = by_id[entry["id"]]
        try:
            plate = MachinePlate.parse(source)
            reasons = verdict(ticket, plate, line_table)
        except (ValueError, TypeError, KeyError, AttributeError):
            reasons = ["BAD_COMPATIBILITY_FIELDS"]
        if reasons:
            rejections.append({"id": entry["id"], "reasons": reasons})
        else:
            pass_rows.append(entry)
    return {"admitted": pass_rows, "rejects": rejections,
            "checked": len(recall["candidates"]), "policy": ticket["line"],
            "passed": len(pass_rows), "quarantined": len(rejections)}
