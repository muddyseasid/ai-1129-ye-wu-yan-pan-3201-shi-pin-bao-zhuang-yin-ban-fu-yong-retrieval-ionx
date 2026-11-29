from .postings import evaluate


def run(case: dict, prior: dict) -> dict:
    if "dieline_intent" not in prior:
        raise ValueError("缺少前置结果 dieline_intent")
    if "plate_editions" not in prior:
        raise ValueError("缺少前置结果 plate_editions")
    return evaluate(case, prior["dieline_intent"], prior["plate_editions"])
