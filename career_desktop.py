"""CareerEngine desktop control panel. No paid API or local model required."""
import os
from pathlib import Path
import queue
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox

from desktop_runtime import load_credentials, save_credentials, validate_credentials, run_search

ROOT = Path(__file__).resolve().parent
PRIVATE = ROOT / "private"


class CareerDesktop:
    def __init__(self, window):
        self.window = window
        self.process = None
        self.events = queue.Queue()
        self.searching = False
        self.credentials = None
        self.status = tk.StringVar(value="Остановлен")
        self.search_status = tk.StringVar(value="Поиск не запущен")
        self.token = tk.StringVar()
        self.owner = tk.StringVar()
        self.remember = tk.BooleanVar(value=os.name == "nt")
        window.title("CareerEngine")
        window.geometry("580x440")
        window.minsize(520, 400)
        window.protocol("WM_DELETE_WINDOW", self.close)
        panel = ttk.Frame(window, padding=18)
        panel.pack(fill="both", expand=True)
        ttk.Label(panel, text="CareerEngine", font=("Segoe UI", 21, "bold")).pack(anchor="w")
        ttk.Label(panel, text="Локальный режим · без платного API").pack(anchor="w", pady=(1, 13))
        telegram = ttk.LabelFrame(panel, text="Telegram", padding=10)
        telegram.pack(fill="x")
        ttk.Label(telegram, textvariable=self.status).pack(anchor="w")
        fields = ttk.Frame(telegram)
        fields.pack(fill="x", pady=6)
        fields.columnconfigure(1, weight=1)
        ttk.Label(fields, text="Токен бота").grid(row=0, column=0, sticky="w")
        ttk.Entry(fields, textvariable=self.token, show="*").grid(row=0, column=1, sticky="ew", padx=8)
        ttk.Label(fields, text="Owner ID").grid(row=1, column=0, sticky="w")
        ttk.Entry(fields, textvariable=self.owner).grid(row=1, column=1, sticky="ew", padx=8, pady=4)
        if os.name == "nt":
            ttk.Checkbutton(telegram, text="Запомнить токен для моего профиля Windows",
                            variable=self.remember).pack(anchor="w")
        buttons = ttk.Frame(telegram)
        buttons.pack(fill="x", pady=(7, 0))
        self.start_button = ttk.Button(buttons, text="Запустить", command=self.start)
        self.start_button.pack(side="left")
        self.stop_button = ttk.Button(buttons, text="Остановить", command=self.stop, state="disabled")
        self.stop_button.pack(side="left", padx=7)
        search = ttk.LabelFrame(panel, text="Вакансии", padding=10)
        search.pack(fill="x", pady=12)
        ttk.Label(search, textvariable=self.search_status, wraplength=480).pack(anchor="w")
        actions = ttk.Frame(search)
        actions.pack(fill="x", pady=(8, 0))
        self.search_button = ttk.Button(actions, text="Найти вакансии", command=lambda: self.search(False))
        self.search_button.pack(side="left")
        self.draft_button = ttk.Button(actions, text="Подготовить черновики", command=lambda: self.search(True))
        self.draft_button.pack(side="left", padx=7)
        ttk.Button(actions, text="Открыть папку", command=self.open_private).pack(side="left")
        ttk.Label(panel, text="Пока окно открыто, бот может принимать решения по задачам.\n"
                  "Черновики не отправляются работодателям автоматически.",
                  wraplength=500).pack(anchor="w")
        self.window.after(250, self.tick)
        try:
            self.credentials = load_credentials(PRIVATE)
        except (RuntimeError, ValueError, OSError, KeyError):
            self.status.set("Не удалось прочитать сохранённый токен. Введи его заново.")
        if self.credentials:
            self.owner.set(self.credentials[1])
            self.window.after(0, self.start)

    def start(self):
        if self.process is not None and self.process.poll() is None:
            return
        try:
            token = self.token.get().strip() or (self.credentials or ("", ""))[0]
            token, owner = validate_credentials(token, self.owner.get())
            if self.remember.get():
                if self.credentials != (token, owner) or not (PRIVATE / "telegram.credentials.json").exists():
                    save_credentials(PRIVATE, token, owner)
            elif (PRIVATE / "telegram.credentials.json").exists():
                (PRIVATE / "telegram.credentials.json").unlink()
            self.credentials = token, owner
            self.token.set("")
            env = dict(os.environ, CAREERENGINE_TELEGRAM_TOKEN=token,
                       CAREERENGINE_TELEGRAM_OWNER=owner, PYTHONUNBUFFERED="1",
                       PYTHONIOENCODING="utf-8")
            python = Path(sys.executable)
            if python.name.lower() == "pythonw.exe" and python.with_name("python.exe").is_file():
                python = python.with_name("python.exe")
            process = subprocess.Popen(
                [str(python), "-u", str(ROOT / "run_telegram.py"), "--db", str(PRIVATE / "career.db")],
                cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, encoding="utf-8", errors="replace",
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        except (ValueError, RuntimeError, OSError) as exc:
            self.status.set("Не удалось запустить Telegram")
            messagebox.showerror("CareerEngine", str(exc) if isinstance(exc, (ValueError, RuntimeError)) else
                                 "Не удалось запустить процесс.")
            return
        self.process = process
        self.status.set("Подключение к Telegram…")
        self.start_button.configure(state="disabled")
        self.stop_button.configure(state="normal")
        threading.Thread(target=self.read_worker, args=(process,), daemon=True).start()

    def read_worker(self, process):
        with process.stdout as stream:
            for line in stream:
                # Do not expose arbitrary subprocess output, credentials or message content.
                line = line.strip()
                if line in {"Telegram connected", "Telegram unavailable; retrying",
                            "Telegram worker already running for this database"}:
                    self.events.put(("worker", process, line))
        self.events.put(("exit", process, process.wait()))

    def stop(self):
        process = self.process
        self.process = None
        if process and process.poll() is None:
            try:
                process.terminate()
                process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
            except ProcessLookupError:
                pass
        self.status.set("Остановлен")
        self.start_button.configure(state="normal")
        self.stop_button.configure(state="disabled")

    def search(self, private_mode):
        if self.searching:
            return
        self.searching = True
        self.search_status.set("Поиск и обработка…")
        self.search_button.configure(state="disabled")
        self.draft_button.configure(state="disabled")
        def work():
            try:
                self.events.put(("search", *run_search(ROOT, private_mode)))
            except FileNotFoundError as exc:
                self.events.put(("search_error", "Не найдены необходимые файлы: " + str(exc)))
            except Exception:
                self.events.put(("search_error", "Ошибка поиска. Проверь конфигурацию и интернет."))
        threading.Thread(target=work, daemon=True).start()

    def tick(self):
        while True:
            try:
                item = self.events.get_nowait()
            except queue.Empty:
                break
            kind, *data = item
            if kind in {"worker", "exit"} and data[0] is not self.process:
                continue
            if kind == "worker":
                self.status.set({
                    "Telegram connected": "Telegram подключён",
                    "Telegram unavailable; retrying": "Telegram недоступен. Повторяем подключение…",
                    "Telegram worker already running for this database": "Бот уже запущен в другом процессе",
                }[data[1]])
            elif kind == "exit":
                self.process = None
                if self.status.get() != "Бот уже запущен в другом процессе":
                    self.status.set("Воркер завершился (код " + str(data[1]) + ")")
                self.start_button.configure(state="normal")
                self.stop_button.configure(state="disabled")
            elif kind.startswith("search"):
                self.searching = False
                self.search_button.configure(state="normal")
                self.draft_button.configure(state="normal")
                if kind == "search":
                    count, errors, path = data
                    self.search_status.set(f"Вакансий: {count} · ошибок источников: {errors}\n"
                                           f"Результат: private/{path.name}")
                else:
                    self.search_status.set(data[0])
        self.window.after(250, self.tick)

    def open_private(self):
        PRIVATE.mkdir(exist_ok=True)
        if os.name == "nt":
            os.startfile(PRIVATE)
        else:
            messagebox.showinfo("CareerEngine", str(PRIVATE))

    def close(self):
        self.stop()
        self.window.destroy()


if __name__ == "__main__":
    window = tk.Tk()
    CareerDesktop(window)
    window.mainloop()
