from decimal import Decimal, ROUND_FLOOR, ROUND_HALF_UP

from .contracts import Changeover, nonnegative


def money(value):
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def settle_components(total_costs):
    cent = Decimal("0.01")
    due = money(sum(total_costs.values()))
    settled = {label: amount.quantize(cent, rounding=ROUND_FLOOR)
               for label, amount in total_costs.items()}
    pending = int((due - sum(settled.values())) / cent)
    priority = sorted(total_costs, key=lambda label: (settled[label] - total_costs[label], label))
    for label in priority[:pending]:
        settled[label] += cent
    return due, {label: str(amount) for label, amount in settled.items()}


def model(plate, ticket, policy):
    inputs = Changeover.read(policy, plate)
    if not isinstance(plate["loaded_units"], list) or not isinstance(policy["current_inks"], list):
        raise ValueError("色组须按照版序逐槽登记")
    mounted = [color.casefold() for color in plate["loaded_units"]]
    existing = [color.casefold() for color in policy["current_inks"]]
    if not set(ticket["colors"]) <= set(mounted):
        raise ValueError("承诺印色缺少对应色槽")
    positions = range(max(len(mounted), len(existing)))
    changes = sum((mounted[pos] if pos < len(mounted) else None) !=
                  (existing[pos] if pos < len(existing) else None) for pos in positions)
    minutes = inputs.retrieve + inputs.mount + inputs.wash_per_unit * changes
    waste = inputs.waste_per_unit * max(changes, 1)
    maintenance = nonnegative("版辊检修", plate["conditioning_yuan"])
    labor = minutes * inputs.operator_rate
    material = waste * inputs.web_cost
    cost, itemized = settle_components({"press_time": labor, "web_waste": material, "conditioning": maintenance})
    return {
        "minutes": float(minutes),
        "wash_units": changes,
        "waste_m": float(waste),
        "yuan": str(cost),
        "remaining_after": plate["remaining_impressions"] - ticket["quantity"],
        "components_yuan": itemized,
        "new_units": [index + 1 for index in positions if index >= len(existing)],
    }


def evaluate(case, ticket, editions, gate):
    policies = case["presses"]
    policy = policies[ticket["line"]]
    remaking = nonnegative("重制版辊", policy["new_plate_yuan"])
    inventory = {row["plate_id"]: row for row in editions["plates"]}
    feasible = []
    issues = []
    for candidate in gate["admitted"]:
        entry = inventory[candidate["id"]]
        try:
            costs = model(entry, ticket, policy)
        except (ValueError, TypeError, KeyError, AttributeError) as issue:
            issues.append({"id": candidate["id"], "status": "COST_UNAVAILABLE", "detail": str(issue)})
            continue
        relative = money(remaking - Decimal(costs["yuan"]))
        feasible.append(candidate | costs | {"savings_yuan": str(relative), "title": entry["title"],
                                               "revision": entry["revision"], "rack": entry["rack"]})
    return {"costed": feasible, "rejects": issues, "baseline_yuan": str(money(remaking))}
