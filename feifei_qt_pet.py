"""FeiFei as a desktop pet (PyQt6).

The character is drawn with vector shapes, not a bitmap, so it stays sharp on Retina screens
at any size. Change SCALE to make her bigger or smaller.

Click her to chat. Drag her to move her. Right-click for the menu (Chat, Quit).
"""
import html
import math
import random
import sys
from pathlib import Path

from PyQt6.QtCore import QPoint, QPointF, QRectF, Qt, QTimer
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

from ual_pet_bot import UALPetBot

# --- the character, drawn in a 174 x 130 box (traced from the original Figma design) ----------
SCALE = 1.3
BODY = QRectF(0, 0, 148, 124)               # black oval
SCREEN = QRectF(21, 29, 103, 53)            # white face screen
EYES = ((49, 52), (95, 52))                 # eye centres
EYE_RX, EYE_RY = 6.0, 8.5
BLUSH_LEFT = ((28, 73), (32, 73), (36, 73))   # three little slanted strokes
BLUSH_RIGHT = ((105, 73), (109, 73), (113, 73))
DOTS = (QRectF(154, 38, 14, 15), QRectF(154, 74, 14, 14))   # the two dots on the right
INK = QColor("#121212")

PAD = 14
BUBBLE_H = 78
ART_W, ART_H = 174, 130


CHAT_STYLE = """
QDialog { background: #f4f4f2; }
QTextEdit { background: #ffffff; border: 1.5px solid #121212; border-radius: 14px;
            padding: 8px; font-size: 13px; color: #121212; }
QLineEdit { background: #ffffff; border: 1.5px solid #121212; border-radius: 12px;
            padding: 7px 10px; font-size: 13px; color: #121212; }
QPushButton { background: #121212; color: #ffffff; border: none; border-radius: 12px;
              padding: 8px 14px; font-size: 13px; }
QPushButton:hover { background: #3a3a3a; }
QPushButton#ghost { background: #ffffff; color: #121212; border: 1.5px solid #121212; }
QPushButton#ghost:hover { background: #e8e8e6; }
"""


