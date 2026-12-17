"""The maths of a scroll wheel (like the iPhone timer picker), kept apart from any window so it can be tested."""
from __future__ import annotations


class WheelModel:
    def __init__(self, n: int, index: int = 0):
        self.n = max(1, n)
        self.pos = float(min(max(index, 0), self.n - 1))   # fractional row in the middle of the wheel
        self.target: float | None = None                   # row it is gliding to

    def _clamp(self, v: float) -> float:
        return min(max(v, 0.0), self.n - 1.0)

    def index(self) -> int:
        return int(round(self.pos))

    def set_index(self, i: int):
        self.pos, self.target = self._clamp(float(i)), None

    def nudge(self, rows: float):
        """Move by a (fractional) number of rows, e.g. while dragging or on a trackpad."""
        self.pos, self.target = self._clamp(self.pos + rows), None

    def go_to(self, i: float):
        self.target = self._clamp(round(i))

    def snap(self):
        """Settle on the nearest row."""
        self.target = float(self.index())

    def step(self) -> bool:
        """One animation frame. True while still gliding."""
        if self.target is None:
            return False
        d = self.target - self.pos
        if abs(d) < 0.01:
            self.pos, self.target = self.target, None
            return False
        self.pos += d * 0.3
        return True
