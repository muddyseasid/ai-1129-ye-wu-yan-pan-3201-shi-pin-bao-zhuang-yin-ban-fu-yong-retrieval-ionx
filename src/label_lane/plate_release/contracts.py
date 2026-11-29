from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from math import isfinite


@dataclass(frozen=True)
class ReleasePolicy:
    maximum: int
    min_savings: Decimal
    relevance_weight: float
    savings_weight: float

    @classmethod
    def read(cls, raw):
        maximum = raw.get("limit", 5)
        if type(maximum) is not int or not 1 <= maximum <= 30:
            raise ValueError("复用候选上限须是 1–30")
        try:
            savings = Decimal(str(raw.get("minimum_savings_yuan", 0)))
        except InvalidOperation as problem:
            raise ValueError("最低成本节约无效") from problem
        if not savings.is_finite() or savings < 0:
            raise ValueError("最低成本节约须为非负数")
        weight = float(raw.get("relevance_weight", 0.45))
        if not isfinite(weight) or not 0 <= weight <= 1:
            raise ValueError("权重须在零与一之间")
        return cls(maximum, savings, weight, 1 - weight)

    def why(self, candidate):
        yielded = Decimal(candidate["savings_yuan"])
        if yielded < self.min_savings:
            return "BELOW_REUSE_SAVINGS"
        return None
