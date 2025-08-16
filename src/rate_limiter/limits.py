from dataclasses import dataclass
from typing import Union

_SECONDS = {
    "s": 1,
    "sec": 1,
    "second": 1,
    "seconds": 1,
    "m": 60,
    "min": 60,
    "minute": 60,
    "minutes": 60,
    "h": 3600,
    "hr": 3600,
    "hour": 3600,
    "hours": 3600,
    "d": 86400,
    "day": 86400,
    "days": 86400,
}

@dataclass(frozen=True)
class Rate:
    capacity: int
    interval: float  # seconds

    @classmethod
    def parse(cls, spec: Union[str, "Rate"]) -> "Rate":
        if isinstance(spec, Rate):
            return spec
        if not isinstance(spec, str):
            raise TypeError("rate spec must be str or Rate")

        # formats like: 10/s, 100 per minute, 200/min, 1000/hour
        s = spec.strip().lower().replace("per", "/").replace(" ", "")
        if "/" not in s:
            raise ValueError(f"Invalid rate spec '{spec}'")
        num, unit = s.split("/", 1)
        capacity = int(num)

        if unit not in _SECONDS:
            # accept plural/s variants
            if unit.endswith("s") and unit[:-1] in _SECONDS:
                unit = unit[:-1]
            elif unit == "ms":
                # micro-intervals: capacity per millisecond
                return cls(capacity=capacity, interval=0.001)
            else:
                raise ValueError(f"Unknown time unit '{unit}' in rate spec '{spec}'")
        return cls(capacity=capacity, interval=float(_SECONDS[unit]))

    @property
    def per_second(self) -> float:
        return self.capacity / self.interval
