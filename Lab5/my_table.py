import tkinter as tk
from tkinter import ttk
from tkinter import messagebox


class MyTable:
    def __init__(self, parent, on_select=None, on_delete=None):
        self.parent = parent
        self.on_select = on_select
        self.on_delete = on_delete

        self.window = None
        self.tree = None

    def show(self):
        if self.window is not None and self.window.winfo_exists():
            self.window.lift()
            return

        self.window = tk.Toplevel(self.parent)
        self.window.title("Таблиця об'єктів")
        self.window.geometry("500x340")

        self.window.protocol("WM_DELETE_WINDOW", self.close)

        columns = ("number", "type", "coordinates")

        self.tree = ttk.Treeview(
            self.window,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        self.tree.heading("number", text="№")
        self.tree.heading("type", text="Тип об'єкта")
        self.tree.heading("coordinates", text="Координати")

        self.tree.column("number", width=50, anchor="center")
        self.tree.column("type", width=150, anchor="center")
        self.tree.column("coordinates", width=250, anchor="center")

        self.tree.pack(
            fill=tk.BOTH,
            expand=True,
            padx=5,
            pady=5
        )

        self.tree.bind("<<TreeviewSelect>>", self.select_row)

        delete_button = tk.Button(
            self.window,
            text="Видалити об'єкт",
            command=self.delete_row
        )
        delete_button.pack(pady=8)

        self.refresh()

    def refresh(self, objects=None):
        if self.tree is None:
            return

        for item in self.tree.get_children():
            self.tree.delete(item)

        if objects is None:
            return

        for index, obj in enumerate(objects):
            self.tree.insert(
                "",
                tk.END,
                iid=str(index),
                values=(
                    index + 1,
                    obj["type"],
                    obj["coordinates"]
                )
            )

    def select_row(self, event=None):
        if self.on_select is None:
            return

        selected = self.tree.selection()

        if selected:
            self.on_select(int(selected[0]))

    def delete_row(self):
        if self.tree is None:
            return

        selected = self.tree.selection()

        if not selected:
            messagebox.showwarning(
                "Увага",
                "Спочатку виберіть об'єкт у таблиці!",
                parent=self.window
            )
            return

        index = int(selected[0])

        if self.on_delete is not None:
            self.on_delete(index)

    def close(self):
        if self.window is not None:
            self.window.destroy()
            self.window = None
            self.tree = None