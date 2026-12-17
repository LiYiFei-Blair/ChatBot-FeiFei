"""Remembers only what the student has confirmed. One small JSON file, easy to delete."""
from __future__ import annotations

import json
import os
from datetime import date
from pathlib import Path

from brief_reader import Candidate

DEFAULT_PATH = Path(__file__).parent / "term_data.json"


class TermStore:
    def __init__(self, path: str | Path = DEFAULT_PATH):
        self.path = Path(path)
        self.briefs_path = self.path.with_name(self.path.stem + "_briefs.json")
        self.data = {"items": [], "timetable": {}, "settings": {}}
        if self.path.exists():
            try:
                self.data.update(json.loads(self.path.read_text(encoding="utf-8")))
            except (json.JSONDecodeError, OSError):
                pass  # a damaged file starts fresh rather than crashing the pet

    # -- writing --------------------------------------------------------
    def save(self):
        """Write to a temporary file first, so a crash can never leave half a file behind."""
        tmp = self.path.with_suffix(self.path.suffix + ".tmp")
        tmp.write_text(json.dumps(self.data, indent=2, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, self.path)

    def add_confirmed(self, cand: Candidate, course: str) -> bool:
        """Add one confirmed deadline. Returns False if the same one is already stored."""
        item = {
            "course": course,
            "task": cand.sentence,
            "due": cand.due.isoformat(),
            "time": cand.time,
            "source": {"file": cand.source_file, "page": cand.page, "year_guessed": cand.year_guessed},
        }
        for it in self.data["items"]:
            if it["due"] == item["due"] and it.get("time") == item["time"] and it["course"] == course:
                return False
        self.data["items"].append(item)
        self.save()
        return True

    def forget(self):
        """Delete everything the pet knows about the student's term."""
        self.data = {"items": [], "timetable": {}, "settings": {}}
        for p in (self.path, self.briefs_path):
            if p.exists():
                p.unlink()

    # -- brief text (so the student can ask questions about it) -----------
    def briefs(self) -> list[dict]:
        try:
            return json.loads(self.briefs_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return []

    def add_brief(self, file: str, course: str, pages) -> None:
        """Keep the text of a brief the student confirmed, on this computer only."""
        keep = [b for b in self.briefs() if b["file"] != file]
        keep.append({"file": file, "course": course, "pages": [[p, t] for p, t in pages]})
        tmp = self.briefs_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(keep, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, self.briefs_path)

    # -- focus sessions ---------------------------------------------------
    def add_focus_session(self, day: date) -> int:
        log = self.data.setdefault("settings", {}).setdefault("focus_sessions", {})
        log[day.isoformat()] = log.get(day.isoformat(), 0) + 1
        self.save()
        return log[day.isoformat()]

    # -- reading --------------------------------------------------------
    def upcoming(self, today: date | None = None, within_days: int | None = None):
        today = today or date.today()
        rows = []
        for it in self.data["items"]:
            due = date.fromisoformat(it["due"])
            left = (due - today).days
            if left < 0:
                continue
            if within_days is not None and left > within_days:
                continue
            rows.append((left, due, it))
        return sorted(rows, key=lambda r: (r[1], r[2].get("time") or ""))

    def has_items(self) -> bool:
        return bool(self.data["items"])

    # -- settings -------------------------------------------------------
    @property
    def daily_reminder(self) -> bool:
        return bool(self.data.get("settings", {}).get("daily_reminder"))

    @daily_reminder.setter
    def daily_reminder(self, on: bool):
        self.data.setdefault("settings", {})["daily_reminder"] = bool(on)
        self.save()
