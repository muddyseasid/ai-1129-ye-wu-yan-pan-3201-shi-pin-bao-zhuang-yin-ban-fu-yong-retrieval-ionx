from datetime import datetime, timezone
from re import findall

from .contracts import PressTicket, text


def tokenize(query):
    phrases = findall(r"[a-z0-9]+(?:-[a-z0-9]+)*|[\u3400-\u9fff]+", text(query))
    terms = []
    for phrase in phrases:
        terms.append(phrase)
        if len(phrase) > 2 and "\u3400" <= phrase[0] <= "\u9fff":
            terms.extend(phrase[i:i+2] for i in range(len(phrase)-1))
    return list(dict.fromkeys(terms))


def evaluate(case):
    ticket = PressTicket.load(case)
    if not isinstance(case["query"], str) or len(case["query"]) > 500:
        raise ValueError("查询长度上限为 500 字符")
    as_of = datetime.fromisoformat(case["as_of"])
    if as_of.tzinfo is None:
        raise ValueError("冻结时间必须含时区")
    job_code = case.get("job_number", "")
    if not isinstance(job_code, str) or len(job_code) > 40:
        raise ValueError("工单编号无效")
    return {
        "job_number": job_code,
        "requested_units": len(ticket.colors),
        "line": ticket.line,
        "stock": ticket.stock,
        "die": ticket.die,
        "circumference_mm": str(ticket.circumference),
        "width_mm": str(ticket.width),
        "colors": list(ticket.colors),
        "quantity": ticket.quantity,
        "food_contact": ticket.food_contact,
        "as_of": as_of.astimezone(timezone.utc).isoformat(),
        "terms": tokenize(case["query"]),
    }
