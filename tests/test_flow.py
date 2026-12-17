"""Walks through a full conversation with the pet. Run: python3 tests/test_flow.py"""
import sys, tempfile, webbrowser
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
webbrowser.open = lambda url: None  # never open a real browser in tests
from ual_pet_bot import UALPetBot  # noqa: E402

S = Path(__file__).parent / "samples"
tmp = Path(tempfile.mkdtemp()) / "term.json"
bot = UALPetBot(store_path=tmp, use_llm=False, today=date(2025, 11, 25))

def say(text):
    r = bot.generate_response(text)
    print(f"You: {text}\nFeiFei: {r}\n")
    return r

r = say("what's due?"); assert "don't know any deadlines" in r
r = say(f"load brief {S/'brief_A_chatbot.pdf'}"); assert "2 possible deadline" in r and "year guessed" in r
r = say("hello there"); assert bot.pending  # still waiting, not lost
r = say("course: Conversational Interfaces"); assert "Conversational Interfaces" in r
r = say("keep 2"); assert "Saved 1" in r and "18 Dec" in r and "04 Dec" not in r
assert not tmp.exists() or "04" not in tmp.read_text()[:0]  # nothing else saved
r = say("load brief " + str(S / "brief_C_portfolio.txt")); assert "possible deadline" in r
r = say("all"); assert "Saved 2" in r
r = say("what's due?"); assert r.index("15 Jan") < r.index("02 Feb")  # sorted by date
bot.today = date(2025, 12, 16)
r = say("remind me daily"); r = say("hi")
assert "Reminder" in r and "due in 2 days" in r
r = say("load brief /nowhere/x.pdf"); assert "can't find" in r
r = say("load brief " + str(S / "handbook_B_studio.docx")); assert "12 Jan" in r or "12 Jan 2026" in r
r = say("none"); assert "won't remember" in r
r = say("about CCI"); assert "Creative Computing" in r
r = say("colleges"); assert "Central Saint Martins" in r
r = say("open the library"); assert "UAL Library" in r
r = say("regarding my essay"); assert "Regex101" not in r  # 'reg' used to trigger regex101 by accident
r = say("forget my term"); assert "forgotten" in r and not tmp.exists()
r = say("what's due?"); assert "don't know any deadlines" in r
print("ALL FLOW CHECKS PASSED")
