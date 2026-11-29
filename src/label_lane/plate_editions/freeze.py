from collections import defaultdict
import json

from .contracts import PlateEdition, timestamp


def version_book(rows, reference):
    identified = defaultdict(list)
    quarantined = []
    for position, edition in enumerate(rows):
        try:
            record = PlateEdition.decode(edition)
        except (ValueError, TypeError, KeyError, AttributeError) as problem:
            quarantined.append({"row": position, "status": "BAD_EDITION", "detail": str(problem)})
            continue
        if record.known_at(reference):
            identified[record.plate_id].append(record)
    return identified, quarantined


def latest_version(versions, as_of):
    revision = max(entry.revision for entry in versions)
    selected = [entry for entry in versions if entry.revision == revision]
    fingerprints = {json.dumps(entry.entry, sort_keys=True, ensure_ascii=False) for entry in selected}
    if len(fingerprints) > 1:
        return None, "REVISION_DIVERGENCE"
    latest = selected[0]
    if not latest.usable_at(as_of):
        return None, "EDITION_EXPIRED"
    if latest.retired:
        return None, "PLATE_RETIRED"
    return latest.entry | {"effective_period": latest.effective_period()}, None


def evaluate(case, ticket):
    reference = timestamp(ticket["as_of"])
    identified, quarantined = version_book(case["plates"], reference)
    visible_count = sum(len(versions) for versions in identified.values())
    suppressed_count = len(case["plates"]) - visible_count - len(quarantined)
    current = []
    for ident, versions in sorted(identified.items()):
        edition, rejection = latest_version(versions, reference)
        if rejection:
            quarantined.append({"id": ident, "status": rejection})
        else:
            current.append(edition)
    return {
        "plates": current,
        "rejects": quarantined,
        "input_count": len(case["plates"]),
        "frozen_count": len(current),
        "not_yet_visible": suppressed_count,
        "relevant_revision_count": visible_count,
    }
