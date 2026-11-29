from decimal import Decimal

from .contracts import ReleasePolicy


def annotate(entry, policy, baseline):
    amount = Decimal(entry["savings_yuan"])
    rate = float(amount / baseline) if baseline > 0 else 0.0
    relevance = min(1.0, 13 * entry["recall"] / 3)
    score = policy.relevance_weight * relevance + policy.savings_weight * rate
    row = entry | {"score": round(score, 8), "savings_ratio": round(rate, 8),
                   "relevance": round(relevance, 8), "disposition": "等待印前人工放行"}
    return row


def evaluate(case, editions, recall, gate, estimate):
    policy = ReleasePolicy.read(case.get("release", {}))
    baseline = Decimal(estimate["baseline_yuan"])
    demand = []
    denied = []
    for entry in estimate["costed"]:
        reason = policy.why(entry)
        if reason:
            denied.append({"id": entry["id"], "status": reason})
        else:
            demand.append(annotate(entry, policy, baseline))
    demand.sort(key=lambda row: (-row["score"], Decimal(row["yuan"]), row["id"]))
    visible = demand[:policy.maximum]
    omitted = [{"id": row["id"], "status": "AFTER_RESULT_LIMIT"} for row in demand[policy.maximum:]]
    rejects = [*editions["rejects"], *recall["rejects"], *gate["rejects"], *estimate["rejects"], *denied, *omitted]
    potential_ids = {row["id"] for row in recall["candidates"]}
    checked = len(gate["admitted"]) + len(gate["rejects"])
    quoted = len(estimate["costed"]) + len(estimate["rejects"])
    release_count = len(visible) + len(omitted) + len(denied)
    if checked != len(potential_ids) or quoted != len(gate["admitted"]) or release_count != len(estimate["costed"]):
        raise ValueError("印版数量与裁决账不一致")
    return {
        "results": visible,
        "rejects": rejects,
        "summary": {
            "baseline_yuan": str(baseline),
            "frozen_editions": editions["frozen_count"],
            "recalled_count": len(potential_ids),
            "checked_count": checked,
            "costed_count": len(estimate["costed"]),
            "cost_failed_count": len(estimate["rejects"]),
            "not_yet_visible": editions["not_yet_visible"],
            "unmatched_query": recall["unmatched_terms"],
            "rejected_on_savings": len(denied),
            "above_display_limit": len(omitted),
            "action": "REVIEW_REUSE" if visible else "REMAKE_OR_REVIEW",
            "released_count": len(visible),
        },
    }
