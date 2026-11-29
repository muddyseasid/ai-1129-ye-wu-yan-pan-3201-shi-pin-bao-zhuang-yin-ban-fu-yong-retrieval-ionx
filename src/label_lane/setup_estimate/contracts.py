from dataclasses import dataclass
from decimal import Decimal, InvalidOperation


def nonnegative(tag, value):
    try:
        amount = Decimal(str(value))
    except InvalidOperation as error:
        raise ValueError(f"无效的成本字段 {tag}") from error
    if not amount.is_finite() or amount < 0:
        raise ValueError(f"成本字段 {tag} 必须为非负有限值")
    return amount


@dataclass(frozen=True)
class Changeover:
    retrieve: Decimal
    mount: Decimal
    wash_per_unit: Decimal
    operator_rate: Decimal
    waste_per_unit: Decimal
    web_cost: Decimal

    @classmethod
    def read(cls, policy, plate):
        return cls(
            nonnegative("库位取件分钟", policy["rack_minutes"][plate["rack"]]),
            nonnegative("装版分钟", policy["mount_min"]),
            nonnegative("洗墨分钟", policy["wash_min"]),
            nonnegative("每分钟机台费", policy["line_rate"]),
            nonnegative("每组启印米数", policy["waste_m"]),
            nonnegative("一米卷材价", policy["price_per_meter"]),
        )
