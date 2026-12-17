# FeiFei: a pocket pet for UAL students (v2)

FeiFei is a small desktop pet that helps a student find things in a large university system.
The first version (Nov to Dec 2025) was a course project for Conversational Interfaces at UAL.
This version turns it into something any student could use.

**Not affiliated with UAL.** It is an independent student concept. It uses no UAL logo, typeface or login.

## What it does
1. **Learns your term from a document.** Load an assessment brief or handbook (PDF, Word or text).
   FeiFei proposes the deadlines she found, with the sentence and page each came from.
   She only remembers the ones you confirm.
2. **Answers "what's due?"** with your confirmed deadlines, soonest first, plus an optional daily reminder.
3. **Opens things from keywords:** moodle, library, portal, github, slack and more (`links.json`, edit freely).
4. **Explains UAL:** the colleges and institutes (`guide.json`, from the official site, checked 5 Dec 2026).
5. **Keeps your mood in mind.** If you sound stressed she comforts you before listing deadlines.
   A small local model (Qwen2.5-0.5B) is optional; without it she uses ready-made lines.

## Privacy by design
* She never asks for passwords and never signs in to Moodle or the portal.
* Everything runs on your computer. Nothing is sent anywhere.
* She stores only confirmed deadlines in `term_data.json`. Say **forget my term** to delete it.

## Run it
```bash
pip install -r requirements.txt
python3 ual_pet_bot.py          # chat in the terminal
python3 feifei_qt_pet.py        # desktop pet (PyQt6): click to chat, drag to move, right-click to quit
python3 feifei_desktop_pet.py   # simpler Tk window
```
In the terminal: `load brief ~/Downloads/brief.pdf`, then `keep all`, `keep 1 3` or `none`.

## Tests
```bash
python3 tests/run_all.py             # builds three made-up briefs (not real UAL documents) and runs every test
# or one at a time: test_brief_reader.py (date reader), test_flow.py (a whole conversation), test_robustness.py (14 failure cases)
```
**Honest status:** the reader scores 6 out of 6 on made-up briefs I wrote myself, so this says little about real ones.
The real test is a set of real briefs, to be run before anyone relies on this.

## Known limits
* Only dates written out ("18 December", "12/01/2026", "Friday 6 March"). It cannot read "Week 10" or "two weeks after the brief".
* Scanned PDFs (images of text) cannot be read yet.
* When the year is missing it guesses the nearest likely year and says so. Check those.
* A wrong deadline is the worst failure, so nothing is saved without your yes.
* The reminder setting is saved, but reminders only appear when you talk to her or when she wakes up. A timed pop-up is not built.
* The PyQt and Tk windows were edited but not re-run in my test environment. Please try them.
* The language model is small. Output is cleaned and falls back to ready-made lines.
* No student other than me has used it yet.

## Future work
* Appear alongside the student portal as a companion, which would need permission from UAL and a proper privacy review.
* Only after that: optional sign-in to read timetables and Moodle deadlines directly.
* A timetable reader (the 2025 version hard-coded one student's timetable; v2 drops it).
* Reading scanned documents; calendar export.

## Files
`ual_pet_bot.py` the pet's brain · `brief_reader.py` finds dates in documents · `term_store.py` remembers confirmed deadlines ·
`links.json` `guide.json` `replies.py` content · `docs/history/` the original 2025 commit notes · `legacy/` the first window prototype.
