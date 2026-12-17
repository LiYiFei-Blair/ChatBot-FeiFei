
## 17 Dec 2026 — FeiFei chat card
Problem (user screenshot): the default grey chat window was plain and opened on top of the pet.
Change: chat is now a small black-and-white card (rounded, same ink colour as the pet), a tool window that stays on top,
docked beside the pet (right, or left near the screen edge), follows when she is dragged, click her again to tuck it away.
User messages are black bubbles on the right; FeiFei's are plain text. Not yet run on a real display.

## 17 Dec 2026 — FeiFei fixes from a screen recording
Seen in the recording: 'load brief' only asked for a path (the file chooser was never connected), 'what's my ddl' was not
understood, small-model replies came back wrapped in quotes, user messages were not right-aligned.
Changes: typing 'load brief' opens the file chooser; ddl / due dates / what's next count as deadline questions;
greetings answer with the soonest deadline or a prompt to load a brief; 'help' lists what she can do; unknown input
gets a hint instead of a vague reply; quotes stripped from model replies; chat bubbles right-aligned.

## 17 Dec 2026 — FeiFei gets three real features
The pet was "too simple": it only looked up dates and opened links. Added, all without accounts or a cloud:
1. **Ask your brief** (brief_qa.py). Keyword retrieval over the brief's own sentences; replies quote the text with the page
   and say plainly when nothing matches. Deliberately not the small language model: a 0.5B model would invent answers,
   and a wrong word count or late penalty is worse than no answer. Brief text is kept on disk only after the student
   confirms deadlines, and 'forget my term' deletes it.
2. **Calendar export + week view** (calendar_export.py). Standard .ics with floating local times and two alerts per deadline.
3. **Focus timer** (focus_timer.py + the pet window). Logic is separate from the window and tested with a fake clock.
   Design choice: a black pill under her with a fill that grows, the same ink colour as her body; while focusing she looks
   down and blinks less, on finish she squints happily and says which session of the day it was. A break does not start
   by itself (a surprise timer is annoying).
Tests: tests/test_features.py (the 4th made-up sample brief, brief_D_requirements.txt, holds word count, criteria, late rule).
Window code (pill drawing, menu) not run on a real display yet.

## 17 Dec 2026 — right-click menu
The menu was the plain system one. Now a rounded black card with white highlight, matching the chat card (MENU_STYLE).
Not yet seen on a real display.

## 17 Dec 2026 — timer wheel and the Dock
Asked for: a scroll wheel to set the time, and for her to live at the bottom of the MacBook screen.
- feifei_widgets.py: WheelPicker (trackpad, mouse wheel, drag, click a row, arrow keys; fades like the iPhone picker) and a
  TimerPicker card (hours + minutes wheels, 15/25/50 shortcuts, Start focus / Break). Wheel maths is in wheel_model.py with a test.
- Docked mode (default): her feet rest on the top edge of the Dock (screen free area), slide sideways only, pull up >90 px to
  undock. The timer pill moves above her head when docked. Position and mode are remembered (QSettings).
- Limit: macOS cannot put an animated widget inside the Dock, so "in the Dock" means "standing on it".
Not yet run on a real display.

## 17 Dec 2026 — she was still floating (screenshot)
She appeared mid-screen (window top ~200 pt, the old start position). Likely cause: an old saved "floating" setting or the
pull-up-to-undock drag. Changes: she always starts docked; dragging only slides her sideways (no pull-up undock); only the
right-click "Sit on the Dock" switch lifts her off. A line like "[FeiFei] docked=... free-bottom=... window-bottom=..."
is printed in the terminal 0.7 s after start so the position can be checked.

## 17 Dec 2026 — too big (screenshot)
Pet and cards were too large next to a normal screen. SCALE 1.3 -> 0.8 (about 140 x 105 pt), chat card 340x440 -> 270x340,
timer picker 280x380 -> 236x300, smaller type, smaller timer pill and bubble. Window is 236 pt wide with her centred so the
bubble still has room. She starts on the Dock automatically (no menu step needed).

## 17 Dec 2026 — chat card above her head
Screenshot: the tall card beside her ran down over the Dock icons. She lives at the bottom of the screen, so the free space
is above her. The chat is now a landscape card (360 x 200, input / Send / Load brief on one row) centred above her head;
the timer wheel card goes there too. If she has been lifted so high that there is no room, cards fall back to the side.

## 17 Dec 2026 — speech bubble removed, greeting moves into the chat card
Problems from a recording: the bubble sometimes rendered invisible (worked on the second run, not the first), and the bubble
and the chat card both wanted the space above her head, so only one could show.
Decision: no bubble at all. The chat card opens by itself when she wakes up and starts with: how to begin ('load brief'),
what is coming up, and today's weather (fetched in the background, so the card appears at once). Timer events
(finished, break over) are also announced in the card; in the last minute the timer pill blinks. Her window is now small (160 wide).
Weather: Open-Meteo, no key, only a city's coordinates are sent; offline = no weather line. Default London, `set city <name>` to change.


## 2026-12-17: free-form questions over all term documents
Decision: replaced keyword topics (brief_qa) with a small local retrieval-augmented system (knowledge.py). Why: students ask in natural words; retrieval + citations is more trustworthy than a 0.5B model answering alone. Safeguards: confidence gate (idf-weighted match share), "not found" instead of guessing, numbers in model output must appear in sources. Another student's thesis (RAG journalist assistant) was used only as design inspiration; not indexed or shipped. Unverified on a real machine: Qt window changes, dense embeddings, LLM wording.
