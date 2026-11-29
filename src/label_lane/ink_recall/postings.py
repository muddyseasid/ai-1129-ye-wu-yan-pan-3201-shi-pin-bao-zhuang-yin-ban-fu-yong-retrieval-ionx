from collections import Counter, defaultdict
from math import log1p

from .contracts import PlateTokens


def fuse(channels, offset=12):
    totals = defaultdict(float)
    evidence = defaultdict(dict)
    for name, values in channels.items():
        visible = [(ident, score) for ident, score in values.items() if score > 0]
        ordered = sorted(visible, key=lambda item: (-item[1], item[0]))
        rank = 0
        last_score = None
        for index, (ident, raw) in enumerate(ordered, start=1):
            if raw != last_score:
                rank = index
                last_score = raw
            totals[ident] += 1 / (offset + rank)
            evidence[ident][name] = rank
    return totals, evidence


def evaluate(case, ticket, edition):
    tokens = ticket["terms"]
    entries = []
    defects = []
    for plate in edition["plates"]:
        try:
            entries.append(PlateTokens.read(plate))
        except (ValueError, TypeError, KeyError):
            defects.append({"id": plate["plate_id"], "status": "BAD_INDEX_FIELDS"})
    postings = {item.key: [term for term in tokens if item.contains(term)] for item in entries}
    query_document_frequency = Counter(term for hit in postings.values() for term in hit)
    terms = {}
    dice = {}
    overlap = {}
    wanted = set(ticket["colors"])
    for item in entries:
        hit = postings[item.key]
        if tokens and not hit:
            continue
        terms[item.key] = sum(log1p((len(entries) + 1) / (query_document_frequency[token] + 1)) for token in hit)
        discrepancy = abs(item.circumference - float(ticket["circumference_mm"]))
        dice[item.key] = (1 + (item.die == ticket["die"])) / (1 + discrepancy)
        overlap[item.key] = 2 * len(wanted & item.inks) / max(len(wanted) + len(item.inks), 1)
    totals, evidence = fuse({"terms": terms, "dieline": dice, "inks": overlap})
    candidates = []
    for key in sorted(totals):
        hits = {term: query_document_frequency[term] for term in postings[key]}
        candidates.append({"id": key, "recall": totals[key], "ranks": evidence[key], "terms": hits})
    return {
        "candidates": candidates,
        "rejects": defects,
        "term_document_frequency": dict(query_document_frequency),
        "unmatched_terms": [term for term in tokens if term not in query_document_frequency],
        "indexed_plate_count": len(entries),
        "recalled_for_ink_count": len(overlap),
    }
