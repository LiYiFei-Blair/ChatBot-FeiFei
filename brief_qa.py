"""Answer questions about a brief by quoting it. No model, no guessing.

FeiFei finds the sentences in the student's own brief that best match the question and shows
them with the page number. If nothing matches she says so, rather than inventing an answer.
"""
from __future__ import annotations

import re

from brief_reader import _units

# topic -> (words in the question that choose it, patterns that mark a useful sentence)
TOPICS = {
    "length": (
        r"word count|word limit|how many words|words|page limit|how many pages|how long",
        r"\b\d[\d,]*\s*(?:-|–|to)?\s*(?:\d[\d,]*\s*)?words?\b|word (?:count|limit)|\b\d+\s*pages?\b|no more than|maximum|not exceed|up to \d+",
    ),
    "format": (
        r"format|file type|what file|which file|pdf",
        r"\b(?:pdf|docx?|pptx?|zip|mp4|mov|png|jpe?g|url|link|format|file)\b",
    ),
    "submit": (
        r"(?:where|how)\b.*\b(?:submit|upload|hand in)|submit (?:via|through|on)",
        r"\b(?:submit|submitted|submission|upload|uploaded|hand in|moodle|turnitin|portal|via|through)\b",
    ),
    "deliverables": (
        r"what (?:do|should|must) i (?:submit|hand in|include|need)|deliverables?|requirements?|what is required|what's required",
        r"\b(?:must|should|required|requirements?|deliverables?|include|submit|provide|produce|portfolio)\b",
    ),
    "criteria": (
        r"criteria|marking|mark scheme|marked|assessed|graded|grading|weighting|worth|% of",
        r"\b(?:criteria|criterion|marking|marked|assessed|assessment|grade|graded|weighting|weighted|worth|%|percent)\b",
    ),
    "outcomes": (r"learning outcomes?", r"\b(?:learning outcomes?|outcomes?|demonstrate|evidence)\b"),
    "late": (
        r"late (?:submission|work|penalt)|(?:i'?m|i am|it'?s|submit(?:ted)?|too) late|penalt|extensions?|extenuating|mitigating|resubmi",
        r"\b(?:late|penalt\w*|extensions?|extenuating|mitigating|resubmi\w*|capped|cap|fail)\b",
    ),
    "group": (r"\bgroup\b|\bindividual\b|\bteam\b", r"\b(?:group|individual|team|collaborat\w*|pair)\b"),
    "references": (
        r"referenc|citation|\bcite\b|harvard|plagiari|\bai\b|generative",
        r"\b(?:referenc\w*|citation|cite|harvard|bibliograph\w*|plagiari\w*|generative|ai|academic)\b",
    ),
}

ASK_PREFIX = re.compile(r"^\s*(?:ask|brief)\s*:\s*(?P<q>.+)$", re.I)
_QUESTION_RES = [re.compile(q, re.I) for q, _ in TOPICS.values()]
# 'late' or 'format' alone are too common in chat, so only the specific wordings above trigger.

STOP = set(
    "a an the is are was were be to of in on at for and or what which who how do does did i my me you your it "
    "this that these those with from by as can should must will would about there their then than so if brief "
    "please tell show find need".split())


def looks_like_question(text: str) -> bool:
    return bool(ASK_PREFIX.match(text)) or any(r.search(text) for r in _QUESTION_RES)


def _chunks(pages):
    for page, text in pages:
        for s in _units(text):
            if len(s) > 12:
                yield page, s


def _topics_for(q: str):
    return [name for name, (qre, _) in TOPICS.items() if re.search(qre, q, re.I)]


def _words(s: str):
    return {w for w in re.findall(r"[a-z0-9%]+", s.lower()) if w not in STOP and len(w) > 2}


def answer(question: str, briefs: list[dict], top: int = 3) -> str:
    """briefs: [{'file': str, 'course': str, 'pages': [(page, text), ...]}]. Returns a reply."""
    m = ASK_PREFIX.match(question)
    q = m.group("q") if m else question
    topics = _topics_for(q)
    qwords = _words(q)
    scored = []
    for b in briefs:
        for page, sent in _chunks(b["pages"]):
            sw = _words(sent)
            overlap = len(qwords & sw)
            hit = any(re.search(TOPICS[t][1], sent, re.I) for t in topics)
            if topics:
                # a topic was asked about: the sentence must be on that topic (or share several words)
                if not hit and overlap < 3:
                    continue
                if len(sent) < 25:          # skip bare headings like "Assessment criteria"
                    continue
            elif overlap < 2:
                continue
            scored.append((overlap + (2.0 if hit else 0.0), b, page, sent))
    if not scored:
        return ("I couldn't find that in your brief. It may not say it, or it may use different words. "
                "You could try other words, or check the brief itself.")
    scored.sort(key=lambda r: -r[0])
    seen, lines = set(), []
    for score, b, page, sent in scored:
        if sent in seen:
            continue
        seen.add(sent)
        where = f"p.{page}" if page else "text"
        name = b.get("course") or b.get("file", "brief")
        lines.append(f"- {name}, {where}: \"{sent[:220]}\"")
        if len(lines) == top:
            break
    return "From your brief (quoted, not my words):\n" + "\n".join(lines) + "\nPlease check the original for anything important."
