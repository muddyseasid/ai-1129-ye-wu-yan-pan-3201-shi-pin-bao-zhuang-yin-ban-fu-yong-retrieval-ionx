from copy import deepcopy
from pathlib import Path
import json

import pytest

from label_lane.plate_release import run


def scenario(name="normal"):
    cases_path = Path(__file__).resolve().parents[1] / "sample_data" / "cases.json"
    return json.loads(cases_path.read_text(encoding="utf-8"))[name]


from label_lane.dieline_intent import run as intent
from label_lane.plate_editions import run as snapshot
from label_lane.ink_recall import run as recall
from label_lane.press_compatibility import run as gate
from label_lane.setup_estimate import run as quote


def release(sample):
    stages = {}
    for name, fn in (("dieline_intent", intent), ("plate_editions", snapshot), ("ink_recall", recall),
                     ("press_compatibility", gate), ("setup_estimate", quote)):
        stages[name] = fn(sample, stages)
    return run(sample, stages)


def test_default_job_saves_over_new_plate_baseline():
    result = release(scenario())
    assert len(result["results"]) >= 2
    assert float(result["results"][0]["yuan"]) < float(result["summary"]["baseline_yuan"])
    assert result["results"][0]["id"] == "P-17"


# TRAP-53

def test_unrelated_workorder_does_not_change_first_result():
    sample = scenario()
    expected = release(sample)
    batch = [release(item) for item in (scenario("empty"), deepcopy(sample), scenario("edge"))]
    assert batch[1] == expected


# TRAP-43

def test_no_eligible_candidate_returns_a_review_action():
    result = release(scenario("empty"))
    assert result["results"] == []
    assert result["summary"]["action"] == "REMAKE_OR_REVIEW"
    assert result["summary"]["released_count"] == 0


def test_cutoff_records_candidate_omitted_from_release():
    sample = scenario()
    sample["release"]["limit"] = 1
    evidence = release(sample)
    assert len(evidence["results"]) == 1
    assert any(row.get("status") == "AFTER_RESULT_LIMIT" for row in evidence["rejects"])


def test_emergency_color_change_reorders_candidate_by_cost():
    standard = release(scenario())
    emergency = release(scenario("edge"))
    assert [row["id"] for row in standard["results"]] == ["P-17", "P-26"]
    assert [row["id"] for row in emergency["results"]] == ["P-26", "P-17"]
    assert emergency["results"][0]["wash_units"] == 0
    assert emergency["results"][1]["wash_units"] == 2


def test_raising_saved_cost_boundary_records_quotes_rejected():
    sample = scenario()
    sample["release"]["minimum_savings_yuan"] = 500
    outcome = release(sample)
    assert outcome["results"] == []
    assert outcome["summary"]["costed_count"] == 2
    assert outcome["summary"]["rejected_on_savings"] == 2
    assert {row["id"] for row in outcome["rejects"] if row.get("status") == "BELOW_REUSE_SAVINGS"} == {"P-17", "P-26"}
