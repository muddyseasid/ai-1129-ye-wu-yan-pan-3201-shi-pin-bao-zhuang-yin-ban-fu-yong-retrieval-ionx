from copy import deepcopy
from pathlib import Path
import json

import pytest

from label_lane.dieline_intent import run


def scenario(name="normal"):
    cases_path = Path(__file__).resolve().parents[1] / "sample_data" / "cases.json"
    return json.loads(cases_path.read_text(encoding="utf-8"))[name]


def test_ticket_preserves_dieline_id():
    sample = scenario()
    sample["ticket"]["die"] = "Ｄ－００８"
    assert run(sample, {})["die"] == "d-008"


def test_work_width_cm_to_mm():
    sample = scenario()
    sample["ticket"]["width"] = "43.2 cm"
    assert float(run(sample, {})["width_mm"]) == 432


def test_timestamp_is_explicit():
    sample = scenario()
    sample["as_of"] = "2026-11-01T13:00"
    with pytest.raises(ValueError, match="时区"):
        run(sample, {})


def test_deduplicate_required_inks():
    sample = scenario()
    sample["ticket"]["colors"] = ["CMYK", "cmyk", "白墨"]
    assert run(sample, {})["colors"] == ["cmyk", "白墨"]


@pytest.mark.parametrize("invalid_width", ["0mm", "nan", "inf", "-2cm", "卷宽不清"])
def test_unusable_roll_width_is_rejected(invalid_width):
    sample = scenario()
    sample["ticket"]["width"] = invalid_width
    with pytest.raises(ValueError, match="规格"):
        run(sample, {})


def test_query_mixes_full_width_work_identifier_and_phrase():
    sample = scenario()
    sample["query"] = "Ｄ－００８ 酸奶围标"
    result = run(sample, {})
    assert "d-008" in result["terms"]
    assert "酸奶" in result["terms"]
    assert "围标" in result["terms"]
