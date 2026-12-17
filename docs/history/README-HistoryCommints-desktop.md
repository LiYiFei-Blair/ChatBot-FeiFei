# 2025.11.25
import tkinter as tk
from tkinter.scrolledtext import ScrolledText

from ual_pet_bot import UALPetBot


class FeiFeiApp:
    def __init__(self, root):
        self.root = root
        self.root.title("FeiFei – UAL Pocket Pet")
        self.root.geometry("500x400")

        self.bot = UALPetBot()

        self.chat_box = ScrolledText(root, wrap=tk.WORD, state="disabled")
        self.chat_box.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        bottom_frame = tk.Frame(root)
        bottom_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        self.entry = tk.Entry(bottom_frame)
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.entry.bind("<Return>", self.send_message)

        send_btn = tk.Button(bottom_frame, text="Send", command=self.send_message)
        send_btn.pack(side=tk.RIGHT, padx=(5, 0))

        self.append_text("FeiFei", "Hi! I'm FeiFei — your tiny UAL pocket pet.")
        self.append_text("FeiFei", "How are you feeling today?")

    def append_text(self, speaker, text):
        self.chat_box.config(state="normal")
        self.chat_box.insert(tk.END, f"{speaker}: {text}\n")
        self.chat_box.see(tk.END)
        self.chat_box.config(state="disabled")

    def send_message(self, event=None):
        user_text = self.entry.get().strip()
        if not user_text:
            return
        self.entry.delete(0, tk.END)

        self.append_text("You", user_text)
        reply = self.bot.generate_response(user_text)
        self.append_text("FeiFei", reply)

if __name__ == "__main__":
    root = tk.Tk()
    app = FeiFeiApp(root)
    root.mainloop()


# 2025.11.29
import tkinter as tk
from tkinter.scrolledtext import ScrolledText
from PIL import Image, ImageTk
from pathlib import Path

from ual_pet_bot import UALPetBot


class FeiFeiApp:
    def __init__(self, root):
        self.root = root
        self.root.title("FeiFei – UAL Pocket Pet")
        self.root.geometry("520x430")

        self.bot = UALPetBot()

        top_frame = tk.Frame(root)
        top_frame.pack(fill=tk.X, padx=10, pady=(10, 0))

        img_path = Path(__file__).parent / "feifei.png"
        try:
            img = Image.open(img_path).resize((80, 60))
            self.feifei_img = ImageTk.PhotoImage(img)
            icon_label = tk.Label(top_frame, image=self.feifei_img)
            icon_label.pack(side=tk.LEFT, padx=(0, 10))
        except Exception:
            icon_label = tk.Label(top_frame, text="FeiFei", font=("Helvetica", 16))
            icon_label.pack(side=tk.LEFT, padx=(0, 10))

        title_label = tk.Label(top_frame, text="FeiFei – UAL Pocket Pet", font=("Helvetica", 14))
        title_label.pack(side=tk.LEFT, anchor="w")

        self.chat_box = ScrolledText(root, wrap=tk.WORD, state="disabled")
        self.chat_box.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        bottom_frame = tk.Frame(root)
        bottom_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        self.entry = tk.Entry(bottom_frame)
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.entry.bind("<Return>", self.send_message)

        send_btn = tk.Button(bottom_frame, text="Send", command=self.send_message)
        send_btn.pack(side=tk.RIGHT, padx=(5, 0))

        self.append_text("FeiFei", "Hi! I'm FeiFei — your tiny UAL pocket pet.")
        self.append_text("FeiFei", "How are you feeling today?")

    def append_text(self, speaker, text):
        self.chat_box.config(state="normal")
        self.chat_box.insert(tk.END, f"{speaker}: {text}\n")
        self.chat_box.see(tk.END)
        self.chat_box.config(state="disabled")

    def send_message(self, event=None):
        user_text = self.entry.get().strip()
        if not user_text:
            return
        self.entry.delete(0, tk.END)

        self.append_text("You", user_text)
        reply = self.bot.generate_response(user_text)
        self.append_text("FeiFei", reply)


if __name__ == "__main__":
    root = tk.Tk()
    app = FeiFeiApp(root)
    root.mainloop()

# 2025.11.29
import tkinter as tk
from PIL import Image, ImageTk
from pathlib import Path

from ual_pet_bot import UALPetBot


