"""Edge cases and failure modes. Run: python3 tests/test_robustness.py"""
import sys, tempfile, webbrowser
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
webbrowser.open = lambda url: None
from brief_reader import MAX_BYTES, find_candidates, read_pages  # noqa: E402
from term_store import TermStore  # noqa: E402
from ual_pet_bot import UALPetBot  # noqa: E402

tmp = Path(tempfile.mkdtemp())
REF = date(2025, 11, 25)
checks = []

def check(name, ok):
    checks.append(ok)
    print(("PASS " if ok else "FAIL ") + name)

# 1. a damaged save file must not crash the pet
bad = tmp / "bad.json"; bad.write_text("{ not json", encoding="utf-8")
check("damaged term file starts fresh", TermStore(bad).data["items"] == [])

# 2. saving leaves no temporary file behind and survives a reload
store = TermStore(tmp / "t.json"); store.daily_reminder = True
check("setting persists after reload", TermStore(tmp / "t.json").daily_reminder is True)
check("no .tmp file left", not list(tmp.glob("*.tmp")))

# 3. a label line above its date is read as one unit, even when the date has no year
txt = tmp / "h.txt"; txt.write_text("Deadline:\n4 Dec\n", encoding="utf-8")
c = find_candidates(read_pages(txt), REF)
check("label line plus date without year", len(c) == 1 and c[0].kind == "deadline" and c[0].year_guessed)

# 4. a huge file is refused with a friendly message
big = tmp / "big.txt"
with open(big, "wb") as f:
    f.truncate(MAX_BYTES + 1)
bot = UALPetBot(store_path=tmp / "b.json", use_llm=False, today=REF)
check("oversize file refused", "over" in bot.load_brief(str(big)))

# 5. a PDF with no text layer (like a scan) says so instead of silently finding nothing
try:
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    scan = tmp / "scan.pdf"; cv = canvas.Canvas(str(scan), pagesize=A4); cv.rect(50, 50, 200, 200, fill=1); cv.save()
    check("scanned PDF explained", "no text" in bot.load_brief(str(scan)))
except ImportError:
    print("SKIP scanned PDF check (pip install reportlab to run it)")

# 6. unsupported type
odd = tmp / "x.pptx"; odd.write_bytes(b"x")
check("unsupported file type explained", ".pptx" in bot.load_brief(str(odd)))

# 7. the proposal is not lost when the student says something else first, and a bad number is rejected
bot.generate_response("load brief " + str(Path(__file__).parent / "samples" / "brief_A_chatbot.pdf"))
bot.generate_response("how are you")
check("proposal kept after small talk", bot.pending is not None)
check("out-of-range number rejected", "only have numbers" in bot.generate_response("keep 9"))
check("proposal still pending after bad number", bot.pending is not None)

# 8. confirming the same deadline twice does not duplicate it
bot.generate_response("keep 2")
bot.generate_response("load brief " + str(Path(__file__).parent / "samples" / "brief_A_chatbot.pdf"))
r = bot.generate_response("keep 2")
check("duplicate deadline not added twice", "0 deadline" in r and len(bot.store.data["items"]) == 1)

# 9. startup message reflects what is near
bot.today = date(2025, 12, 17)
check("startup message warns about a close deadline", "due tomorrow" in bot.startup_message())

# 10. words that only contain a keyword must not trigger it
check("'regarding' does not open regex101", "Regex101" not in bot.generate_response("regarding my essay"))
check("'digital' does not open GitHub", "GitHub" not in bot.generate_response("digital media"))

print(f"\n{sum(checks)} of {len(checks)} robustness checks passed")
sys.exit(0 if all(checks) else 1)
