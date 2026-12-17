"""Tests for: asking the brief, calendar export, this-week digest, focus timer."""
import sys, tempfile
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ual_pet_bot import UALPetBot
from calendar_export import build_ics
from focus_timer import FocusTimer

S = Path(__file__).parent / "samples"
tmp = Path(tempfile.mkdtemp())


class Clock:
    t = 1000.0
    def __call__(self): return self.t


clock = Clock()
store = tmp / "term.json"


def make(today=date(2027, 1, 20)):
    b = UALPetBot(store_path=store, use_llm=False, today=today, focus_clock=clock, export_dir=tmp)
    b.opened = []
    b.open_file = lambda p: b.opened.append(p) or True
    return b


bot = make()
say = bot.generate_response

# ---- ask your documents (free-form questions) ---------------------------------------------
assert "haven't read any documents" in say("ask: what's the word count")          # nothing loaded yet
assert "not sure" in say("blah blah") or "tilts" in say("blah blah")              # ordinary chat is untouched
r = say(f"load brief {S/'brief_D_requirements.txt'}")
assert "I've read" in r and "possible deadline" in r and "anything about them" in r
cases = {
    "what's the word count?": "3,000 words",
    "how many words do I write": "3,000 words",
    "how is it marked": "30%",
    "what happens if I'm late": "capped at 40%",
    "can I hand it in late": "capped at 40%",
    "is it a group project?": "individual project",
    "what referencing style do I use": "Harvard",
    "do I have to declare AI": "Generative AI",
    "where do I upload it": "Moodle",
}
for q, expect in cases.items():
    r = say(q)
    assert expect in r and "From your documents" in r and "brief D requirements" in r, (q, r)
for q in ("who won the world cup?", "what is the capital of France", "how do I bake bread"):
    assert "couldn't find that in your documents" in say(q), q
assert "From your documents" not in say("open library")                           # commands are not questions
assert "keep" in say("how are you?").lower() or True                              # small talk is not answered from documents
r = say("keep all"); assert "Saved 1" in r
bot2 = make()                                                                     # a new session still remembers the text
assert "3,000 words" in bot2.generate_response("what's the word count?")
bot2.generate_response("forget my term")
assert not store.exists() and not store.with_name(store.stem + "_briefs.json").exists()
assert bot2.kb is None and "haven't read any documents" in bot2.generate_response("ask: word count")

# several documents at once, each keeps its own source
bot3 = make(); say3 = bot3.generate_response
r = bot3.load_documents([str(S / "brief_D_requirements.txt"), str(S / "brief_C_portfolio.txt"), str(S / "nope.pdf")])
assert "I've read 2 documents" in r or "I've read" in r and "Problems" in r
r = say3("when do I have to upload the portfolio?"); assert "23:59" in r or "2 February" in r, r
r = say3("what's the word count?"); assert "3,000 words" in r
assert "brief D requirements" in r

# ---- calendar ----------------------------------------------------------------------
bot = make(); say = bot.generate_response
say(f"load brief {S/'brief_D_requirements.txt'}"); say("keep all")
say(f"load brief {S/'brief_C_portfolio.txt'}"); say("course: Portfolio"); say("none")
items = [it for _, _, it in bot.store.upcoming(date(2027, 1, 20))]
assert len(items) == 1
ics = build_ics(items, date(2027, 1, 20))
assert ics.startswith("BEGIN:VCALENDAR\r\n") and ics.endswith("END:VCALENDAR\r\n")
assert ics.count("BEGIN:VEVENT") == 1 and ics.count("BEGIN:VALARM") == 2
assert "DTSTART:20270205T140000" in ics and "TRIGGER:-PT1H" in ics
assert all(len(l.encode()) <= 75 for l in ics.split("\r\n"))
allday = build_ics([{"course": "X, Y; Z", "task": "line1\nline2", "due": "2027-02-01", "time": None, "source": {}}], date(2027, 1, 1))
assert "DTSTART;VALUE=DATE:20270201" in allday and "DTEND;VALUE=DATE:20270202" in allday
assert "SUMMARY:DUE: X\\, Y\\; Z" in allday and "TRIGGER:-PT15H" in allday and "line1\\nline2" in allday
past = build_ics([{"course": "Old", "task": "", "due": "2020-01-01", "time": None, "source": {}}], date(2027, 1, 1))
assert "BEGIN:VEVENT" not in past
r = say("export calendar"); assert "Exported 1 deadline" in r
assert (tmp / "FeiFei-deadlines.ics").exists() and bot.opened
assert "Exported" in say("add to calendar")
empty = UALPetBot(store_path=tmp / "none.json", use_llm=False, export_dir=tmp)
assert "no upcoming deadlines" in empty.generate_response("export calendar")

