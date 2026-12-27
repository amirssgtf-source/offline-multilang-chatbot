# -*- coding: utf-8 -*-
"""رابط گرافیکی چت‌بات چندزبانه مستقل؛ بدون اینترنت و کتابخانه جانبی."""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from chat import RESPONSES, get_response

BG = "#101827"
PANEL = "#182438"
CARD = "#22324a"
ACCENT = "#36c7a0"
TEXT = "#edf3fb"
MUTED = "#9aabc1"
USER_BUBBLE = "#245b72"
BOT_BUBBLE = "#26364d"


class ChatApp:
    def __init__(self, root):
        self.root = root
        self.root.title("چت‌بات چندزبانه")
        self.root.geometry("900x680")
        self.root.minsize(650, 500)
        self.root.configure(bg=BG)

        self.language = tk.StringVar(value="فارسی")
        self.mode = tk.StringVar(value="دوستانه")
        self._style()
        self._layout()
        self._welcome()

    def _style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox", fieldbackground=CARD, background=CARD,
                        foreground=TEXT, arrowcolor=TEXT, padding=7)
        style.map("TCombobox", fieldbackground=[("readonly", CARD)],
                  foreground=[("readonly", TEXT)])
        style.configure("Accent.TButton", background=ACCENT, foreground="#071a19",
                        padding=(16, 9), font=("Segoe UI", 10, "bold"), borderwidth=0)
        style.map("Accent.TButton", background=[("active", "#5bdab8")])
        style.configure("Dark.TButton", background=CARD, foreground=TEXT,
                        padding=(12, 8), borderwidth=0)

    def _layout(self):
        header = tk.Frame(self.root, bg=PANEL, padx=22, pady=16)
        header.pack(fill="x")
        title = tk.Label(header, text="چت‌بات چندزبانه", bg=PANEL, fg=TEXT,
                         font=("Segoe UI", 19, "bold"), anchor="e")
        title.pack(side="right")
        subtitle = tk.Label(header, text="آفلاین • فارسی، عربی، ژاپنی و کره‌ای",
                            bg=PANEL, fg=MUTED, font=("Segoe UI", 9))
        subtitle.pack(side="left", padx=8)

        settings = tk.Frame(self.root, bg=BG, padx=18, pady=12)
        settings.pack(fill="x")
        tk.Label(settings, text="زبان", bg=BG, fg=MUTED,
                 font=("Segoe UI", 10)).pack(side="right", padx=(8, 4))
        self.lang_box = ttk.Combobox(settings, textvariable=self.language,
                                     values=list(RESPONSES.keys()), state="readonly",
                                     width=12, justify="right")
        self.lang_box.pack(side="right", padx=4)
        self.lang_box.bind("<<ComboboxSelected>>", self._settings_changed)
        tk.Label(settings, text="لحن", bg=BG, fg=MUTED,
                 font=("Segoe UI", 10)).pack(side="right", padx=(18, 4))
        self.mode_box = ttk.Combobox(settings, textvariable=self.mode,
                                     values=["دوستانه", "عامیانه", "صمیمی"],
                                     state="readonly", width=12, justify="right")
        self.mode_box.pack(side="right", padx=4)
        self.mode_box.bind("<<ComboboxSelected>>", self._settings_changed)
        ttk.Button(settings, text="پاک‌کردن گفتگو", style="Dark.TButton",
                   command=self._clear).pack(side="left")

        chat_frame = tk.Frame(self.root, bg=PANEL, padx=12, pady=12)
        chat_frame.pack(fill="both", expand=True, padx=18, pady=(0, 12))
        self.chat = tk.Text(chat_frame, bg=PANEL, fg=TEXT, insertbackground=TEXT,
                            wrap="word", state="disabled", relief="flat",
                            padx=12, pady=12, font=("Segoe UI", 11),
                            spacing1=5, spacing3=10)
        scrollbar = ttk.Scrollbar(chat_frame, command=self.chat.yview)
        self.chat.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.chat.pack(side="left", fill="both", expand=True)
        self.chat.tag_configure("user", foreground="#8bdcff", justify="right",
                                rmargin=10, lmargin1=90, lmargin2=90,
                                font=("Segoe UI", 10, "bold"))
        self.chat.tag_configure("bot", foreground="#7de0bd", justify="right",
                                rmargin=10, lmargin1=90, lmargin2=90,
                                font=("Segoe UI", 10, "bold"))
        self.chat.tag_configure("body", foreground=TEXT, justify="right",
                                rmargin=10, lmargin1=20, lmargin2=20)
        self.chat.tag_configure("system", foreground=MUTED, justify="center",
                                font=("Segoe UI", 9))

        composer = tk.Frame(self.root, bg=BG, padx=18, pady=(0, 18))
        composer.pack(fill="x")
        self.entry = tk.Entry(composer, bg=CARD, fg=TEXT, insertbackground=TEXT,
                              relief="flat", font=("Segoe UI", 11), justify="right")
        self.entry.pack(side="right", fill="x", expand=True, ipady=12, padx=(10, 0))
        self.entry.bind("<Return>", self._send_event)
        ttk.Button(composer, text="ارسال", style="Accent.TButton",
                   command=self._send).pack(side="left")
        self.entry.focus_set()

        footer = tk.Label(self.root,
                          text="این نسخه پاسخ‌ها را از بانک داخلی انتخاب می‌کند؛ مدل زبانی هوش مصنوعی ندارد.",
                          bg=BG, fg=MUTED, font=("Segoe UI", 8))
        footer.pack(side="bottom", pady=(0, 8))

    def _append(self, label, message, tag):
        self.chat.configure(state="normal")
        stamp = datetime.now().strftime("%H:%M")
        self.chat.insert("end", f"{label}  •  {stamp}\n", tag)
        self.chat.insert("end", message + "\n\n", "body")
        self.chat.configure(state="disabled")
        self.chat.see("end")

    def _welcome(self):
        self._append("راهنما", "سلام! پیام خودت را بنویس. زبان و لحن را از بالای صفحه تغییر بده.",
                     "system")

    def _settings_changed(self, _event=None):
        self._append("سیستم", f"زبان: {self.language.get()} | لحن: {self.mode.get()}",
                     "system")

    def _send_event(self, _event):
        self._send()
        return "break"

    def _send(self):
        message = self.entry.get().strip()
        if not message:
            return
        if message.lower() in ("خروج", "exit", "quit"):
            self.root.destroy()
            return
        self.entry.delete(0, "end")
        self._append("شما", message, "user")
        answer = get_response(self.language.get(), self.mode.get(), message)
        self._append("بات", answer, "bot")

    def _clear(self):
        self.chat.configure(state="normal")
        self.chat.delete("1.0", "end")
        self.chat.configure(state="disabled")
        self._welcome()


def main():
    root = tk.Tk()
    ChatApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
