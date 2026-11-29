from .shortlist import evaluate


def run(case: dict, prior: dict) -> dict:
    if "plate_editions" not in prior:
        raise ValueError("缺少前置结果 plate_editions")
    if "ink_recall" not in prior:
        raise ValueError("缺少前置结果 ink_recall")
    if "press_compatibility" not in prior:
        raise ValueError("缺少前置结果 press_compatibility")
    if "setup_estimate" not in prior:
        raise ValueError("缺少前置结果 setup_estimate")
    return evaluate(case, prior["plate_editions"], prior["ink_recall"], prior["press_compatibility"], prior["setup_estimate"])
