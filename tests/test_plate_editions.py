from copy import deepcopy
from pathlib import Path
import json

import pytest

from label_lane.plate_editions import run


def scenario(name="normal"):
    cases_path = Path(__file__).resolve().parents[1] / "sample_data" / "cases.json"
    return json.loads(cases_path.read_text(encoding="utf-8"))[name]


def frozen(sample):
    return run(sample, {"dieline_intent": {"as_of": sample["as_of"]}})


# TRAP-42

def test_late_filing_cannot_replace_known_plate():
    result = frozen(scenario())
    assert next(x for x in result["plates"] if x["plate_id"] == "P-17")["revision"] == 2


# TRAP-25

def test_conflicting_same_revision_is_quarantined():
    sample = scenario()
    original = next(x for x in sample["plates"] if x["plate_id"] == "P-17" and x["revision"] == 2)
    sample["plates"].append(original | {"title": "冲突版"})
    assert {"id": "P-17", "status": "REVISION_DIVERGENCE"} in frozen(sample)["rejects"]


def test_end_instant_excludes_edition_without_revival():
    sample = scenario()
    current = next(x for x in sample["plates"] if x["plate_id"] == "P-17" and x["revision"] == 2)
    current["end"] = sample["as_of"]
    rec = frozen(sample)
    assert "P-17" not in {x["plate_id"] for x in rec["plates"]}
    assert {"id": "P-17", "status": "EDITION_EXPIRED"} in rec["rejects"]


def test_bad_version_cannot_break_other_rows():
    sample = scenario()
    sample["plates"].append({"plate_id": "BAD", "revision": 0})
    rec = frozen(sample)
    assert rec["frozen_count"] >= 2
    assert rec["rejects"][-1]["status"] in {"BAD_EDITION", "PLATE_RETIRED"}
    assert any(row.get("row") == len(sample["plates"]) - 1 for row in rec["rejects"])


def test_freeze_counts_separately_unrecorded_and_relevant_rows():
    sample = scenario()
    outcome = frozen(sample)
    assert outcome["not_yet_visible"] == 1
    assert outcome["relevant_revision_count"] + outcome["not_yet_visible"] == outcome["input_count"]
    assert outcome["frozen_count"] < outcome["relevant_revision_count"]


def test_retired_revision_blocks_prior_usable_edition():
    sample = scenario()
    current = sample["plates"][0]
    current["retired"] = True
    frozen_view = frozen(sample)
    assert current["plate_id"] not in {entry["plate_id"] for entry in frozen_view["plates"]}
    assert {"id": current["plate_id"], "status": "PLATE_RETIRED"} in frozen_view["rejects"]
