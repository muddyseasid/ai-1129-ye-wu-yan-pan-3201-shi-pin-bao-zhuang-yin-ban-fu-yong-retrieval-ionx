from copy import deepcopy
from pathlib import Path
import json

import pytest

from label_lane.setup_estimate import run


def scenario(name="normal"):
    cases_path = Path(__file__).resolve().parents[1] / "sample_data" / "cases.json"
    return json.loads(cases_path.read_text(encoding="utf-8"))[name]


from label_lane.dieline_intent import run as interpret


def quote(sample, plate):
    ticket = interpret(sample, {})
    return run(sample, {"dieline_intent": ticket, "plate_editions": {"plates": [plate]},
                        "press_compatibility": {"admitted": [{"id": plate["plate_id"], "recall": 0.18}]}})


def test_same_colors_different_slots_still_need_wash():
    sample = scenario()
    plate = sample["plates"][0] | {"loaded_units": ["白墨", "CMYK"]}
    assert quote(sample, plate)["costed"][0]["wash_units"] == 2


def test_explicit_cost_calculation():
    sample = scenario()
    assert quote(sample, sample["plates"][0])["costed"][0]["yuan"] == "44.40"


def test_null_rate_or_unknown_rack_isolates_estimate():
    sample = scenario()
    plate = sample["plates"][0] | {"rack": "不存在"}
    assert quote(sample, plate)["rejects"][0]["status"] == "COST_UNAVAILABLE"


def test_waste_has_startup_minimum_with_no_wash():
    sample = scenario()
    result = quote(sample, sample["plates"][0])["costed"][0]
    assert result["wash_units"] == 0 and result["waste_m"] == 6


def test_line_labor_waste_and_conditioning_are_itemized():
    from decimal import Decimal

    sample = scenario()
    row = quote(sample, sample["plates"][0])["costed"][0]
    assert row["components_yuan"] == {"press_time": "30.00", "web_waste": "2.40", "conditioning": "12.00"}
    subtotal = sum(Decimal(value) for value in row["components_yuan"].values())
    assert subtotal == Decimal(row["yuan"])


def test_missing_ordered_tint_slot_blocks_quote():
    sample = scenario()
    broken = sample["plates"][0] | {"loaded_units": ["CMYK"]}
    estimate = quote(sample, broken)
    assert estimate["costed"] == []
    assert estimate["rejects"][0]["status"] == "COST_UNAVAILABLE"


def test_small_cost_components_reconcile_to_rounded_invoice():
    sample = scenario()
    rates = sample["presses"]["flexo-4"]
    rates["line_rate"] = "0.0004"
    rates["price_per_meter"] = "0.0008"
    plate = sample["plates"][0] | {"conditioning_yuan": "0.0048"}
    slip = quote(sample, plate)["costed"][0]
    assert slip["yuan"] == "0.01"
    assert slip["components_yuan"] == {"press_time": "0.00", "web_waste": "0.00", "conditioning": "0.01"}