class DesktopPet:
    def __init__(self):
        self.bot = UALPetBot()

        self.root = tk.Tk()
        self.root.title("FeiFei Desktop Pet")

        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)

        try:
            self.root.attributes("-transparent", True)
            self.root.config(bg="systemTransparent")
        except Exception:
            self.root.config(bg="white")

        img_path = Path(__file__).parent / "feifei.png"
        img = Image.open(img_path).resize((260, 180))
        self.pet_img = ImageTk.PhotoImage(img)

        self.label = tk.Label(self.root, image=self.pet_img, bg="white")
        self.label.pack()

        self.label.bind("<ButtonPress-1>", self.start_move)
        self.label.bind("<B1-Motion>", self.do_move)

        self.root.geometry("+200+200")
        self.root.mainloop()

    def start_move(self, event):
        self.x = event.x
        self.y = event.y

    def do_move(self, event):
        dx = event.x - self.x
        dy = event.y - self.y
        x = self.root.winfo_x() + dx
        y = self.root.winfo_y() + dy
        self.root.geometry(f"+{x}+{y}")


if __name__ == "__main__":
    DesktopPet()

# 2025.11.29
import tkinter as tk
from tkinter.scrolledtext import ScrolledText
from PIL import Image, ImageTk
from pathlib import Path

from ual_pet_bot import UALPetBot

FEIFEI_IMG = "feifei.png"


class DesktopPet:
    def __init__(self):
        self.bot = UALPetBot()

        self.root = tk.Tk()
        self.root.title("FeiFei Desktop Pet")

        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)

        try:
            self.root.attributes("-transparent", True)
            self.root.config(bg="systemTransparent")
        except Exception:
            self.root.config(bg="white")

        img_path = Path(__file__).parent / FEIFEI_IMG
        img = Image.open(img_path).resize((260, 180))
        self.pet_img = ImageTk.PhotoImage(img)

        self.label = tk.Label(self.root, image=self.pet_img, bg="white")
        self.label.pack()

        self.dialog = tk.Label(
            self.root,
            bg="white",
            fg="black",
            font=("Helvetica", 12),
            wraplength=180,
            justify="left",
        )
        self.dialog.place(x=0, y=-20)
        self.dialog.lower()

        self.label.bind("<Button-1>", self.open_chat_window)
        self.label.bind("<B1-Motion>", self.do_move)

        self.say("Hi! I'm FeiFei 🐾✨ Touch me or chat with me!")

        self.root.mainloop()

    def do_move(self, event):
        x = self.root.winfo_x() + event.x
        y = self.root.winfo_y() + event.y
        self.root.geometry(f"+{x}+{y}")

    def say(self, text):
        self.dialog.config(text=text)
        self.dialog.lift()

    def open_chat_window(self, event=None):
        chat = tk.Toplevel()
        chat.title("Chat with FeiFei")
        chat.geometry("350x450")

        text_area = ScrolledText(chat, wrap="word", state="disabled")
        text_area.pack(expand=True, fill="both")

        def insert(s, who="FeiFei"):
            text_area.config(state="normal")
            text_area.insert("end", f"{who}: {s}\n")
            text_area.config(state="disabled")
            text_area.see("end")

        insert("Hi! You found the secret chat window! 🐾✨")

        entry = tk.Entry(chat)
        entry.pack(fill="x")

        def send_msg(event=None):
            user_text = entry.get().strip()
            if not user_text:
                return
            entry.delete(0, tk.END)

            insert(user_text, "You")

            reply = self.bot.generate_response(user_text)
            insert(reply, "FeiFei")

            self.say(reply)

        entry.bind("<Return>", send_msg)
        tk.Button(chat, text="Send", command=send_msg).pack()

    def start_move(self, event):
        self.x = event.x
        self.y = event.y

    def do_move(self, event):
        dx = event.x - getattr(self, "x", event.x)
        dy = event.y - getattr(self, "y", event.y)
        x = self.root.winfo_x() + dx
        y = self.root.winfo_y() + dy
        self.root.geometry(f"+{x}+{y}")


if __name__ == "__main__":
    DesktopPet()

# 2025.11.29
import tkinter as tk
from tkinter.scrolledtext import ScrolledText
from PIL import Image, ImageTk
from pathlib import Path

from ual_pet_bot import UALPetBot

FEIFEI_IMG = "feifei.png"