class ChatDialog(QDialog):
    """Small black-and-white chat card. The pet docks it beside herself so it never covers her."""

    W, H = 340, 440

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
        self.load_btn = QPushButton("Load brief")
        self.load_btn.setObjectName("ghost")

        row = QHBoxLayout()
        row.addWidget(self.input)
        row.addWidget(self.send_btn)

        layout = QVBoxLayout()
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)
        layout.addWidget(self.chat_area)
        layout.addLayout(row)
        layout.addWidget(self.load_btn)
        self.setLayout(layout)

        self.send_btn.clicked.connect(self.send_message)
        self.load_btn.clicked.connect(self.load_brief)
        self.input.returnPressed.connect(self.send_message)

        self.append("FeiFei", "Hi! Say 'load brief' or press the button, and I'll learn your deadlines.")

    def append(self, who: str, text: str):
        body = html.escape(text).replace(chr(10), "<br>")
        if who == "You":
            self.chat_area.append(
                f'<div align="right" style="margin:6px 0;"><span style="background-color:#121212;'
                f'color:#ffffff;">&nbsp;{body}&nbsp;</span></div>')
        else:
            self.chat_area.append(
                f'<div style="margin:6px 0;"><b>FeiFei</b><br>{body}</div>')

    def load_brief(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Choose an assessment brief or handbook", "",
            "Documents (*.pdf *.docx *.txt *.md)")
        if not path:
            return
        self.append("You", f"load brief ({Path(path).name})")
        self.append("FeiFei", self.bot.load_brief(path))

    def send_message(self):
        user_text = self.input.text().strip()
        if not user_text:
            return
        self.input.clear()
        self.append("You", user_text)
        self.append("FeiFei", self.bot.generate_response(user_text))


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
        self.setFixedSize(int(self._pet_w + 2 * PAD), int(self._pet_h + BUBBLE_H + 2 * PAD))

        icon = Path(__file__).parent / "feifei.png"
        if icon.exists():
            self.setWindowIcon(QIcon(str(icon)))

        # animation state
        self._t = 0
        self._blink = 0                      # frames of blink left
        self._next_blink = random.randint(60, 150)
        self._happy = 0                      # frames of happy squint left
        self._look = [0.0, 0.0]              # where the eyes are looking, in art units
        self._bubble_text = ""
        self._bubble_timer = QTimer(self, singleShot=True)
        self._bubble_timer.timeout.connect(self._hide_bubble)

        self._drag_pos: QPoint | None = None
        self.chat_dialog: ChatDialog | None = None

        self._ticker = QTimer(self)
        self._ticker.timeout.connect(self._tick)
        self._ticker.start(33)

        self.move(200, 200)
        self.say(self.bot.startup_message(), 8000)

    # ------------------------------------------------------------------ speech
    def say(self, text: str, ms: int = 6000):
        text = text.strip()
        self._bubble_text = text if len(text) <= 110 else text[:107] + "…"
        self._bubble_timer.start(ms)
        self.update()

    def _hide_bubble(self):
        self._bubble_text = ""
        self.update()

    # --------------------------------------------------------------- animation
    def _tick(self):
        self._t += 1
        if self._blink:
            self._blink -= 1
        else:
            self._next_blink -= 1
            if self._next_blink <= 0:
                self._blink = 4
                self._next_blink = random.randint(60, 180)
        if self._happy:
            self._happy -= 1

        # eyes follow the mouse, gently
        centre = self.mapToGlobal(QPoint(int(PAD + 74 * SCALE), int(PAD + BUBBLE_H + 62 * SCALE)))
        d = QCursor.pos() - centre
        dist = math.hypot(d.x(), d.y())
        if dist > 1:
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
        if self._bubble_text:
            self._paint_bubble(p)

        bob = math.sin(self._t / 18) * 2.5
        p.translate(PAD, PAD + BUBBLE_H + bob)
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
        p.end()

    def _paint_bubble(self, p: QPainter):
        rect = QRectF(PAD, PAD, self.width() - 2 * PAD, BUBBLE_H - 20)
        body = QPainterPath()
        body.addRoundedRect(rect, 14, 14)
        tip_x = PAD + 74 * SCALE
        tail = QPainterPath()
        tail.addPolygon(QPolygonF([
            QPointF(tip_x - 9, rect.bottom() - 1),
            QPointF(tip_x + 9, rect.bottom() - 1),
            QPointF(tip_x, rect.bottom() + 12),
        ]))
        p.setPen(QPen(INK, 1.5))
        p.setBrush(QColor(255, 255, 255, 245))
        p.drawPath(body.united(tail))

        font = QFont()
        font.setPointSizeF(11.5)
        p.setFont(font)
        p.setPen(INK)
        opt = QTextOption(Qt.AlignmentFlag.AlignCenter)
        opt.setWrapMode(QTextOption.WrapMode.WordWrap)
        p.drawText(rect.adjusted(12, 6, -12, -6), self._bubble_text, opt)

    # ------------------------------------------------------------------- mouse
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.MouseButton.LeftButton and self._drag_pos is not None:
            now = event.globalPosition().toPoint()
            self.move(self.pos() + now - self._drag_pos)
            self._drag_pos = now
            self._dock_chat()
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self._drag_pos is not None:
            moved = (event.globalPosition().toPoint() - self._drag_pos).manhattanLength()
            self._drag_pos = None
            if moved < 3:
                self._happy = 18
                self.open_chat()
            event.accept()

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        menu.addAction("Chat with FeiFei", self.open_chat)
        menu.addSeparator()
        menu.addAction("Quit FeiFei", QApplication.instance().quit)
        menu.exec(event.globalPos())

    def _dock_chat(self):
        """Put the chat card beside the pet (right side, or left if there is no room)."""
        dlg = self.chat_dialog
        if dlg is None or not dlg.isVisible():
            return
        geo = self.frameGeometry()
        area = (self.screen() or QApplication.primaryScreen()).availableGeometry()
        x = geo.right() + 8
        if x + dlg.width() > area.right():
            x = geo.left() - dlg.width() - 8
        x = max(area.left(), min(x, area.right() - dlg.width()))
        y = geo.bottom() - dlg.height()
        y = max(area.top(), min(y, area.bottom() - dlg.height()))
        dlg.move(x, y)

    def open_chat(self):
        if self.chat_dialog is None:
            self.chat_dialog = ChatDialog(self.bot, self)
        if self.chat_dialog.isVisible():          # click again = tuck the chat away
            self.chat_dialog.hide()
            return
        self.chat_dialog.show()
        self._dock_chat()
        self.chat_dialog.raise_()
        self.chat_dialog.activateWindow()
        self.chat_dialog.input.setFocus()


def main():
    app = QApplication(sys.argv)
    pet = FeiFeiPet()
    pet.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()