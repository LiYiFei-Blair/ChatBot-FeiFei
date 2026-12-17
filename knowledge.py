"""FeiFei's memory of the student's term documents, and how she answers questions from it.

Design (the same shape as a small RAG pipeline, kept light so it runs on a laptop CPU):
  1. CHUNK   each document page is cut into short passages that remember document, page and heading.
  2. RETRIEVE  BM25 keyword search, helped by a list of everyday synonyms (so "book a tutorial" also finds
               "supervision meeting"), and, when a small embedding model is installed, meaning-based search.
               The two rankings are merged (reciprocal rank fusion).
  3. ANSWER  a language model, if one is loaded, writes a short answer using ONLY the retrieved passages.
             Every number in its answer must appear in the passages, otherwise the answer is thrown away.
             The sources (document and page) are attached by code, never written by the model.
             Without a model she quotes the best sentences instead.
  4. REFUSE  if nothing in the documents matches, she says so rather than guessing.
"""
from __future__ import annotations

import math
import re
import threading
from collections import Counter
from dataclasses import dataclass

STOP = set("""a an the is are was were be been being to of in on at for and or what which who whom whose how do does did
i me my mine we our you your it its this that these those with from by as can could should must will would shall may might
about there their then than so if please tell show find need want know get give let us am any some also just very more most
when where why whats hows thats ok okay hi hello hey many much write make use have has had take takes go going done doing like really actually""".split())

# groups of words that students use for the same thing. Any word in a group can stand in for the others.
SYNONYMS = [
    "word words count length limit minimum maximum long pages",
    "tutorial tutorials supervision supervisor tutor meeting meetings appointment appointments book booking academic support session",
    "submit submission submitted upload hand handin turnitin moodle file",
    "deadline deadlines due date dates submission",
    "late extension extensions extenuating circumstances penalty miss missed lateness",
    "mark marks marking grade grades grading criteria assessed assessment holistic weighting",
    "ai artificial intelligence generative chatgpt copilot claude gemini",
    "reference references referencing harvard cite citation plagiarism misconduct",
    "ethics ethical approval screening participants consent",
    "feedback results expect",
    "help support advice contact email services counselling disability dyslexia",
    "size mb gb compress compressing compression large big",
    "thesis project dissertation final",
    "report paper document writeup",
    "presentation present presenting",
    "pass fail resit resubmit failure",
]
_GROUP_OF: dict[str, set[str]] = {}


# Chinese everyday terms -> the English words the documents use (questions can be asked in Chinese; answers quote the English text)
ZH = {
    "字数": "word count", "多少字": "word count", "字": "word", "篇幅": "length", "页数": "pages",
    "导师": "supervisor tutor", "预约": "book appointment tutorial", "约": "book", "辅导": "tutorial", "老师": "tutor",
    "截止": "deadline due", "交": "submit", "提交": "submit submission", "上传": "upload", "格式": "format file",
    "文件大小": "file size", "大小": "size", "压缩": "compress", "视频": "video", "文件": "file",
    "延期": "extension", "延迟": "late", "迟交": "late", "补交": "late extension", "特殊情况": "extenuating circumstances",
    "评分": "marking criteria", "打分": "marking", "成绩": "grade marks", "标准": "criteria", "反馈": "feedback",
    "引用": "referencing harvard", "参考文献": "references", "抄袭": "plagiarism misconduct",
    "伦理": "ethics approval", "审批": "approval", "论文": "thesis dissertation report", "毕业项目": "final project thesis",
    "学分": "credit", "课程负责人": "unit leader", "联系": "contact email", "邮箱": "email", "邮件": "email",
    "人工智能": "ai artificial intelligence", "chatgpt": "chatgpt ai", "展示": "presentation", "答辩": "presentation",
    "怎么": "how", "多少": "how many", "什么时候": "when", "何时": "when", "哪里": "where",
}
_ZH_KEYS = sorted(ZH, key=len, reverse=True)


