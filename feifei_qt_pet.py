"""FeiFei as a desktop pet (PyQt6).

The character is drawn with vector shapes, not a bitmap, so it stays sharp on Retina screens
at any size. Change SCALE to make her bigger or smaller.

Click her to chat. Drag her to move her. Right-click for the menu (Chat, focus timer, Quit).
Type "focus 25", or right-click > Set timer... (a scroll wheel), and a small timer appears.
She stands on the edge of the Dock; drag her sideways to move her along it. Right-click > Sit on the Dock lifts her off.
"""
import html
import re
import math
import random
import sys
import threading
from pathlib import Path

from PyQt6.QtCore import QPoint, QPointF, QRectF, QSettings, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import (
    QColor,
    QCursor,
    QFont,
    QIcon,
    QPainter,
    QPainterPath,
    QPen,
    QPolygonF,
    QTextOption,
)
from PyQt6.QtWidgets import (
    QApplication,
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QLineEdit,
    QMenu,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from feifei_widgets import TimerPicker
from ual_pet_bot import UALPetBot

# --- the character, drawn in a 174 x 130 box (traced from the original Figma design) ----------
SCALE = 0.8
BODY = QRectF(0, 0, 148, 124)               # black oval
SCREEN = QRectF(21, 29, 103, 53)            # white face screen
EYES = ((49, 52), (95, 52))                 # eye centres
EYE_RX, EYE_RY = 6.0, 8.5
BLUSH_LEFT = ((28, 73), (32, 73), (36, 73))   # three little slanted strokes
BLUSH_RIGHT = ((105, 73), (109, 73), (113, 73))
DOTS = (QRectF(154, 38, 14, 15), QRectF(154, 74, 14, 14))   # the two dots on the right
INK = QColor("#121212")

PAD = 10
HEAD_H = 6             # a little air above her head
TIMER_H = 34          # room under the pet for the little timer pill
ART_W, ART_H = 174, 130
WIN_W = 160            # a little wider than she is


MENU_STYLE = """
QMenu { background: #121212; color: #ffffff; border: 1px solid #3a3a3a; border-radius: 14px; padding: 6px; }
QMenu::item { padding: 8px 22px 8px 16px; border-radius: 9px; font-size: 12px; background: transparent; }
QMenu::item:selected { background: #ffffff; color: #121212; }
QMenu::separator { height: 1px; background: #3a3a3a; margin: 5px 10px; }
"""

CHAT_STYLE = """
QDialog { background: #f4f4f2; }
QTextEdit { background: #ffffff; border: 1.5px solid #121212; border-radius: 12px;
            padding: 6px; font-size: 12px; color: #121212; }
QLineEdit { background: #ffffff; border: 1.5px solid #121212; border-radius: 12px;
            padding: 5px 9px; font-size: 12px; color: #121212; }
QPushButton { background: #121212; color: #ffffff; border: none; border-radius: 12px;
              padding: 6px 12px; font-size: 12px; }
QPushButton:hover { background: #3a3a3a; }
QPushButton#ghost { background: #ffffff; color: #121212; border: 1.5px solid #121212; }
QPushButton#ghost:hover { background: #e8e8e6; }
"""


class ChatDialog(QDialog):
    """Small black-and-white chat card. The pet docks it beside herself so it never covers her."""

    W, H = 360, 200
    weather_ready = pyqtSignal(str)
    reply_ready = pyqtSignal(str)

    def __init__(self, bot: UALPetBot, parent=None):
        super().__init__(parent)
        self.bot = bot
        self.setWindowTitle("FeiFei")
        self.setWindowFlags(Qt.WindowType.Tool | Qt.WindowType.WindowStaysOnTopHint
                            | Qt.WindowType.CustomizeWindowHint | Qt.WindowType.WindowTitleHint
                            | Qt.WindowType.WindowCloseButtonHint)
        self.setStyleSheet(CHAT_STYLE)
        self.setFixedSize(self.W, self.H)

        self.chat_area = QTextEdit()
        self.chat_area.setReadOnly(True)

        self.input = QLineEdit()
        self.input.setPlaceholderText("Ask me something…")

        self.send_btn = QPushButton("Send")
        self.load_btn = QPushButton("Load documents")
        self.load_btn.setObjectName("ghost")

        row = QHBoxLayout()
        row.setSpacing(6)
        row.addWidget(self.input, 1)
        row.addWidget(self.send_btn)
        row.addWidget(self.load_btn)

        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(6)
        layout.addWidget(self.chat_area)
        layout.addLayout(row)
        self.setLayout(layout)

        self.send_btn.clicked.connect(self.send_message)
        self.load_btn.clicked.connect(self.load_brief)
        self.input.returnPressed.connect(self.send_message)

        self.bot.pick_file = self._pick_file      # so typing 'load brief' opens the file chooser
        self.bot.pick_files = self._pick_files
        self.reply_ready.connect(self._show_reply)
        self.append("FeiFei", bot.opening_message())
        self.weather_ready.connect(lambda t: t and self.append("FeiFei", t))
        threading.Thread(target=lambda: self.weather_ready.emit(bot.weather_text() or ""), daemon=True).start()

    def append(self, who: str, text: str):
        body = html.escape(text).replace(chr(10), "<br>")
        if who == "You":
            self.chat_area.append(
                f'<table width="100%" cellspacing="0" cellpadding="0" style="margin:6px 0;"><tr>'
                f'<td width="25%"></td>'
                f'<td align="right"><table cellspacing="0" cellpadding="7"><tr>'
                f'<td bgcolor="#121212" style="color:#ffffff;">{body}</td></tr></table></td></tr></table>')
        else:
            self.chat_area.append(
                f'<div style="margin:6px 0;"><b>FeiFei</b><br>{body}</div>')

    def _pick_file(self) -> str:
        files = self._pick_files()
        return files[0] if files else ""

    def _pick_files(self) -> list:
        paths, _ = QFileDialog.getOpenFileNames(
            self, "Choose your briefs, handbooks and guides (select several)", "",
            "Documents (*.pdf *.docx *.txt *.md)")
        return paths

    def load_brief(self):
        paths = self._pick_files()
        if not paths:
            return
        self.append("You", "load documents (" + ", ".join(Path(p).name for p in paths[:3]) + (" ..." if len(paths) > 3 else "") + ")")
        self.append("FeiFei", self.bot.load_documents(paths))

    def _show_reply(self, text: str):
        self.append("FeiFei", text)
        self.input.setEnabled(True)
        self.input.setFocus()

    def send_message(self):
        user_text = self.input.text().strip()
        if not user_text:
            return
        self.input.clear()
        self.append("You", user_text)
        if re.match(r"\s*(load|add)\b", user_text, re.I):          # may open a file chooser: stay on the window thread
            self.append("FeiFei", self.bot.generate_response(user_text))
            return
        self.input.setEnabled(False)                                 # a slow local model must not freeze the window
        threading.Thread(target=lambda: self.reply_ready.emit(self.bot.generate_response(user_text)), daemon=True).start()


class FeiFeiPet(QWidget):

    def __init__(self):
        super().__init__()
        self.bot = UALPetBot()

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        self._pet_w = ART_W * SCALE
        self._pet_h = ART_H * SCALE
        self._settings = QSettings("FeiFei", "pet")
        self._docked = True                      # she always starts standing on the Dock; the menu can lift her off
        self._relayout()

        icon = Path(__file__).parent / "feifei.png"
        if icon.exists():
            self.setWindowIcon(QIcon(str(icon)))

        # animation state
        self._t = 0
        self._blink = 0                      # frames of blink left
        self._next_blink = random.randint(60, 150)
        self._happy = 0                      # frames of happy squint left
        self._look = [0.0, 0.0]              # where the eyes are looking, in art units

        self._drag_pos: QPoint | None = None
        self._raw = QPoint(0, 0)
        self.chat_dialog: ChatDialog | None = None

        self._ticker = QTimer(self)
        self._ticker.timeout.connect(self._tick)
        self._ticker.start(33)

        self.picker: TimerPicker | None = None
        area = self._area()
        x = self._settings.value("x", area.right() - self.width() - 120, type=int)
        self.move(max(area.left(), min(x, area.right() - self.width())), 200)
        if self._docked:
            self.move(self.x(), self._snap_y())
        QTimer.singleShot(500, self.show_chat)       # greeting (how to start, what is due, the weather) opens in the chat card
        QTimer.singleShot(700, self._report_position)

    # ------------------------------------------------------------------ layout
    def _area(self):
        """The part of the screen that is free: it stops at the top of the Dock when the Dock is showing."""
        return (self.screen() or QApplication.primaryScreen()).availableGeometry()

    def _art_y(self) -> float:
        """Where the pet's top edge is inside the window. When docked, the timer pill sits above her head."""
        return PAD + HEAD_H + (TIMER_H if self._docked else 0)

    def _relayout(self):
        bottom = 6 if self._docked else TIMER_H + PAD
        self._ox = (WIN_W - self._pet_w) / 2          # her left edge inside the window
        self.setFixedSize(WIN_W, int(self._art_y() + self._pet_h + bottom))

    def _snap_y(self) -> int:
        """Window top so that her feet rest on the top edge of the Dock."""
        return self._area().bottom() + 1 - self.height() + 3

    def set_docked(self, on: bool):
        if on == self._docked:
            return
        feet = self.y() + self._art_y()              # keep her where she is while the window changes shape
        self._docked = on
        self._relayout()
        self.move(self.x(), int(feet - self._art_y()))
        if on:
            self.move(self.x(), self._snap_y())
        self._dock_chat()

    def _report_position(self):
        """Printed once in the terminal, so a wrong position can be diagnosed from a screenshot."""
        scr = self.screen()
        full, free = scr.geometry(), scr.availableGeometry()
        print(f"[FeiFei] docked={self._docked} screen={full.width()}x{full.height()} "
              f"free-bottom={free.bottom() + 1} window-top={self.y()} window-bottom={self.y() + self.height()}")

    # ------------------------------------------------------------------ speech
    def _tick(self):
        self._t += 1
        if self._blink:
            self._blink -= 1
        else:
            self._next_blink -= 1
            if self._next_blink <= 0:
                self._blink = 4
                self._next_blink = random.randint(60, 180) * (2 if self.bot.focus.mode == 'focus' else 1)
        if self._happy:
            self._happy -= 1

        ev = self.bot.poll_focus()
        if ev:
            kind, msg = ev
            if kind != "one_minute":
                self._happy = 70
                self.show_chat()                         # the finished timer is announced in the chat card
            elif self.chat_dialog is None:
                self.show_chat()
            self.chat_dialog.append("FeiFei", msg)

        if self._docked and self._t % 30 == 0 and self._drag_pos is None:
            area = self._area()                      # the Dock may have been resized, hidden or moved to another screen
            self.move(max(area.left(), min(self.x(), area.right() - self.width())), self._snap_y())
            self._dock_chat()

        focusing = self.bot.focus.mode == "focus" and not self.bot.focus.paused
        # eyes follow the mouse, gently (while she is helping you focus she looks down at her book)
        centre = self.mapToGlobal(QPoint(int(self._ox + 74 * SCALE), int(self._art_y() + 62 * SCALE)))
        d = QCursor.pos() - centre
        dist = math.hypot(d.x(), d.y())
        if focusing:
            target = (0.0, 3.5)
        elif dist > 1:
            k = min(1.0, dist / 300)
            target = (d.x() / dist * 4 * k, d.y() / dist * 3 * k)
        else:
            target = (0.0, 0.0)
        self._look[0] += (target[0] - self._look[0]) * 0.2
        self._look[1] += (target[1] - self._look[1]) * 0.2
        self.update()

    # ---------------------------------------------------------------- painting
    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        bob = math.sin(self._t / 18) * (0.8 if self.bot.focus.mode == "focus" and not self.bot.focus.paused else 2.5)
        p.translate(self._ox, self._art_y() + bob)
        p.scale(SCALE, SCALE)
        p.setPen(Qt.PenStyle.NoPen)

        # soft shadow: a few translucent ovals, growing
        for grow, alpha in ((5, 18), (3, 24), (1, 30)):
            p.setBrush(QColor(0, 0, 0, alpha))
            p.drawEllipse(QRectF(5 - grow / 2, 6 - grow / 2, BODY.width() + grow, BODY.height() + grow))

        p.setBrush(INK)
        p.drawEllipse(BODY)

        p.setBrush(QColor("#f6f6f6"))
        p.drawRoundedRect(SCREEN, 8, 8)

        # eyes: blink or squint shrinks them vertically
        squash = 0.12 if self._blink else (0.3 if self._happy else 1.0)
        p.setBrush(QColor("#dedede"))
        for cx, cy in EYES:
            p.drawEllipse(QPointF(cx + self._look[0], cy + self._look[1]), EYE_RX, EYE_RY * squash)

        pen = QPen(QColor("#cdcdcd"), 1.6)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        p.setPen(pen)
        for x, y in BLUSH_LEFT + BLUSH_RIGHT:
            p.drawLine(QPointF(x, y), QPointF(x + 3, y - 6))
        p.setPen(Qt.PenStyle.NoPen)

        # the two dots: a quiet nod to the colon in UAL's name
        for dot in DOTS:
            p.setBrush(QColor(0, 0, 0, 60))
            p.drawRect(dot.translated(3, 3))
            p.setBrush(INK)
            p.drawRect(dot)
        p.resetTransform()
        if self.bot.focus.running:
            self._paint_timer(p)
        p.end()

    def _paint_timer(self, p: QPainter):
        """A small pill under her: what is running, a progress fill, and the time left."""
        f = self.bot.focus
        w, h = 118.0, 26.0
        x = self._ox + 74 * SCALE - w / 2
        y = PAD + HEAD_H + 4 if self._docked else self._art_y() + self._pet_h + 8
        pill = QPainterPath()
        pill.addRoundedRect(QRectF(x, y, w, h), h / 2, h / 2)
        p.setPen(Qt.PenStyle.NoPen)
        flash = f.mode == "focus" and not f.paused and f.remaining() <= 60 and (self._t // 12) % 2 == 0
        p.setBrush(QColor("#ffffff") if flash else INK)          # the pill blinks in the last minute
        p.setPen(QPen(INK, 1.5) if flash else Qt.PenStyle.NoPen)
        p.drawPath(pill)
        p.setPen(Qt.PenStyle.NoPen)
        p.save()
        p.setClipPath(pill)
        p.setBrush(QColor(255, 255, 255, 46))
        p.drawRect(QRectF(x, y, w * f.progress(), h))        # fills up as time passes
        p.restore()

        label = "PAUSED" if f.paused else ("BREAK" if f.mode == "break" else "FOCUS")
        small = QFont()
        small.setPointSizeF(7.5)
        small.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 1.1)
        p.setFont(small)
        p.setPen(QColor("#555555") if flash else QColor("#bdbdbd"))
        p.drawText(QRectF(x + 12, y, 52, h), label, QTextOption(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft))

        big = QFont("Menlo")
        big.setStyleHint(QFont.StyleHint.Monospace)
        big.setPointSizeF(11.5)
        big.setBold(True)
        p.setFont(big)
        p.setPen(INK if flash else (QColor("#ffffff") if not f.paused else QColor("#8a8a8a")))
        p.drawText(QRectF(x, y, w - 12, h), f.label(), QTextOption(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight))

    # ------------------------------------------------------------------- mouse
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint()
            self._raw = QPoint(self.pos())
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.MouseButton.LeftButton and self._drag_pos is not None:
            now = event.globalPosition().toPoint()
            self._raw = self._raw + now - self._drag_pos       # where she would be if she were free
            self._drag_pos = now
            if self._docked:
                self.move(self._raw.x(), self._snap_y())      # slides along the Dock, stays on it
            else:
                self.move(self._raw)
            self._dock_chat()
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self._drag_pos is not None:
            moved = (event.globalPosition().toPoint() - self._drag_pos).manhattanLength()
            self._drag_pos = None
            self._settings.setValue("x", self.x())
            if moved < 3:
                self._happy = 18
                self.open_chat()
            event.accept()

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        # frameless + transparent corners so the rounded black card shows (otherwise macOS draws a square grey box)
        menu.setWindowFlags(menu.windowFlags() | Qt.WindowType.FramelessWindowHint | Qt.WindowType.NoDropShadowWindowHint)
        menu.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        menu.setStyleSheet(MENU_STYLE)
        menu.addAction("Chat with FeiFei", self.open_chat)
        menu.addSeparator()
        f = self.bot.focus
        if f.running:
            if f.paused:
                menu.addAction("Resume timer", lambda: self._run("resume"))
            else:
                menu.addAction("Pause timer", lambda: self._run("pause"))
            menu.addAction(f"Stop timer ({f.label()} left)", lambda: self._run("stop timer"))
        else:
            menu.addAction("Set timer…", self.open_picker)
            menu.addAction("Focus 25 min", lambda: self._run("focus 25"))
            menu.addAction("Focus 50 min", lambda: self._run("focus 50"))
            menu.addAction("Break 5 min", lambda: self._run("break 5"))
        menu.addSeparator()
        dock = menu.addAction("Sit on the Dock")
        dock.setCheckable(True)
        dock.setChecked(self._docked)
        dock.toggled.connect(self.set_docked)
        menu.addAction("Quit FeiFei", QApplication.instance().quit)
        menu.exec(event.globalPos())

    def _run(self, command: str):
        """Same as typing the command in the chat."""
        reply = self.bot.generate_response(command)
        self.show_chat()
        self.chat_dialog.append("You", command)
        self.chat_dialog.append("FeiFei", reply)

    def _dock_chat(self):
        for dlg in (self.chat_dialog, self.picker):
            if dlg is not None and dlg.isVisible():
                self._place_beside(dlg)

    def _place_beside(self, dlg):
        """Put a card above the pet's head (or beside her if there is no room above)."""
        geo = self.frameGeometry()
        area = self._area()
        fw, fh = dlg.frameGeometry().width(), dlg.frameGeometry().height()
        # first choice: above her head, centred (she lives at the bottom of the screen, so the space above is free)
        y = self.y() + PAD + HEAD_H - fh
        if y >= area.top():
            x = max(area.left(), min(geo.center().x() - fw // 2, area.right() - fw))
            dlg.move(x, y)
            return
        # no room above (she was lifted to the top of the screen): beside her instead
        x = geo.right() + 8
        if x + fw > area.right():
            x = geo.left() - fw - 8
        x = max(area.left(), min(x, area.right() - fw))
        dlg.move(x, max(area.top(), min(geo.bottom() - fh, area.bottom() - fh)))

    def open_picker(self):
        if self.picker is None:
            self.picker = TimerPicker(self)
            self.picker.chosen.connect(lambda mode, m: self._run(f"{mode} {m}"))
        if self.picker.isVisible():
            self.picker.hide()
            return
        if self.chat_dialog is not None:
            self.chat_dialog.hide()                  # one card at a time beside her
        self.picker.show()
        self._place_beside(self.picker)
        self.picker.raise_()
        self.picker.activateWindow()

    def show_chat(self):
        """Make sure the chat card is open above her (never closes it)."""
        if self.chat_dialog is None:
            self.chat_dialog = ChatDialog(self.bot, self)
        if self.chat_dialog.isVisible():
            return
        if self.picker is not None:
            self.picker.hide()
        self.chat_dialog.show()
        self._dock_chat()
        self.chat_dialog.raise_()
        self.chat_dialog.activateWindow()
        self.chat_dialog.input.setFocus()

    def open_chat(self):
        if self.chat_dialog is not None and self.chat_dialog.isVisible():   # click again = tuck the chat away
            self.chat_dialog.hide()
        else:
            self.show_chat()


def main():
    app = QApplication(sys.argv)
    pet = FeiFeiPet()
    pet.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
