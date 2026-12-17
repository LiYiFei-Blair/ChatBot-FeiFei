"""A small focus / break timer. Pure logic (no window), so it can be tested.

States: idle, focus, break. The clock is injectable so tests do not have to wait.
"""
from __future__ import annotations

import time


class FocusTimer:
    def __init__(self, clock=time.monotonic):
        self.clock = clock
        self.mode = "idle"            # idle | focus | break
        self.total = 0.0              # seconds the current run lasts
        self.paused = False
        self._left_at_pause = 0.0
        self._end = 0.0
        self._warned = False

    # -- control --------------------------------------------------------
    def start(self, minutes: float, mode: str = "focus"):
        self.mode, self.total, self.paused = mode, float(minutes) * 60, False
        self._end = self.clock() + self.total
        self._warned = False

    def stop(self):
        self.mode, self.paused, self.total = "idle", False, 0.0

    def pause(self) -> bool:
        if self.mode == "idle" or self.paused:
            return False
        self._left_at_pause = self.remaining()
        self.paused = True
        return True

    def resume(self) -> bool:
        if self.mode == "idle" or not self.paused:
            return False
        self._end = self.clock() + self._left_at_pause
        self.paused = False
        return True

    # -- reading --------------------------------------------------------
    @property
    def running(self) -> bool:
        return self.mode != "idle"

    def remaining(self) -> float:
        if self.mode == "idle":
            return 0.0
        if self.paused:
            return self._left_at_pause
        return max(0.0, self._end - self.clock())

    def progress(self) -> float:
        """0.0 at the start, 1.0 when done."""
        if self.mode == "idle" or self.total <= 0:
            return 0.0
        return min(1.0, max(0.0, 1 - self.remaining() / self.total))

    def label(self) -> str:
        s = int(self.remaining() + 0.999)
        return f"{s // 60:02d}:{s % 60:02d}"

    def poll(self):
        """Call often. Returns 'one_minute', 'focus_done', 'break_done' once each, else None."""
        if self.mode == "idle" or self.paused:
            return None
        left = self.remaining()
        if left <= 0:
            done = "focus_done" if self.mode == "focus" else "break_done"
            self.stop()
            return done
        if self.mode == "focus" and self.total > 180 and left <= 60 and not self._warned:
            self._warned = True
            return "one_minute"
        return None
