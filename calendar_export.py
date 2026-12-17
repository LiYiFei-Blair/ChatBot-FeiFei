"""Turn the student's confirmed deadlines into a standard .ics calendar file.

Apple Calendar, Google Calendar and Outlook all open .ics. Times are written as local
("floating") times, so a 14:00 deadline shows as 14:00 wherever the student's calendar is set.
Each deadline gets two alerts: 09:00 the day before, and an hour before (or 09:00 on the day
for deadlines without a time).
"""
from __future__ import annotations

import hashlib
from datetime import date, datetime, timedelta


def _esc(text: str) -> str:
    return (text.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,")
            .replace("\r", "").replace("\n", "\\n"))


def _fold(line: str) -> list[str]:
    """RFC 5545: lines are at most 75 bytes; continuation lines start with a space."""
    out, cur, size = [], "", 0
    for ch in line:
        n = len(ch.encode("utf-8"))
        if size + n > 74:
            out.append(cur)
            cur, size = " " + ch, 1 + n
        else:
            cur += ch
            size += n
    out.append(cur)
    return out


def _parse_time(t: str | None):
    if not t:
        return None
    try:
        h, m = t.split(":")
        return int(h), int(m)
    except (ValueError, AttributeError):
        return None


def build_ics(items: list[dict], today: date | None = None, now: datetime | None = None) -> str:
    today = today or date.today()
    stamp = (now or datetime.utcnow()).strftime("%Y%m%dT%H%M%SZ")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//FeiFei//UAL pocket pet//EN",
             "CALSCALE:GREGORIAN", "X-WR-CALNAME:FeiFei deadlines"]
    for it in sorted(items, key=lambda i: (i["due"], i.get("time") or "")):
        due = date.fromisoformat(it["due"])
        if due < today:
            continue
        uid = hashlib.sha1(f"{it['course']}|{it['due']}|{it.get('time')}".encode()).hexdigest()[:20] + "@feifei.local"
        src = it.get("source", {})
        page = f", p.{src['page']}" if src.get("page") else ""
        note = f"{it.get('task', '')}\nFrom {src.get('file', 'your brief')}{page}."
        if src.get("year_guessed"):
            note += "\nThe year was guessed. Please check it."
        hm = _parse_time(it.get("time"))
        ev = ["BEGIN:VEVENT", f"UID:{uid}", f"DTSTAMP:{stamp}", f"SUMMARY:{_esc('DUE: ' + it['course'])}",
              f"DESCRIPTION:{_esc(note)}"]
        if hm:
            start = datetime(due.year, due.month, due.day, hm[0], hm[1])
            ev += [f"DTSTART:{start:%Y%m%dT%H%M%S}", f"DTEND:{start + timedelta(minutes=30):%Y%m%dT%H%M%S}"]
            same_day_alarm = "-PT1H"
        else:
            ev += [f"DTSTART;VALUE=DATE:{due:%Y%m%d}", f"DTEND;VALUE=DATE:{due + timedelta(days=1):%Y%m%d}"]
            same_day_alarm = "PT9H"
        for trig, label in (("-PT15H" if not hm else _day_before_9(hm), "Due tomorrow"), (same_day_alarm, "Due today")):
            ev += ["BEGIN:VALARM", "ACTION:DISPLAY", f"DESCRIPTION:{_esc(label + ': ' + it['course'])}",
                   f"TRIGGER:{trig}", "END:VALARM"]
        ev.append("END:VEVENT")
        lines += ev
    lines.append("END:VCALENDAR")
    out = []
    for l in lines:
        out.extend(_fold(l))
    return "\r\n".join(out) + "\r\n"


def _day_before_9(hm) -> str:
    """Alarm trigger for 09:00 the previous day, relative to a timed event."""
    minutes = (24 * 60 - 9 * 60) + (hm[0] * 60 + hm[1])   # from 09:00 yesterday to the event
    return f"-PT{minutes}M"