class DesktopPet:
    def __init__(self):
        self.bot = UALPetBot()

        self.root = tk.Tk()
        self.root.title("FeiFei Desktop Pet")

        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)

        try:
            self.root.attributes("-transparent", True)
            self.root.config(bg="systemTransparent")
        except Exception:
            self.root.config(bg="#ffffff")

        img_path = Path(__file__).parent / FEIFEI_IMG
        img = Image.open(img_path).resize((260, 180))
        self.pet_img = ImageTk.PhotoImage(img)

        self.label = tk.Label(self.root, image=self.pet_img, bg="#ffffff")
        self.label.pack()

        self.dialog = tk.Label(
            self.root,
            bg="#ffffff",
            fg="black",
            font=("Helvetica", 11),
            wraplength=180,
            justify="left",
        )
        self.dialog.place(x=10, y=-30)
        self.dialog.lower()

        self.label.bind("<ButtonPress-1>", self.start_move)
        self.label.bind("<B1-Motion>", self.do_move)
        self.label.bind("<ButtonRelease-1>", self.open_chat_window)

        self.say("Hi! I'm FeiFei 🐾✨ Touch me or chat with me!")

        self.root.geometry("+200+200")
        self.root.mainloop()

    def start_move(self, event):
        self.drag_x = event.x
        self.drag_y = event.y

    def do_move(self, event):
        dx = event.x - self.drag_x
        dy = event.y - self.drag_y
        x = self.root.winfo_x() + dx
        y = self.root.winfo_y() + dy
        self.root.geometry(f"+{x}+{y}")

    def say(self, text):
        self.dialog.config(text=text)
        self.dialog.lift()

    def open_chat_window(self, event=None):
        chat = tk.Toplevel(self.root)
        chat.title("Chat with FeiFei")
        chat.geometry("360x460")

        text_area = ScrolledText(chat, wrap="word", state="disabled")
        text_area.pack(expand=True, fill="both")

        def insert(s, who="FeiFei"):
            text_area.config(state="normal")
            text_area.insert("end", f"{who}: {s}\n")
            text_area.config(state="disabled")
            text_area.see("end")

        insert("Hi! You found the secret chat window! 🐾✨")

        entry = tk.Entry(chat)
        entry.pack(fill="x")

        def send_msg(event=None):
            user_text = entry.get().strip()
            if not user_text:
                return
            entry.delete(0, tk.END)

            insert(user_text, "You")

            reply = self.bot.generate_response(user_text)
            insert(reply, "FeiFei")
            self.say(reply)

        entry.bind("<Return>", send_msg)
        tk.Button(chat, text="Send", command=send_msg).pack()


if __name__ == "__main__":
    DesktopPet()

# 2025.11.29
import sys
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap, QIcon
from PyQt6.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout


class FeiFeiPet(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        img_path = Path(__file__).parent / "feifei.png"
        pix = QPixmap(str(img_path))

        self.label = QLabel()
        self.label.setPixmap(pix)
        self.label.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.label)
        self.setLayout(layout)

        self.setWindowIcon(QIcon(str(img_path)))
        self.move(200, 200)


def main():
    app = QApplication(sys.argv)
    pet = FeiFeiPet()
    pet.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

# 2025.11.29
import sys
from pathlib import Path

from PyQt6.QtCore import Qt, QPoint
from PyQt6.QtGui import QPixmap, QIcon
from PyQt6.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout


class FeiFeiPet(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        img_path = Path(__file__).parent / "feifei.png"
        pix = QPixmap(str(img_path))

        self.label = QLabel()
        self.label.setPixmap(pix)
        self.label.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.label)
        self.setLayout(layout)

        self.setWindowIcon(QIcon(str(img_path)))
        self.move(200, 200)

        self._drag_pos = None

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.MouseButton.LeftButton and self._drag_pos is not None:
            delta = event.globalPosition().toPoint() - self._drag_pos
            self.move(self.pos() + delta)
            self._drag_pos = event.globalPosition().toPoint()
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = None
            event.accept()


def main():
    app = QApplication(sys.argv)
    pet = FeiFeiPet()
    pet.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

# 2025.11.30
import sys
from pathlib import Path

from PyQt6.QtCore import Qt, QPoint
from PyQt6.QtGui import QPixmap, QIcon
from PyQt6.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QVBoxLayout,
    QDialog,
    QTextEdit,
    QLineEdit,
    QPushButton,
    QHBoxLayout,
)

from ual_pet_bot import UALPetBot


