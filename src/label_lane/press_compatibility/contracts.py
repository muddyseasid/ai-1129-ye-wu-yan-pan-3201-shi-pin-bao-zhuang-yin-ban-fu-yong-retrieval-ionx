from dataclasses import dataclass
from decimal import Decimal, InvalidOperation


def dimension(value):
    parsed = Decimal(str(value))
    if not parsed.is_finite() or parsed <= 0:
        raise ValueError("版辊尺寸无效")
    return parsed


@dataclass(frozen=True)
class MachinePlate:
    stock: str
    die: str
    lines: frozenset[str]
    width: Decimal
    circumference: Decimal
    inks: frozenset[str]
    low_migration: bool
    remaining: int

    @classmethod
    def parse(cls, row):
        if any(not isinstance(row[key], list) for key in ("lines", "colors")):
            raise ValueError("机台与色组必须逐项登记")
        allowance = row["remaining_impressions"]
        food_approval = row["low_migration"]
        if type(allowance) is not int or allowance < 0 or type(food_approval) is not bool:
            raise ValueError("寿命余额或迁移报告不明确")
        try:
            return cls(
                row["stock"].casefold(), row["die"].casefold(),
                frozenset(line.casefold() for line in row["lines"]), dimension(row["width_mm"]),
                dimension(row["circumference_mm"]), frozenset(ink.casefold() for ink in row["colors"]),
                food_approval, allowance,
            )
        except InvalidOperation as error:
            raise ValueError("印版尺寸无法解析") from error
