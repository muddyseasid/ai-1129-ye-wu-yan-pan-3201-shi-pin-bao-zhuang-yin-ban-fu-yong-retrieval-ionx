from copy import deepcopy
from pathlib import Path
import json

import pytest

from label_lane.press_compatibility import run


def scenario(name="normal"):
    cases_path = Path(__file__).resolve().parents[1] / "sample_data" / "cases.json"
    return json.loads(cases_path.read_text(encoding="utf-8"))[name]


from label_lane.dieline_intent import run as interpret


def assess(sample, plate):
    ticket = interpret(sample, {})
    return run(sample, {"dieline_intent": ticket, "plate_editions": {"plates": [plate]},
                        "ink_recall": {"candidates": [{"id": plate["plate_id"], "recall": 0.1}]}})


def test_missing_migration_report_is_a_hard_gate():
    sample = scenario()
    plate = sample["plates"][0] | {"low_migration": False}
    answer = assess(sample, plate)
    assert answer["admitted"] == []
    assert "MIGRATION_REPORT_MISSING" in answer["rejects"][0]["reasons"]


def test_exact_repeat_tolerance_is_admitted():
    sample = scenario()
    plate = sample["plates"][0] | {"circumference_mm": "508.15"}
    assert len(assess(sample, plate)["admitted"]) == 1


def test_dieline_does_not_cancel_web_width_check():
    sample = scenario()
    plate = sample["plates"][0] | {"width_mm": "419.99"}
    assert assess(sample, plate)["rejects"][0]["reasons"] == ["WEB_WIDTH"]


def test_line_wear_equal_to_job_quantity_passes():
    sample = scenario()
    source = sample["plates"][0] | {"remaining_impressions": sample["ticket"]["quantity"]}
    assert assess(sample, source)["admitted"][0]["id"] == source["plate_id"]


def test_food_ink_and_width_reasons_remain_visible_together():
    sample = scenario()
    original = sample["plates"][0]
    plate = original | {"colors": ["CMYK"], "low_migration": False, "width_mm": "461"}
    outcome = assess(sample, plate)
    assert outcome["passed"] == 0
    assert outcome["checked"] == outcome["quarantined"] == 1
    assert set(outcome["rejects"][0]["reasons"]) == {"MISSING_INK_UNIT", "MIGRATION_REPORT_MISSING", "WEB_WIDTH"}