class ChatDialog(QDialog):
    def __init__(self, bot: UALPetBot, parent=None):
        super().__init__(parent)
        self.bot = bot
        self.setWindowTitle("Chat with FeiFei")
        self.resize(380, 460)

        self.chat_area = QTextEdit()
        self.chat_area.setReadOnly(True)

        self.input = QLineEdit()
        self.input.setPlaceholderText("Type here and press Enter…")

        self.send_btn = QPushButton("Send")

        bottom = QHBoxLayout()
        bottom.addWidget(self.input)
        bottom.addWidget(self.send_btn)

        layout = QVBoxLayout()
        layout.addWidget(self.chat_area)
        layout.addLayout(bottom)
        self.setLayout(layout)

        self.send_btn.clicked.connect(self.send_message)
        self.input.returnPressed.connect(self.send_message)

        self.append("FeiFei", "Hi! You found the secret chat window!")

    def append(self, who: str, text: str):
        self.chat_area.append(f"<b>{who}:</b> {text}")

    def send_message(self):
        user_text = self.input.text().strip()
        if not user_text:
            return
        self.input.clear()
        self.append("You", user_text)

        reply = self.bot.generate_response(user_text)
        self.append("FeiFei", reply)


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

        img_path = Path(__file__).parent / "feifei.png"
        pix = QPixmap(str(img_path))

        self.label = QLabel()
        self.label.setPixmap(pix)
        self.label.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.label)
        self.setLayout(layout)

        self.setWindowIcon(QIcon(str(img_path)))
        self.move(200, 200)

        self._drag_pos = None
        self.chat_dialog = None

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.MouseButton.LeftButton and self._drag_pos is not None:
            delta = event.globalPosition().toPoint() - self._drag_pos
            self.move(self.pos() + delta)
            self._drag_pos = event.globalPosition().toPoint()
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if self._drag_pos is not None:
                self.open_chat()
            self._drag_pos = None
            event.accept()

    def open_chat(self):
        if self.chat_dialog is None:
            self.chat_dialog = ChatDialog(self.bot, self)
        self.chat_dialog.show()
        self.chat_dialog.raise_()
        self.chat_dialog.activateWindow()


def main():
    app = QApplication(sys.argv)
    pet = FeiFeiPet()
    pet.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

# 2025.11.30
import sys
from pathlib import Path

from PyQt6.QtCore import Qt, QPoint
from PyQt6.QtGui import QPixmap, QIcon
from PyQt6.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QVBoxLayout,
    QDialog,
    QTextEdit,
    QLineEdit,
    QPushButton,
    QHBoxLayout,
)

from ual_pet_bot import UALPetBot


class ChatDialog(QDialog):
    def __init__(self, bot: UALPetBot, parent=None):
        super().__init__(parent)
        self.bot = bot
        self.setWindowTitle("Chat with FeiFei 🐾")
        self.resize(380, 460)

        self.chat_area = QTextEdit()
        self.chat_area.setReadOnly(True)

        self.input = QLineEdit()
        self.input.setPlaceholderText("Type here and press Enter…")

        self.send_btn = QPushButton("Send")

        bottom = QHBoxLayout()
        bottom.addWidget(self.input)
        bottom.addWidget(self.send_btn)

        layout = QVBoxLayout()
        layout.addWidget(self.chat_area)
        layout.addLayout(bottom)
        self.setLayout(layout)

        self.send_btn.clicked.connect(self.send_message)
        self.input.returnPressed.connect(self.send_message)

        self.append("FeiFei", "Hi! You found the secret chat window! 🐾✨")

    def append(self, who: str, text: str):
        self.chat_area.append(f"<b>{who}:</b> {text}")

    def send_message(self):
        user_text = self.input.text().strip()
        if not user_text:
            return
        self.input.clear()
        self.append("You", user_text)

        reply = self.bot.generate_response(user_text)
        self.append("FeiFei", reply)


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

        img_path = Path(__file__).parent / "feifei.png"
        pix = QPixmap(str(img_path))

        self.label = QLabel()
        self.label.setPixmap(pix)
        self.label.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        self.bubble = QLabel("chat with me!", self)
        self.bubble.setStyleSheet(
            "QLabel {"
            " color: black;"
            " background: rgba(255,255,255,220);"
            " border-radius: 8px;"
            " padding: 4px 8px;"
            " font-size: 11px;"
            "}"
        )
        self.bubble.adjustSize()
        self.bubble.move(20, 25)

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.label)
        self.setLayout(layout)

        self._drag_pos = None
        self.chat_dialog = None

        self.setWindowIcon(QIcon(str(img_path)))
        self.move(200, 200)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.MouseButton.LeftButton and self._drag_pos is not None:
            delta = event.globalPosition().toPoint() - self._drag_pos
            self.move(self.pos() + delta)
            self._drag_pos = event.globalPosition().toPoint()
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if self._drag_pos is not None:
                self.open_chat()
            self._drag_pos = None
            event.accept()

    def open_chat(self):
        if self.chat_dialog is None:
            self.chat_dialog = ChatDialog(self.bot, self)
        self.chat_dialog.show()
        self.chat_dialog.raise_()
        self.chat_dialog.activateWindow()


