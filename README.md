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
5. **Answers questions about your brief.** "What's the word count?", "how is it marked?", "what if I'm late?"
   She finds the matching sentences in your brief and quotes them with the page. She never makes up an answer;
   if the brief doesn't say it, she tells you.
6. **Exports your deadlines to a calendar.** "export calendar" writes `FeiFei-deadlines.ics` (Apple, Google and
   Outlook calendars open it), with an alert the day before and on the day. "this week" lists the next 7 days;
   on Mondays she tells you when she wakes up.
7. **A small focus timer.** "focus 25" (or right-click her) puts a timer pill under her that fills up as time
   passes. She looks down at her book while you work, cheers when you finish, and counts your sessions today.
   "break", "pause", "resume", "stop". Right-click > **Set timer...** opens two scroll wheels (hours, minutes) like
   the iPhone timer, with 15 / 25 / 50 shortcuts.
   She sits on the top edge of the macOS Dock by default; drag her sideways along it
   (right-click > "Sit on the Dock" toggles it).
8. **Greets you with what matters.** When she opens, the chat card starts with how to begin, your next deadlines and today's weather (`weather`, `weather in <city>`, `set city <city>`).
9. **Keeps your mood in mind.** If you sound stressed she comforts you before listing deadlines.
   A small local model (Qwen2.5-0.5B) is optional; without it she uses ready-made lines.

## Privacy by design
* She never asks for passwords and never signs in to Moodle or the portal.
* Everything runs on your computer. The one thing she sends over the internet is the weather: a city's coordinates (London unless you say `set city <name>`) to Open-Meteo, a free service with no account. Nothing about you or your documents is sent. With no connection she just skips the weather.
* She stores only confirmed deadlines in `term_data.json`. Say **forget my term** to delete it.
* Once you confirm deadlines she also keeps that brief's text in `term_data_briefs.json` on your computer, so you can
  ask questions about it. **forget my term** deletes this too. Both files are in `.gitignore`.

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
* Asking the brief is keyword matching, not understanding. It can miss answers written in unusual words, and it shows
  every quoted sentence so you can judge. Always check the original for anything important.
* She rests on the Dock's top edge by resizing to the free part of the screen. If the Dock is set to auto-hide she sits at the very bottom and the Dock slides over her. She cannot live inside the Dock itself (macOS does not allow an animated widget there).
* The timer runs only while she is open. If the window is closed it stops. Focus sessions are counted when they finish.
* The language model is small. Output is cleaned and falls back to ready-made lines.
* No student other than me has used it yet.

## Future work
* Appear alongside the student portal as a companion, which would need permission from UAL and a proper privacy review.
* Only after that: optional sign-in to read timetables and Moodle deadlines directly.
* A timetable reader (the 2025 version hard-coded one student's timetable; v2 drops it).
* Reading scanned documents; a two-way calendar sync; a to-do checklist drawn from the brief.

## Files
`ual_pet_bot.py` the pet's brain · `brief_reader.py` finds dates in documents · `term_store.py` remembers confirmed deadlines · `brief_qa.py` quotes answers from a brief · `calendar_export.py` makes the .ics · `weather.py` today's weather · `focus_timer.py` the timer logic · `feifei_widgets.py` + `wheel_model.py` the scroll-wheel picker ·
`links.json` `guide.json` `replies.py` content · `docs/history/` the original 2025 commit notes · `legacy/` the first window prototype.


## Ask FeiFei anything about your term (v2.1)

Press **Load documents**, choose all the briefs, handbooks and guides for the term (several at once), then just ask in your own words, e.g. "what's the word count?", "can I use ChatGPT?", "怎么预约tutorial". No keywords needed (Chinese questions work for common topics; answers quote the English text).

How it works (`knowledge.py`): documents are split into ~90-word passages with page numbers; the best passages are found by BM25 + synonyms (and, optionally, meaning-based embeddings); FeiFei quotes the best sentences with page citations. If a local model is available it words the answer, but only from those passages and every number it states must appear in them; otherwise she quotes. If nothing relevant is found she says so rather than guessing.

- **Privacy:** document text stays on this computer (`term_data_briefs.json`, git-ignored). `forget my term` deletes it. No accounts or passwords.
- **Optional upgrades:** `FEIFEI_MODEL=Qwen/Qwen2.5-1.5B-Instruct` for a better small model; `FEIFEI_OLLAMA_MODEL=llama3.2:3b` if Ollama is running locally; dense search needs torch and a one-off ~90 MB download.
- **Limits:** scanned PDFs (images) can't be read; she only knows what is written in your documents (e.g. no tutorial booking steps if the handbook has none); small models can be wrong, so check the cited page.
