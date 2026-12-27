from __future__ import annotations

import queue
import threading
import tkinter as tk
from tkinter import messagebox, ttk
from pathlib import Path

import ollama

ROOT = Path(__file__).resolve().parent
LANGUAGES = ["فارسی", "العربية", "日本語", "한국어"]
MODES = ["دوستانه", "عامیانه", "صمیمی"]
DEFAULT_MODEL = "qwen2.5:3b"

try:
    SYSTEM_PROMPT = (ROOT / "system_prompt.txt").read_text(encoding="utf-8")
except OSError:
    SYSTEM_PROMPT = "You are a helpful multilingual assistant."


class ChatApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("چت‌بات آفلاین چندزبانه")
        self.root.geometry("900x680")
        self.root.minsize(650, 500)
        self.root.configure(bg="#111827")
        self.events: queue.Queue = queue.Queue()
        self.history: list[dict[str, str]] = []
        self.busy = False
        self._style()
        self._build()
        self.root.after(80, self._poll)
        self._append("بات", "سلام! زبان و لحن را انتخاب کن و گفت‌وگو را شروع کن.")

    def _style(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox", padding=6)
        style.configure("TButton", padding=8, font=("Segoe UI", 10))

    def _build(self) -> None:
        header = tk.Frame(self.root, bg="#111827", padx=18, pady=14)
        header.pack(fill="x")
        tk.Label(header, text="چت‌بات آفلاین چندزبانه", fg="#f9fafb",
                 bg="#111827", font=("Segoe UI", 19, "bold")).pack(anchor="w")
        tk.Label(header, text="کاملاً محلی با Ollama • بدون ارسال پیام به اینترنت",
                 fg="#9ca3af", bg="#111827", font=("Segoe UI", 10)).pack(anchor="w", pady=(3, 0))

        controls = tk.Frame(self.root, bg="#1f2937", padx=14, pady=10)
        controls.pack(fill="x", padx=16, pady=(0, 10))
        self.language = tk.StringVar(value=LANGUAGES[0])
        self.mode = tk.StringVar(value=MODES[0])
        self.model = tk.StringVar(value=DEFAULT_MODEL)
        self._field(controls, "زبان", self.language, LANGUAGES, 0)
        self._field(controls, "لحن", self.mode, MODES, 1)
        tk.Label(controls, text="مدل Ollama", fg="#e5e7eb", bg="#1f2937").grid(row=0, column=4, padx=(14, 5))
        tk.Entry(controls, textvariable=self.model, width=17, bg="#374151", fg="white",
                 insertbackground="white", relief="flat").grid(row=0, column=5, ipady=6)
        ttk.Button(controls, text="گفت‌وگوی جدید", command=self.clear).grid(row=0, column=6, padx=(12, 0))

        body = tk.Frame(self.root, bg="#111827", padx=16)
        body.pack(fill="both", expand=True)
        self.transcript = tk.Text(body, wrap="word", state="disabled", bg="#1f2937",
                                  fg="#f3f4f6", insertbackground="white", relief="flat",
                                  padx=16, pady=14, font=("Segoe UI", 11), spacing3=7)
        scrollbar = ttk.Scrollbar(body, command=self.transcript.yview)
        self.transcript.configure(yscrollcommand=scrollbar.set)
        self.transcript.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.transcript.tag_configure("user", foreground="#93c5fd", font=("Segoe UI", 10, "bold"))
        self.transcript.tag_configure("bot", foreground="#6ee7b7", font=("Segoe UI", 10, "bold"))
        self.transcript.tag_configure("body", foreground="#f3f4f6")

        composer = tk.Frame(self.root, bg="#111827", padx=16, pady=12)
        composer.pack(fill="x")
        self.entry = tk.Text(composer, height=3, wrap="word", bg="#1f2937", fg="white",
                             insertbackground="white", relief="flat", padx=10, pady=8,
                             font=("Segoe UI", 11))
        self.entry.pack(side="left", fill="both", expand=True)
        self.entry.bind("<Control-Return>", self._send_event)
        self.send_button = ttk.Button(composer, text="ارسال", command=self.send)
        self.send_button.pack(side="left", padx=(10, 0), fill="y")
        self.status = tk.StringVar(value="آماده")
        tk.Label(self.root, textvariable=self.status, anchor="w", bg="#111827",
                 fg="#9ca3af", padx=18, pady=5).pack(fill="x")

    def _field(self, parent, label, variable, values, column) -> None:
        tk.Label(parent, text=label, fg="#e5e7eb", bg="#1f2937").grid(row=0, column=column * 2, padx=(0, 5))
        ttk.Combobox(parent, textvariable=variable, values=values, state="readonly",
                     width=11).grid(row=0, column=column * 2 + 1)

    def _append(self, who: str, text: str) -> None:
        self.transcript.configure(state="normal")
        self.transcript.insert("end", who + "\n", "user" if who == "تو" else "bot")
        self.transcript.insert("end", text + "\n\n", "body")
        self.transcript.configure(state="disabled")
        self.transcript.see("end")

    def clear(self) -> None:
        if self.busy:
            return
        self.history.clear()
        self.transcript.configure(state="normal")
        self.transcript.delete("1.0", "end")
        self.transcript.configure(state="disabled")
        self.status.set("گفت‌وگوی تازه آماده است")

    def _send_event(self, _event):
        self.send()
        return "break"

    def send(self) -> None:
        prompt = self.entry.get("1.0", "end").strip()
        model = self.model.get().strip()
        if self.busy or not prompt:
            return
        if not model:
            messagebox.showwarning("مدل نامشخص", "نام مدل Ollama را وارد کن.")
            return
        self.entry.delete("1.0", "end")
        self._append("تو", prompt)
        instruction = (f"پاسخ را فقط به زبان {self.language.get()} و با لحن "
                       f"{self.mode.get()} بنویس. پیام کاربر:\n{prompt}")
        self.history.append({"role": "user", "content": instruction})
        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + self.history.copy()
        self.busy = True
        self.send_button.configure(state="disabled")
        self.status.set(f"در حال پاسخ‌گویی با {model} ...")
        threading.Thread(target=self._request, args=(model, messages), daemon=True).start()

    def _request(self, model: str, messages: list[dict[str, str]]) -> None:
        try:
            stream = ollama.chat(model=model, messages=messages, stream=True,
                                 options={"temperature": 0.7, "num_predict": 700})
            answer = ""
            for part in stream:
                piece = part.get("message", {}).get("content", "")
                if piece:
                    answer += piece
                    self.events.put(("chunk", piece))
            self.events.put(("done", answer))
        except Exception as exc:
            self.events.put(("error", str(exc)))

    def _poll(self) -> None:
        try:
            while True:
                kind, value = self.events.get_nowait()
                if kind == "chunk":
                    self.transcript.configure(state="normal")
                    if not getattr(self, "_answer_open", False):
                        self.transcript.insert("end", "بات\n", "bot")
                        self._answer_open = True
                    self.transcript.insert("end", value, "body")
                    self.transcript.configure(state="disabled")
                    self.transcript.see("end")
                elif kind == "done":
                    self.history.append({"role": "assistant", "content": value})
                    self.transcript.configure(state="normal")
                    self.transcript.insert("end", "\n\n")
                    self.transcript.configure(state="disabled")
                    self._answer_open = False
                    self._finish("پاسخ دریافت شد")
                elif kind == "error":
                    self._answer_open = False
                    self._finish("ارتباط با Ollama برقرار نشد")
                    messagebox.showerror("خطای Ollama",
                        "پاسخی دریافت نشد. بررسی کن Ollama نصب و اجرا باشد و مدل دانلود شده باشد.\n\n" + value)
        except queue.Empty:
            pass
        self.root.after(80, self._poll)

    def _finish(self, status: str) -> None:
        self.busy = False
        self.send_button.configure(state="normal")
        self.status.set(status)


if __name__ == "__main__":
    window = tk.Tk()
    ChatApp(window)
    window.mainloop()
