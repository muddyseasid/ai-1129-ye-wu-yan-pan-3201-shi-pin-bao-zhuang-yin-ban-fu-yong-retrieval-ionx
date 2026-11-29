from dataclasses import dataclass
from math import isfinite
from unicodedata import normalize


@dataclass(frozen=True)
class PlateTokens:
    key: str
    title: str
    tags: tuple[str, ...]
    inks: frozenset[str]
    die: str
    circumference: float

    @classmethod
    def read(cls, plate):
        for field in ("keywords", "colors"):
            if not isinstance(plate[field], list) or any(not isinstance(x, str) for x in plate[field]):
                raise ValueError("印版关键词和印色必须为数组")
        distance = float(plate["circumference_mm"])
        if not isfinite(distance) or distance <= 0:
            raise ValueError("版辊周长不合法")
        return cls(
            plate["plate_id"],
            normalize("NFKC", plate["title"]).casefold(),
            tuple(normalize("NFKC", tag).casefold() for tag in plate["keywords"]),
            frozenset(normalize("NFKC", ink).casefold() for ink in plate["colors"]),
            normalize("NFKC", plate["die"]).casefold(),
            distance,
        )

    def contains(self, token):
        return token in self.title or any(token in tag for tag in self.tags)
