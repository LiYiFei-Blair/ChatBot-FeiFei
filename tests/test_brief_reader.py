"""Checks the date reader against made-up briefs with known answers. Run: python3 tests/test_brief_reader.py"""
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from brief_reader import find_candidates, read_pages  # noqa: E402

S = Path(__file__).parent / "samples"
REF = date(2025, 11, 25)  # pretend today, so years that are not written can be guessed

TRUTH = {  # file -> set of (due date, time) that really are deadlines
    "brief_A_chatbot.pdf": {(date(2025, 12, 4), None), (date(2025, 12, 18), "14:00")},
    "handbook_B_studio.docx": {(date(2026, 1, 12), "12:00"), (date(2026, 3, 6), "16:00")},
    "brief_C_portfolio.txt": {(date(2026, 1, 15), None), (date(2026, 2, 2), "23:59")},
}

def main():
    total_tp = total_fp = total_fn = 0
    for name, truth in TRUTH.items():
        cands = find_candidates(read_pages(S / name), REF, name)
        found = {(c.due, c.time) for c in cands if c.kind == "deadline"}
        tp, fp, fn = found & truth, found - truth, truth - found
        total_tp += len(tp); total_fp += len(fp); total_fn += len(fn)
        print(f"{name}: found {len(found)}, correct {len(tp)}, wrong {len(fp)}, missed {len(fn)}")
        for x in sorted(fp): print("   wrong :", x)
        for x in sorted(fn): print("   missed:", x)
    p = total_tp / max(total_tp + total_fp, 1); r = total_tp / max(total_tp + total_fn, 1)
    print(f"TOTAL precision {p:.0%}, recall {r:.0%} on {sum(map(len, TRUTH.values()))} made-up deadlines")
    return total_fp == 0 and total_fn == 0

if __name__ == "__main__":
    sys.exit(0 if main() else 1)
