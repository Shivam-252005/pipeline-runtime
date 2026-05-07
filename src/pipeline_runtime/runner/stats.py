from __future__ import annotations

from dataclasses import dataclass


@dataclass
class OnlineStats:
    """Online statistics for streaming values.

    This is used for:
    - per-row latencies
    - payload sizes
    - any numeric counters where holding the full sample set is undesirable
    """

    n: int = 0
    min_value: float = 0.0
    max_value: float = 0.0
    mean: float = 0.0

    def add(self, x: float) -> None:
        x = float(x)
        if self.n == 0:
            self.n = 1
            self.min_value = x
            self.max_value = x
            self.mean = x
            return
        self.n += 1
        if x < self.min_value:
            self.min_value = x
        if x > self.max_value:
            self.max_value = x
        # numerically stable enough for typical batch sizes
        self.mean += (x - self.mean) / self.n

    def to_dict(self) -> dict[str, float | int]:
        return {
            "n": int(self.n),
            "min": float(self.min_value) if self.n else 0.0,
            "max": float(self.max_value) if self.n else 0.0,
            "mean": float(self.mean) if self.n else 0.0,
        }

