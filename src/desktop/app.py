"""Окно для статистики и предсказаний BRFSS 2011."""

import json
import os
import tkinter as tk
from queue import Empty, Queue
from threading import Thread
from tkinter import ttk

from src.desktop.client import ApiClient, ApiError

FIELDS = (
    ("age", "Возраст, лет", "52"),
    ("sex", "Пол по анкете", ("2 — женский", "1 — мужской")),
    (
        "educa",
        "Образование",
        (
            "5 — учёба после школы",
            "1 — без школы",
            "2 — 1–8 классов",
            "3 — 9–11 классов",
            "4 — окончена школа",
            "6 — окончен колледж",
        ),
    ),
    ("exerany2", "Активность на досуге", ("1 — да", "2 — нет")),
    ("physhlth", "Дней плохого физ. самочувствия", "4"),
    ("menthlth", "Дней плохого псих. самочувствия", "2"),
    ("poorhlth", "Дней ограничения активности", "1"),
    ("state", "Код территории BRFSS", "6"),
)
NUMERIC_FIELDS = {"age", "physhlth", "menthlth", "poorhlth"}
CODE_FIELDS = {"sex", "educa", "exerany2"}


class App(tk.Tk):
    def __init__(self, client):
        super().__init__()
        self.client = client
        self.results = Queue()
        self.buttons = []
        self.inputs = {}
        self.title("Анкеты BRFSS 2011")
        self.minsize(720, 535)
        self.geometry("760x560")

        layout = ttk.Frame(self, padding=16)
        layout.pack(fill="both", expand=True)
        layout.columnconfigure(0, weight=1)
        layout.rowconfigure(3, weight=1)

        form = ttk.LabelFrame(layout, text="Поля анкеты для предсказания", padding=12)
        form.grid(row=0, column=0, sticky="ew")
        form.columnconfigure((1, 3), weight=1)
        for index, (name, label, default) in enumerate(FIELDS):
            row, pair = divmod(index, 2)
            column = pair * 2
            ttk.Label(form, text=label).grid(row=row, column=column, sticky="w")
            if isinstance(default, tuple):
                widget = ttk.Combobox(form, values=default, state="readonly", width=22)
                widget.current(0)
            else:
                widget = ttk.Entry(form, width=22)
                widget.insert(0, default)
            widget.grid(row=row, column=column + 1, sticky="ew", padx=(8, 12), pady=4)
            self.inputs[name] = widget

        bar = ttk.Frame(layout, padding=(0, 12))
        bar.grid(row=1, column=0, sticky="ew")
        self.add_button(bar, "Проверить сервер", self.client.health)
        self.add_button(bar, "Топ-5 признаков", self.client.top_features)
        self.add_button(bar, "Предсказать", self.client.predict, self.form_values)

        groups = ttk.Frame(layout)
        groups.grid(row=2, column=0, sticky="ew", pady=(0, 12))
        ttk.Label(groups, text="Самооценка здоровья").pack(side="left")
        self.group = ttk.Entry(groups, width=26)
        self.group.insert(0, "Хорошее")
        self.group.pack(side="left", padx=8)
        self.add_button(
            groups, "Статистика группы", self.client.group_stats, self.group.get
        )

        result = ttk.LabelFrame(layout, text="Ответ сервиса", padding=8)
        result.grid(row=3, column=0, sticky="nsew")
        self.output = tk.Text(result, height=10, wrap="word", state="disabled", padx=5)
        scroll = ttk.Scrollbar(result, orient="vertical", command=self.output.yview)
        scroll.pack(side="right", fill="y")
        self.output.configure(yscrollcommand=scroll.set)
        self.output.pack(fill="both", expand=True)

        self.status = tk.StringVar(value="Готово")
        ttk.Label(layout, textvariable=self.status, wraplength=705).grid(
            row=4, column=0, sticky="w", pady=(8, 0)
        )
        self.poll_id = self.after(100, self.poll)

    def destroy(self):
        self.after_cancel(self.poll_id)
        super().destroy()

    def form_values(self):
        values = {name: widget.get().strip() for name, widget in self.inputs.items()}
        for name in CODE_FIELDS:
            values[name] = values[name].split(" ", maxsplit=1)[0]
        for name in NUMERIC_FIELDS:
            try:
                values[name] = int(values[name])
            except ValueError:
                # Строка передаётся серверу, чтобы он вернул ошибку поля.
                pass
        return values

    def add_button(self, parent, label, call, read=None):
        def command():
            arguments = () if read is None else (read(),)
            for button in self.buttons:
                button.configure(state="disabled")
            self.status.set("Запрос отправлен")
            Thread(target=self.run, args=(call, arguments), daemon=True).start()

        button = ttk.Button(parent, text=label, command=command)
        button.pack(side="left", padx=(0, 8))
        self.buttons.append(button)

    def run(self, call, arguments):
        try:
            self.results.put((True, call(*arguments)))
        except ApiError as error:
            self.results.put((False, str(error)))

    def poll(self):
        try:
            success, result = self.results.get_nowait()
        except Empty:
            pass
        else:
            for button in self.buttons:
                button.configure(state="normal")
            self.status.set("Ответ получен" if success else "Ошибка запроса")
            if success and isinstance(result, dict) and "prediction" in result:
                lines = [f"Предсказание: {result['prediction']}", ""]
                lines.extend(
                    f"{item['label']}: {item['probability']}"
                    for item in result["probabilities"]
                )
                lines.append(f"\nВерсия модели: {result['model_version']}")
                message = "\n".join(lines)
            else:
                message = (
                    json.dumps(result, ensure_ascii=False, indent=2)
                    if success
                    else result
                )
            self.output.configure(state="normal")
            self.output.delete("1.0", "end")
            self.output.insert("1.0", message)
            self.output.configure(state="disabled")
        self.poll_id = self.after(100, self.poll)


def main():
    client = ApiClient(os.environ.get("API_URL", "http://127.0.0.1:8000"))
    App(client).mainloop()


if __name__ == "__main__":
    main()
