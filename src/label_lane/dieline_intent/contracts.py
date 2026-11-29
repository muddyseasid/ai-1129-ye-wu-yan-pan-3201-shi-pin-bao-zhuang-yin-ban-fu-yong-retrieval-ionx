from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from unicodedata import normalize


def text(value):
    if not isinstance(value, str):
        raise ValueError("工单文本必须为字符串")
    return normalize("NFKC", value).strip().casefold()


def measurement(value, unit):
    raw = text(str(value))
    factor = Decimal(1)
    if raw.endswith(unit):
        raw = raw[:-len(unit)].strip()
    elif unit == "mm" and raw.endswith("cm"):
        raw = raw[:-2].strip()
        factor = Decimal(10)
    try:
        amount = Decimal(raw) * factor
    except InvalidOperation as error:
        raise ValueError("无效的工单规格") from error
    if not amount.is_finite() or amount <= 0:
        raise ValueError("工单规格必须是正有限数")
    return amount


@dataclass(frozen=True)
class PressTicket:
    line: str
    stock: str
    die: str
    circumference: Decimal
    width: Decimal
    colors: tuple[str, ...]
    quantity: int
    food_contact: bool

    @classmethod
    def load(cls, case):
        detail = case["ticket"]
        if not isinstance(detail["colors"], list) or any(not isinstance(v, str) for v in detail["colors"]):
            raise ValueError("印色须逐项填报")
        colors = tuple(dict.fromkeys(text(color) for color in detail["colors"] if color.strip()))
        quantity = detail["quantity"]
        if type(quantity) is not int or quantity <= 0:
            raise ValueError("承印量须为正整数")
        if not colors or len(colors) > 8:
            raise ValueError("印色须为 1–8 种")
        if type(detail["food_contact"]) is not bool:
            raise ValueError("食品接触条件须明确")
        keys = [text(detail[k]) for k in ("line", "stock", "die")]
        if not all(keys):
            raise ValueError("机台、卷材和刀模均为必填项")
        return cls(*keys, measurement(detail["circumference"], "mm"),
                   measurement(detail["width"], "mm"), colors, quantity, detail["food_contact"])