def stem(w: str) -> str:
    for suf in ("ing", "ed", "es", "s", "ly"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[: -len(suf)]
    return w


def tokens(text: str, keep_stop: bool = False) -> list[str]:
    out = []
    if re.search(r"[\u4e00-\u9fff]", text):                      # add English words for Chinese terms
        rest = text
        for key in _ZH_KEYS:
            if key in rest:
                text += " " + ZH[key]
                rest = rest.replace(key, " ")
    for w in re.findall(r"[a-z0-9]+", text.lower()):
        if (w in STOP and not keep_stop) or (len(w) < 2 and not w.isdigit()):
            continue
        out.append(stem(w))
    return out


for _g in SYNONYMS:
    _members = {stem(w) for w in _g.split()}
    for _m in _members:
        _GROUP_OF.setdefault(_m, set()).update(_members)


def expand(toks: list[str]) -> dict[str, float]:
    """Query terms with weights: your own words count fully, synonyms count half."""
    w: dict[str, float] = {}
    for t in toks:
        w[t] = 1.0
    for t in toks:
        for s in _GROUP_OF.get(t, ()):
            w.setdefault(s, 0.5)
    return w


@dataclass
class Chunk:
    doc: str
    page: int | None
    heading: str
    text: str

    def where(self) -> str:
        return f"{self.doc}, p.{self.page}" if self.page else self.doc


def chunk_pages(doc: str, pages, target_words: int = 90) -> list[Chunk]:
    """Cut pages into passages of about `target_words` words, never across pages."""
    out: list[Chunk] = []
    for page, text in pages:
        lines = [re.sub(r"\s+", " ", l).strip() for l in text.splitlines()]
        lines = [l for l in lines if l]
        if not lines:
            continue
        heading = lines[0] if len(lines[0]) < 80 and not lines[0].endswith(".") else ""
        buf, count = [], 0
        for l in lines:
            buf.append(l)
            count += len(l.split())
            if count >= target_words:
                out.append(Chunk(doc, page, heading, "\n".join(buf)))
                buf, count = buf[-1:], len(buf[-1].split())      # one line of overlap
        if buf and (not out or out[-1].text != "\n".join(buf)) and count > 4:
            out.append(Chunk(doc, page, heading, "\n".join(buf)))
    return out


class Index:
    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        self.docs = [Counter(tokens(f"{c.heading} {c.text}")) for c in chunks]
        self.len = [sum(d.values()) or 1 for d in self.docs]
        self.avg = sum(self.len) / max(1, len(self.len))
        df: Counter = Counter()
        for d in self.docs:
            df.update(d.keys())
        n = max(1, len(chunks))
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}
        self.dense = None            # filled in by add_dense() when an embedding model is available
        self.dense_status = "off"

    # -- keyword search ---------------------------------------------------
    def bm25(self, q_terms: dict[str, float], k1=1.4, b=0.75) -> list[float]:
        scores = []
        for d, ln in zip(self.docs, self.len):
            s = 0.0
            for t, w in q_terms.items():
                f = d.get(t, 0)
                if f:
                    s += w * self.idf.get(t, 0) * f * (k1 + 1) / (f + k1 * (1 - b + b * ln / self.avg))
            scores.append(s)
        return scores

    def search(self, question: str, k: int = 4):
        """Returns (hits, confident). hits = [(score, Chunk)]."""
        own = tokens(question)
        if not own or not self.chunks:
            return [], False
        qt = expand(own)
        kw = self.bm25(qt)
        order = sorted(range(len(kw)), key=lambda i: -kw[i])
        fused = {i: 1 / (60 + r) for r, i in enumerate(order[:20]) if kw[i] > 0}
        if self.dense is not None:
            try:
                sims = self.dense.similarities(question)
                for r, i in enumerate(sorted(range(len(sims)), key=lambda i: -sims[i])[:20]):
                    fused[i] = fused.get(i, 0) + 1 / (60 + r)
            except Exception:
                self.dense, self.dense_status = None, "failed"
        ranked = sorted(fused, key=lambda i: -fused[i])[:k]
        hits = [(kw[i], self.chunks[i]) for i in ranked]
        if not hits:
            return [], False
        # confident only if the best passage really contains the asker's own words (or their synonyms)
        best = self.docs[ranked[0]]
        top = max(self.idf.values(), default=1.0)
        own_set = set(own)
        floor = 0.4 * top                                   # a word seen anywhere counts for at least this much
        w = lambda t: max(self.idf[t], floor) if t in self.idf else 0.35 * top      # a word never seen counts against
        total = sum(w(t) for t in own_set)
        got = sum(w(t) for t in own_set if t in best or any(s in best for s in _GROUP_OF.get(t, ())))
        confident = total > 0 and got / total >= 0.5 and (kw[ranked[0]] > 0 or self.dense is not None)
        return hits, confident


_BULLET = re.compile(r"^[•✦⬛∉\-–*]\s*")


MONTHS = r"\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b"


