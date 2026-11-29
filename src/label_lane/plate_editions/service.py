from .freeze import evaluate


def run(case: dict, prior: dict) -> dict:
    if "dieline_intent" not in prior:
        raise ValueError("缺少前置结果 dieline_intent")
    return evaluate(case, prior["dieline_intent"])