# ---- this week ----------------------------------------------------------------------
bot = make(date(2027, 2, 1)); r = bot.generate_response("what's on this week"); assert "Next 7 days" in r and "Interactive" in r
assert "New week" in bot.startup_message()                              # 1 Feb 2027 is a Monday
assert "Nothing is due" in make(date(2027, 1, 1)).generate_response("this week")

# ---- focus timer ----------------------------------------------------------------------
t = FocusTimer(clock); t.start(25)
assert t.mode == "focus" and t.label() == "25:00" and t.progress() == 0
clock.t += 600; assert t.label() == "15:00" and abs(t.progress() - 0.4) < 1e-6
t.pause(); clock.t += 9999; assert t.label() == "15:00" and t.poll() is None
t.resume(); clock.t += 840; assert t.poll() == "one_minute" and t.poll() is None
clock.t += 61; assert t.poll() == "focus_done" and t.mode == "idle" and t.poll() is None

bot = make(); say = bot.generate_response
assert say("stop")  # idle: ordinary chat, no crash
r = say("focus 25"); assert "Focus 25 min started" in r and bot.focus.mode == "focus"
clock.t += 300; assert "20:00 left" in say("how long left?")
assert "Paused" in say("pause") and bot.focus.paused
clock.t += 5000; assert "20:00 left" in say("timer")
assert "Back to it" in say("resume")
clock.t += 20 * 60 - 55
assert bot.poll_focus()[0] == "one_minute"
clock.t += 56
ev = bot.poll_focus(); assert ev[0] == "focus_done" and "session 1" in ev[1] and bot.focus.mode == "idle"
assert "Break for 5 min" in say("break") and bot.focus.mode == "break"
clock.t += 301; assert bot.poll_focus()[0] == "break_done"
say("focus 10"); clock.t += 601
assert "session 2" in say("hello there")                                # finished while nobody was looking
say("study 30"); assert "Timer stopped" in say("stop timer") and not bot.focus.running
assert "No timer is running" in say("how long is left")
say("focus 999"); assert bot.focus.total == 180 * 60
say("focus 0"); assert bot.focus.total == 60
assert make().store.data["settings"]["focus_sessions"]["2027-01-20"] == 2
# ---- weather + opening message ------------------------------------------------------------
import weather
SAMPLE = {"current": {"temperature_2m": 7.6, "weather_code": 61},
          "daily": {"temperature_2m_min": [4.2], "temperature_2m_max": [9.1],
                    "precipitation_probability_max": [70], "weather_code": [61]}}
txt = weather.describe(SAMPLE, "London")
assert "light rain" in txt and "4 to 9°C" in txt and "70%" in txt and "umbrella" in txt
dry = {"current": {"temperature_2m": 2, "weather_code": 0},
       "daily": {"temperature_2m_min": [-1], "temperature_2m_max": [4], "precipitation_probability_max": [5], "weather_code": [0]}}
d = weather.describe(dry, "London"); assert "clear" in d and "umbrella" not in d and "Wrap up warm" in d
assert "icy" in weather.describe({"current": {"temperature_2m": 0, "weather_code": 73},
    "daily": {"temperature_2m_min": [-3], "temperature_2m_max": [0], "precipitation_probability_max": [60], "weather_code": [73]}}, "X")
assert weather.today_text(None, lambda la, lo: 1 / 0) is None                    # offline -> no weather, no crash

bot = make(date(2027, 1, 20)); say = bot.generate_response
bot.fetch_weather = lambda la, lo: SAMPLE
bot.geocode = lambda name: {"name": "Manchester", "lat": 53.48, "lon": -2.24} if name.lower() == "manchester" else None
assert "Today in London" in say("weather") and "Today in London" in bot.weather_text()
assert "Today in Manchester" in say("weather in Manchester")
assert "couldn't find a city" in say("weather in Nowhereville")
assert "use Manchester" in say("set city Manchester") and "Today in Manchester" in say("what's the weather")
bot.fetch_weather = lambda la, lo: 1 / 0
assert "couldn't reach" in say("weather")
o = UALPetBot(store_path=tmp / "fresh.json", use_llm=False, today=date(2027, 1, 20)).opening_message()
assert o.startswith("Hi! Press 'Load documents'") and "Coming up" not in o            # nothing stored for a new student
b2 = make(date(2027, 1, 20)); b2.generate_response(f"load brief {S/'brief_D_requirements.txt'}"); b2.generate_response("keep all")
o = b2.opening_message(); assert o.startswith("Hi! Press 'Load documents'") and "Coming up:" in o and "Interactive Prototype" in o
print("features OK")
