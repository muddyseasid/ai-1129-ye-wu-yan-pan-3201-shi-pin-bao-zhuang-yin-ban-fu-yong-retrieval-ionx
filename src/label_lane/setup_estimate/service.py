from .economics import evaluate


def run(case: dict, prior: dict) -> dict:
    if "dieline_intent" not in prior:
        raise ValueError("缺少前置结果 dieline_intent")
    if "plate_editions" not in prior:
        raise ValueError("缺少前置结果 plate_editions")
    if "press_compatibility" not in prior:
        raise ValueError("缺少前置结果 press_compatibility")
    return evaluate(case, prior["dieline_intent"], prior["plate_editions"], prior["press_compatibility"])
