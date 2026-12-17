"""Small custom widgets for the FeiFei window: a scroll wheel and the timer picker built from two wheels."""
from __future__ import annotations

from PyQt6.QtCore import QRectF, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QPainter, QTextOption
from PyQt6.QtWidgets import QDialog, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from wheel_model import WheelModel

INK = QColor("#121212")


class WheelPicker(QWidget):
    """A vertical wheel. Scroll, drag or use the arrow keys; it settles on a row."""
    changed = pyqtSignal(int)

    ROW = 30
    ROWS_SHOWN = 5

    def __init__(self, values, index=0, parent=None):
        super().__init__(parent)
        self.values = list(values)
        self.model = WheelModel(len(self.values), index)
        self.setFixedSize(62, self.ROW * self.ROWS_SHOWN)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._anim = QTimer(self)
        self._anim.setInterval(16)
        self._anim.timeout.connect(self._frame)
        self._settle = QTimer(self, singleShot=True, interval=140)   # after the last scroll tick, settle
        self._settle.timeout.connect(self._do_settle)
        self._drag_y = None
        self._drag_pos = 0.0
        self._last = self.model.index()

    # -- value ------------------------------------------------------------
    def value(self):
        return self.values[self.model.index()]

    def set_value(self, v):
        if v in self.values:
            self.model.set_index(self.values.index(v))
            self._last = self.model.index()
            self.update()

    def _emit_if_changed(self):
        i = self.model.index()
        if i != self._last:
            self._last = i
            self.changed.emit(self.values[i])

    # -- animation --------------------------------------------------------
    def _do_settle(self):
        self.model.snap()
        self._anim.start()

    def _frame(self):
        if not self.model.step():
            self._anim.stop()
        self._emit_if_changed()
        self.update()

    # -- input ------------------------------------------------------------
    def wheelEvent(self, event):
        px = event.pixelDelta().y()
        if px:                                           # trackpad: smooth, follows the fingers
            self.model.nudge(-px / self.ROW)
            self._settle.start()
        else:                                            # mouse wheel: one notch = one row
            steps = event.angleDelta().y() / 120.0
            base = self.model.target if self.model.target is not None else self.model.index()
            self.model.go_to(base - steps)
            self._anim.start()
        self._emit_if_changed()
        self.update()
        event.accept()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._anim.stop()
            self._settle.stop()
            self.model.target = None
            self._drag_y = event.position().y()
            self._drag_pos = self.model.pos
            event.accept()

    def mouseMoveEvent(self, event):
        if self._drag_y is not None:
            want = self._drag_pos - (event.position().y() - self._drag_y) / self.ROW
            self.model.nudge(want - self.model.pos)
            self._emit_if_changed()
            self.update()
            event.accept()

    def mouseReleaseEvent(self, event):
        if self._drag_y is not None:
            moved = abs(event.position().y() - self._drag_y)
            if moved < 4:                                # a click on a row jumps to it
                row = round((event.position().y() - self.height() / 2) / self.ROW)
                self.model.go_to(self.model.pos + row)
            else:
                self.model.snap()
            self._drag_y = None
            self._anim.start()
            event.accept()

    def keyPressEvent(self, event):
        k = event.key()
        if k in (Qt.Key.Key_Up, Qt.Key.Key_Down):
            base = self.model.target if self.model.target is not None else self.model.index()
            self.model.go_to(base + (1 if k == Qt.Key.Key_Down else -1))
            self._anim.start()
        else:
            super().keyPressEvent(event)

    # -- painting ---------------------------------------------------------
    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        cy = self.height() / 2
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#e9e9e6"))
        p.drawRoundedRect(QRectF(4, cy - self.ROW / 2, self.width() - 8, self.ROW), 10, 10)   # the middle band

        base = int(round(self.model.pos))
        for i in range(base - 3, base + 4):
            if not 0 <= i < len(self.values):
                continue
            off = i - self.model.pos
            strength = max(0.0, 1.0 - abs(off) / 2.6)
            if strength <= 0:
                continue
            font = QFont()
            font.setPointSizeF(11 + 6 * max(0.0, 1 - abs(off)))
            font.setBold(abs(off) < 0.5)
            p.setFont(font)
            c = QColor(INK)
            c.setAlphaF(strength)
            p.setPen(c)
            r = QRectF(0, cy + off * self.ROW - self.ROW / 2, self.width(), self.ROW)
            p.drawText(r, f"{self.values[i]:02d}", QTextOption(Qt.AlignmentFlag.AlignCenter))
        p.end()


