from dataclasses import dataclass
from datetime import datetime


def timestamp(value):
    stamp = datetime.fromisoformat(value)
    if stamp.tzinfo is None:
        raise ValueError("印版版本时间缺少时区")
    return stamp


@dataclass(frozen=True)
class PlateEdition:
    plate_id: str
    revision: int
    filed: datetime
    start: datetime
    end: datetime | None
    retired: bool
    entry: dict

    @classmethod
    def decode(cls, entry):
        revision = entry["revision"]
        if type(revision) is not int or revision < 1:
            raise ValueError("印版版次必须为正整数")
        if not isinstance(entry["plate_id"], str) or not entry["plate_id"].strip():
            raise ValueError("缺少印版卡号")
        end = timestamp(entry["end"]) if entry.get("end") else None
        start = timestamp(entry["live"])
        if end is not None and start >= end:
            raise ValueError("印版生效区间为空")
        if type(entry["retired"]) is not bool:
            raise ValueError("报废状态须明确")
        return cls(entry["plate_id"], revision, timestamp(entry["filed"]), start, end,
                   entry["retired"], dict(entry))

    def known_at(self, instant):
        return self.filed <= instant and self.start <= instant

    def usable_at(self, instant):
        return self.end is None or instant < self.end

    def effective_period(self):
        return {"filed": self.filed.isoformat(), "live": self.start.isoformat(),
                "end": self.end.isoformat() if self.end else None}