def _sentences(text: str) -> list[str]:
    """Rebuild sentences from PDF text, where lines are wrapped in the middle of a sentence."""
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    units, cur = [], ""
    for l in lines:
        bullet = bool(_BULLET.match(l))
        l = _BULLET.sub("", l)
        if cur:
            terminal = cur[-1] in ".!?"
            join = (not bullet) and (cur[-1] in ":," or (not terminal and (l[:1].islower() or len(cur) >= 65)))
            if not join:
                units.append(cur)
                cur = ""
        cur = f"{cur} {l}".strip()
    if cur:
        units.append(cur)
    out = []
    for u in units:
        out.extend(re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", u))
    return out


def best_sentences(question: str, chunks: list[Chunk], n: int = 2, idf: dict | None = None):
    """The sentences that look most like an answer, with where they came from."""
    qt = expand(tokens(question))
    own = set(tokens(question))
    scored = []
    for c in chunks:
        for s in _sentences(c.text):
            s = s.strip()
            if len(s) < 15:
                continue
            st = set(tokens(s))
            idf_of = (lambda t: idf.get(t, 1.0)) if idf else (lambda t: 1.0)
            sc = sum(w * idf_of(t) for t, w in qt.items() if t in st) + 0.5 * sum(idf_of(t) for t in own & st)
            if re.search(r"\d", s) and re.search(r"how (?:many|much|long)|\bwhen\b|word|credit|hour|size|limit|date|deadline", question, re.I):
                sc += 1.0                                   # a number is probably part of the answer
            if re.search(r"\bwhen\b|deadline|\bdue\b|\bdate\b", question, re.I) and re.search(MONTHS, s, re.I):
                sc += 1.5
            if sc > 0:
                scored.append((sc, s, c))
    scored.sort(key=lambda r: -r[0])
    out, seen = [], set()
    for sc, s, c in scored:
        if s in seen:
            continue
        seen.add(s)
        out.append((s, c))
        if len(out) == n:
            break
    return out


def numbers_ok(answer: str, context: str) -> bool:
    """Every number in the answer must appear in the passages."""
    ctx = context.replace(",", "")
    return all(n in ctx for n in re.findall(r"\d+(?:\.\d+)?", answer.replace(",", "")))


def format_answer(question: str, hits, llm_text: str | None, idf: dict | None = None) -> str:
    chunks = [c for _, c in hits]
    quotes = best_sentences(question, chunks, 2, idf)
    lines = []
    if llm_text:
        lines.append(llm_text.strip())
        lines.append("")
        lines.append("From your documents:")
    else:
        lines.append("From your documents:")
    for s, c in quotes or [(chunks[0].text[:220], chunks[0])]:
        lines.append(f"- \"{s[:230]}\" ({c.where()})")
    lines.append("Please check the original for anything important.")
    return "\n".join(lines)


NOT_FOUND = ("I couldn't find that in your documents. It may not be written there, or it may use different words. "
             "You could ask your tutor or course team (their contact is usually in the unit brief).")

PROMPT = (
    "You answer a student's question using ONLY the numbered excerpts from their own course documents.\n"
    "Rules: reply in 1 to 3 short sentences. Use only facts that are written in the excerpts. "
    "Never add facts, numbers or dates that are not in the excerpts. If the excerpts do not contain the answer, "
    "reply exactly: NOT FOUND.\n\n{context}\n\nQuestion: {question}\nAnswer:"
)


def answer(question: str, index: Index, llm=None) -> str:
    """llm: optional function(prompt) -> text. Returns the reply for the chat."""
    hits, confident = index.search(question)
    if not confident:
        return NOT_FOUND
    llm_text = None
    if llm is not None:
        context = "\n\n".join(f"[{i}] ({c.where()}) {c.text}" for i, (_, c) in enumerate(hits[:3], 1))
        try:
            raw = (llm(PROMPT.format(context=context, question=question)) or "").strip()
            raw = re.sub(r"\[\d+\]", "", raw).strip()
            if raw and "NOT FOUND" not in raw.upper() and len(raw) < 500 and numbers_ok(raw, context):
                llm_text = raw
        except Exception:
            llm_text = None
    return format_answer(question, hits, llm_text, index.idf)


# ---------------------------------------------------------------- optional meaning-based search
class Embedder:
    """all-MiniLM-L6-v2 through plain transformers + torch. Needs a one-off download (about 90 MB).
    Everything stays on this computer afterwards. If anything is missing it simply stays off."""
    NAME = "sentence-transformers/all-MiniLM-L6-v2"

    def __init__(self, chunks: list[Chunk]):
        import torch
        from transformers import AutoModel, AutoTokenizer
        self.torch = torch
        self.tok = AutoTokenizer.from_pretrained(self.NAME)
        self.model = AutoModel.from_pretrained(self.NAME).eval()
        self.vecs = self._embed([f"{c.heading}. {c.text}" for c in chunks])

    def _embed(self, texts: list[str]):
        torch = self.torch
        out = []
        with torch.no_grad():
            for i in range(0, len(texts), 16):
                enc = self.tok(texts[i:i + 16], padding=True, truncation=True, max_length=256, return_tensors="pt")
                h = self.model(**enc).last_hidden_state
                m = enc["attention_mask"].unsqueeze(-1).float()
                v = (h * m).sum(1) / m.sum(1).clamp(min=1)
                out.append(torch.nn.functional.normalize(v, dim=1))
        return torch.cat(out)

    def similarities(self, question: str) -> list[float]:
        q = self._embed([question])
        return (self.vecs @ q.T).squeeze(1).tolist()


def add_dense_in_background(index: Index):
    """Try to switch on meaning-based search without making the chat wait."""
    def work():
        index.dense_status = "loading"
        try:
            index.dense = Embedder(index.chunks)
            index.dense_status = "on"
        except Exception as e:  # not installed, offline on first run, out of memory...
            index.dense, index.dense_status = None, f"off ({type(e).__name__})"
    threading.Thread(target=work, daemon=True).start()