PICKER_STYLE = """
QDialog { background: #f4f4f2; }
QLabel { color: #121212; font-size: 12px; }
QLabel#title { font-size: 15px; font-weight: bold; }
QPushButton { background: #121212; color: #ffffff; border: none; border-radius: 12px; padding: 7px 12px; font-size: 12px; }
QPushButton:hover { background: #3a3a3a; }
QPushButton:disabled { background: #b9b9b6; }
QPushButton#ghost { background: #ffffff; color: #121212; border: 1.5px solid #121212; padding: 4px 10px; }
QPushButton#ghost:hover { background: #e8e8e6; }
"""


class TimerPicker(QDialog):
    """Pick hours and minutes on two wheels, then start a focus session or a break."""
    chosen = pyqtSignal(str, int)          # ("focus" | "break", minutes)

    def __init__(self, parent=None, minutes: int = 25):
        super().__init__(parent)
        self.setWindowTitle("Set timer")
        self.setWindowFlags(Qt.WindowType.Tool | Qt.WindowType.WindowStaysOnTopHint
                            | Qt.WindowType.CustomizeWindowHint | Qt.WindowType.WindowTitleHint
                            | Qt.WindowType.WindowCloseButtonHint)
        self.setStyleSheet(PICKER_STYLE)

        self.hours = WheelPicker(range(0, 3), minutes // 60)
        self.mins = WheelPicker(range(0, 60), minutes % 60)

        title = QLabel("Set timer")
        title.setObjectName("title")

        wheels = QHBoxLayout()
        wheels.setSpacing(6)
        wheels.addStretch(1)
        for w, unit in ((self.hours, "hr"), (self.mins, "min")):
            wheels.addWidget(w)
            wheels.addWidget(QLabel(unit))
        wheels.addStretch(1)

        chips = QHBoxLayout()
        for m in (15, 25, 50):
            b = QPushButton(f"{m}")
            b.setObjectName("ghost")
            b.clicked.connect(lambda _=False, m=m: self.set_minutes(m))
            chips.addWidget(b)

        self.focus_btn = QPushButton("Start focus")
        self.break_btn = QPushButton("Break")
        self.break_btn.setObjectName("ghost")
        buttons = QHBoxLayout()
        buttons.addWidget(self.focus_btn, 2)
        buttons.addWidget(self.break_btn, 1)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 12, 14, 14)
        lay.setSpacing(8)
        lay.addWidget(title)
        lay.addLayout(wheels)
        lay.addLayout(chips)
        lay.addLayout(buttons)
        self.setFixedSize(236, 300)

        self.hours.changed.connect(self._refresh)
        self.mins.changed.connect(self._refresh)
        self.focus_btn.clicked.connect(lambda: self._go("focus"))
        self.break_btn.clicked.connect(lambda: self._go("break"))
        self._refresh()

    def minutes(self) -> int:
        return self.hours.value() * 60 + self.mins.value()

    def set_minutes(self, m: int):
        m = max(1, min(179, m))
        self.hours.set_value(m // 60)
        self.mins.set_value(m % 60)
        self._refresh()

    def _refresh(self, *_):
        m = self.minutes()
        self.focus_btn.setEnabled(m >= 1)
        self.break_btn.setEnabled(1 <= m <= 60)
        self.focus_btn.setText(f"Start focus ({m} min)" if m >= 1 else "Start focus")

    def _go(self, mode: str):
        self.chosen.emit(mode, self.minutes())
        self.hide()