def main():
    app = QApplication(sys.argv)
    pet = FeiFeiPet()
    pet.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

# 2025.11.30
import sys
from pathlib import Path

from PyQt6.QtCore import Qt, QPoint
from PyQt6.QtGui import QPixmap, QIcon
from PyQt6.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QVBoxLayout,
    QDialog,
    QTextEdit,
    QLineEdit,
    QPushButton,
    QHBoxLayout,
)

from ual_pet_bot import UALPetBot


class ChatDialog(QDialog):
    def __init__(self, bot: UALPetBot, parent=None):
        super().__init__(parent)
        self.bot = bot
        self.setWindowTitle("Chat with FeiFei 🐾")
        self.resize(380, 460)

        self.chat_area = QTextEdit()
        self.chat_area.setReadOnly(True)

        self.input = QLineEdit()
        self.input.setPlaceholderText("Type here and press Enter…")

        self.send_btn = QPushButton("Send")

        bottom = QHBoxLayout()
        bottom.addWidget(self.input)
        bottom.addWidget(self.send_btn)

        layout = QVBoxLayout()
        layout.addWidget(self.chat_area)
        layout.addLayout(bottom)
        self.setLayout(layout)

        self.send_btn.clicked.connect(self.send_message)
        self.input.returnPressed.connect(self.send_message)

        self.append("FeiFei", "Hi! You found the secret chat window! 🐾✨")

    def append(self, who: str, text: str):
        self.chat_area.append(f"<b>{who}:</b> {text}")

    def send_message(self):
        user_text = self.input.text().strip()
        if not user_text:
            return
        self.input.clear()
        self.append("You", user_text)

        reply = self.bot.generate_response(user_text)
        self.append("FeiFei", reply)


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

        img_path = Path(__file__).parent / "feifei.png"
        pix = QPixmap(str(img_path))
        if pix.isNull():
            raise FileNotFoundError(f"Cannot load feifei.png at {img_path}")

        self.label = QLabel()
        self.label.setPixmap(pix)
        self.label.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        self.bubble = QLabel("chat with me!", self)
        self.bubble.setStyleSheet(
            "QLabel {"
            " color: black;"
            " background: rgba(255,255,255,220);"
            " border-radius: 8px;"
            " padding: 4px 8px;"
            " font-size: 11px;"
            "}"
        )
        self.bubble.adjustSize()
        self.bubble.move(20, 25)

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.label)
        self.setLayout(layout)

        self._drag_pos: QPoint | None = None

        self.chat_dialog: ChatDialog | None = None

        self.setWindowIcon(QIcon(str(img_path)))

        self.move(200, 200)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if event.type() == event.Type.MouseButtonPress and event.buttons() == Qt.MouseButton.LeftButton:
                self._drag_pos = event.globalPosition().toPoint()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.MouseButton.LeftButton:
            if self._drag_pos is not None:
                delta = event.globalPosition().toPoint() - self._drag_pos
                self.move(self.pos() + delta)
                self._drag_pos = event.globalPosition().toPoint()
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if self._drag_pos is not None:
                delta = event.globalPosition().toPoint() - self._drag_pos
                if delta.manhattanLength() < 3:
                    self.open_chat()
                self._drag_pos = None
            event.accept()

    def open_chat(self):
        if self.chat_dialog is None:
            self.chat_dialog = ChatDialog(self.bot, self)
        self.chat_dialog.show()
        self.chat_dialog.raise_()
        self.chat_dialog.activateWindow()


def main():
    app = QApplication(sys.argv)
    pet = FeiFeiPet()
    pet.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()












