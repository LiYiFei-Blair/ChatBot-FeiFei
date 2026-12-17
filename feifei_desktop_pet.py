import tkinter as tk
from tkinter import filedialog
from tkinter.scrolledtext import ScrolledText
from PIL import Image, ImageTk
import os

from ual_pet_bot import UALPetBot

FEIFEI_IMG = "feifei.png"   # 请确保图片在同目录


class DesktopPet:
    def __init__(self):
        self.bot = UALPetBot()

        self.root = tk.Tk()
        self.root.title("FeiFei Desktop Pet")

        # 透明 + 无边框
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)

        # macOS 透明处理
        try:
            self.root.attributes("-transparent", True)
            self.root.config(bg="systemTransparent")
        except:
            self.root.config(bg="white")

        # 加载图片（缩进从这里开始！！！）
        img = Image.open(FEIFEI_IMG).resize((260, 180))
        self.pet_img = ImageTk.PhotoImage(img)

        # 显示图片
        self.label = tk.Label(self.root, image=self.pet_img, bg="white")
        self.label.pack()

        # 气泡提示
        self.dialog = tk.Label(
            self.root, 
            bg="white", 
            fg="black",
            font=("Helvetica", 12),
            wraplength=180,
            justify="left"
        )
        self.dialog.place(x=0, y=-20)
        self.dialog.lower()

        # 鼠标拖动事件
        # 左键单击 = 打开聊天窗口
        self.label.bind("<Button-1>", self.open_chat_window)

        # 左键按住拖动 = 移动桌宠
        self.label.bind("<B1-Motion>", self.do_move)


        # 初始化问候
        self.say(self.bot.startup_message())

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
        def load_brief():
            path = filedialog.askopenfilename(
                title="Choose an assessment brief or handbook",
                filetypes=[("Documents", "*.pdf *.docx *.txt *.md")])
            if path:
                insert(f"load brief ({os.path.basename(path)})", "You")
                insert(self.bot.load_brief(path))

        tk.Button(chat, text="Send", command=send_msg).pack()
        tk.Button(chat, text="Load brief", command=load_brief).pack()

if __name__ == "__main__":
    DesktopPet()
