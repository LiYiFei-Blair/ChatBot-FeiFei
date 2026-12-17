"""Read an assessment brief or handbook and propose deadlines for the student to confirm.

Nothing here is trusted blindly: every candidate keeps the sentence it came from and
the page number, so the student can check it. Dates with a guessed year are flagged.
Pure Python plus pypdf / python-docx (both optional, only needed for those file types).
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

MAX_BYTES = 20_000_000   # refuse huge files rather than freeze the pet
MAX_PAGES = 300

MONTHS = {
    "jan": 1, "january": 1, "feb": 2, "february": 2, "mar": 3, "march": 3,
    "apr": 4, "april": 4, "may": 5, "jun": 6, "june": 6, "jul": 7, "july": 7,
    "aug": 8, "august": 8, "sep": 9, "sept": 9, "september": 9, "oct": 10,
    "october": 10, "nov": 11, "november": 11, "dec": 12, "december": 12,
}
_MON = "|".join(sorted(MONTHS, key=len, reverse=True))
_WD = r"(?:mon|tue|tues|wed|thu|thur|thurs|fri|sat|sun)[a-z]*\.?"

# 18 December 2025 / 18th Dec / Thursday 18 December
RE_DMY = re.compile(
    rf"(?:{_WD},?\s+)?(?P<d>\d{{1,2}})(?:st|nd|rd|th)?(?:\s+of)?\s+(?P<m>{_MON})\b\.?(?:,?\s+(?P<y>\d{{4}}))?",
    re.I)
# December 18, 2025 / Dec 18th
RE_MDY = re.compile(
    rf"\b(?P<m>{_MON})\b\.?\s+(?P<d>\d{{1,2}})(?:st|nd|rd|th)?\b(?:,?\s+(?P<y>\d{{4}}))?", re.I)
# 18/12/2025 (UK day first) and 2025-12-18
RE_NUM = re.compile(r"\b(?P<d>\d{1,2})[/.](?P<m>\d{1,2})[/.](?P<y>\d{2,4})\b")
RE_ISO = re.compile(r"\b(?P<y>\d{4})-(?P<m>\d{2})-(?P<d>\d{2})\b")
RE_TIME = re.compile(
    r"\b(?:(?P<h>\d{1,2})[:.](?P<min>\d{2})\s*(?P<ap>am|pm)?|(?P<h2>\d{1,2})\s*(?P<ap2>am|pm)|(?P<word>noon|midday|midnight))\b",
    re.I)

DEADLINE_WORDS = re.compile(
    r"\b(deadline|due|submit|submitted|submission|submissions|hand[- ]?in|handed in|upload(?:ed)?|"
    r"must be (?:received|in)|no later than|by\s+\d)", re.I)
OTHER_WORDS = re.compile(
    r"\b(released?|issued|published|feedback|marks? (?:returned|released)|available from|starts?|begins?|"
    r"workshop|tutorial|lecture|seminar|term|holiday|closed|opens?|exhibition|crit|presentation day)\b", re.I)


@dataclass
class Candidate:
    due: date
    time: str | None          # "14:00" or None
    sentence: str             # the sentence it came from, for checking
    page: int | None
    kind: str                 # "deadline" or "other"
    year_guessed: bool = False
    source_file: str = ""

    def label(self) -> str:
        t = f", {self.time}" if self.time else ""
        return f"{self.due.strftime('%a %d %b %Y')}{t}"


def read_pages(path: str | Path) -> list[tuple[int | None, str]]:
    """Return [(page_number, text)] for .pdf, .docx, .txt, .md."""
    p = Path(path).expanduser()
    suffix = p.suffix.lower()
    if not p.exists():
        raise FileNotFoundError(f"I can't find {p}")
    if p.stat().st_size > MAX_BYTES:
        raise ValueError(f"That file is over {MAX_BYTES // 1_000_000} MB. Try just the assessment brief.")
    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError as e:
            raise RuntimeError("Reading PDFs needs pypdf: pip install pypdf") from e
        reader = PdfReader(str(p))
        if len(reader.pages) > MAX_PAGES:
            raise ValueError(f"That PDF has over {MAX_PAGES} pages. Try just the assessment brief.")
        return [(i + 1, (pg.extract_text() or "")) for i, pg in enumerate(reader.pages)]
    if suffix == ".docx":
        try:
            import docx
        except ImportError as e:
            raise RuntimeError("Reading .docx needs python-docx: pip install python-docx") from e
        d = docx.Document(str(p))
        parts = [para.text for para in d.paragraphs]
        for table in d.tables:
            for row in table.rows:
                parts.append("  ".join(c.text for c in row.cells))
        return [(None, "\n".join(parts))]
    if suffix in (".txt", ".md"):
        return [(None, p.read_text(encoding="utf-8", errors="replace"))]
    raise ValueError(f"I can read .pdf, .docx, .txt and .md files, not {suffix or 'this type'}")


_ANY_REF = date(2000, 1, 1)  # only used to ask "does this line contain a date?"


def _units(text: str) -> list[str]:
    """Split into checkable units: lines, merged with a short label line above, then sentences."""
    lines = [re.sub(r"\s+", " ", l).strip() for l in text.splitlines()]
    merged, i = [], 0
    while i < len(lines):
        cur = lines[i]
        if not cur:
            i += 1
            continue
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        # "Deadline:" on one line and the date on the next
        if nxt and len(cur) < 45 and (cur.endswith(":") or DEADLINE_WORDS.search(cur)) and not _find_dates(cur, _ANY_REF):
            merged.append(f"{cur} {nxt}")
            i += 2
            continue
        merged.append(cur)
        i += 1
    out = []
    for m in merged:
        out.extend(s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])", m) if s.strip())
    return out


def _valid(y: int, m: int, d: int) -> date | None:
    try:
        return date(y, m, d)
    except ValueError:
        return None


def _find_dates(sentence: str, ref: date | None):
    """Yield (date, year_guessed) for every date written in the sentence."""
    seen = set()
    found = []
    for rx in (RE_ISO, RE_NUM, RE_DMY, RE_MDY):
        for m in rx.finditer(sentence):
            span = m.span()
            if any(not (span[1] <= s or span[0] >= e) for s, e in seen):
                continue
            g = m.groupdict()
            d = int(g["d"])
            mon = int(g["m"]) if g["m"].isdigit() else MONTHS[g["m"].lower().rstrip(".")]
            y = g.get("y")
            guessed = False
            if y:
                y = int(y)
                if y < 100:
                    y += 2000
            else:
                if ref is None:
                    continue
                guessed = True
                y = ref.year
            dt = _valid(y, mon, d)
            if dt is None:
                continue
            if guessed and ref is not None:
                # choose the occurrence nearest in the future, allowing a short look back
                for cand_y in (ref.year - 1, ref.year, ref.year + 1):
                    c = _valid(cand_y, mon, d)
                    if c and ref - timedelta(days=60) <= c <= ref + timedelta(days=305):
                        dt = c
                        break
            seen.add(span)
            found.append((dt, guessed, span))
    return found


def _parse_time(m) -> str | None:
    if m.group("word"):
        return {"noon": "12:00", "midday": "12:00", "midnight": "23:59"}[m.group("word").lower()]
    if m.group("h") is not None:
        h, mi, ap = int(m.group("h")), int(m.group("min")), (m.group("ap") or "").lower()
    else:
        h, mi, ap = int(m.group("h2")), 0, m.group("ap2").lower()
    if ap == "pm" and h < 12:
        h += 12
    if ap == "am" and h == 12:
        h = 0
    return f"{h:02d}:{mi:02d}" if 0 <= h < 24 and 0 <= mi < 60 else None


def _find_time(sentence: str, span: tuple[int, int]) -> str | None:
    """A time written after the date ("18 Dec, 14:00") or just before it ("by 23:59 on 2 Feb")."""
    for m in RE_TIME.finditer(sentence, span[1]):
        t = _parse_time(m)
        if t:
            return t
    before = [m for m in RE_TIME.finditer(sentence[: span[0]])]
    for m in reversed(before):
        t = _parse_time(m)
        if t:
            return t
    return None


def _kind(text: str) -> str | None:
    """'deadline', 'other', or None when the text says nothing either way."""
    is_deadline = bool(DEADLINE_WORDS.search(text))
    is_other = bool(OTHER_WORDS.search(text))
    if is_deadline and not (is_other and not re.search(r"\b(deadline|due|submi)", text, re.I)):
        return "deadline"
    return "other" if is_other else None


def find_candidates(pages, ref: date | None = None, source_file: str = "") -> list[Candidate]:
    """All dates found, each marked as a likely deadline or some other date.

    When one sentence holds several dates ("released 3 Nov, due 18 Dec") each date is judged
    by the words around it, not by the whole sentence.
    """
    ref = ref or date.today()
    out: list[Candidate] = []
    for page, text in pages:
        for sent in _units(text):
            dates = sorted(_find_dates(sent, ref), key=lambda x: x[2][0])
            if not dates:
                continue
            whole = _kind(sent)
            for i, (dt, guessed, span) in enumerate(dates):
                lo = dates[i - 1][2][1] if i else 0
                hi = dates[i + 1][2][0] if i + 1 < len(dates) else len(sent)
                semi = sent.rfind(";", lo, span[0])
                if semi != -1:
                    lo = semi + 1
                # the words just before the date say most; a short look after it is the fallback
                kind = _kind(sent[lo:span[0]]) or _kind(sent[span[1]:min(hi, span[1] + 30)]) or whole or "other"
                seg_span = (span[0] - lo, span[1] - lo)
                out.append(Candidate(dt, _find_time(sent[lo:hi], seg_span), sent[:200], page, kind, guessed, source_file))
    uniq, seen = [], set()
    for c in out:
        key = (c.due, c.time, c.kind)
        if key not in seen:
            seen.add(key)
            uniq.append(c)
    return sorted(uniq, key=lambda c: (c.kind != "deadline", c.due))


def course_title_guess(pages, path: str | Path) -> str:
    """First meaningful line of the document, falling back to the file name."""
    for _, text in pages:
        for line in text.splitlines():
            line = line.strip()
            if 6 <= len(line) <= 90 and not re.fullmatch(r"[\d\W]+", line):
                return line
        break
    return Path(path).stem.replace("_", " ").replace("-", " ")
