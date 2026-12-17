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

        # 初始化问候
        self.append_text("FeiFei", "Hi! I'm FeiFei — your chaotic tiny UAL pocket pet 🐾✨")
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
