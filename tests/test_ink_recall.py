from copy import deepcopy
from pathlib import Path
import json

import pytest

from label_lane.ink_recall import run


def scenario(name="normal"):
    cases_path = Path(__file__).resolve().parents[1] / "sample_data" / "cases.json"
    return json.loads(cases_path.read_text(encoding="utf-8"))[name]


from label_lane.dieline_intent import run as interpret
from label_lane.plate_editions import run as freeze
from label_lane.ink_recall.postings import fuse


def index(sample):
    ticket = interpret(sample, {})
    edition = freeze(sample, {"dieline_intent": ticket})
    return run(sample, {"dieline_intent": ticket, "plate_editions": edition})


# TRAP-50

def test_reciprocal_rank_fusion_is_invariant_to_scale():
    a, evidence = fuse({"ink": {"P-01": 7, "P-02": 1}, "die": {"P-01": 1, "P-02": 2}})
    b, _ = fuse({"ink": {"P-01": 70000, "P-02": 10000}, "die": {"P-01": 1, "P-02": 2}})
    assert a == b
    assert evidence["P-01"] == {"ink": 1, "die": 2}


def test_unmatched_phrase_does_not_trigger_dimension_fallback():
    sample = scenario()
    sample["query"] = "远洋帆板"
    assert index(sample)["candidates"] == []


def test_tied_channel_ranks_do_not_favor_lexical_id():
    ranking, _ = fuse({"spot": {"z": 3, "a": 3}})
    assert ranking["a"] == ranking["z"]


def test_broken_color_field_isolated_before_indexing():
    sample = scenario()
    sample["plates"][-1]["colors"] = 0
    result = index(sample)
    assert {"id": sample["plates"][-1]["plate_id"], "status": "BAD_INDEX_FIELDS"} in result["rejects"]


def test_partial_query_records_word_missing_from_catalogue():
    sample = scenario()
    sample["query"] = "酸奶 海报"
    evidence = index(sample)
    assert evidence["unmatched_terms"] == ["海报"]
    assert evidence["term_document_frequency"]["酸奶"] >= 2
    assert all("海报" not in result["terms"] for result in evidence["candidates"])


def test_query_repetition_does_not_change_document_frequency_or_rank():
    sample = scenario()
    previous = index(sample)
    sample["query"] = "酸奶 酸奶 酸奶"
    reissued = index(sample)
    assert reissued == previous
