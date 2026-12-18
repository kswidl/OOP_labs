import tkinter as tk
from tkinter import messagebox, filedialog
from functools import partial
import os
import pickle

from shape import Shape
from shape_type import ShapeType
from point import Point
from line import Line
from rectangle import Rectangle
from ellipse import Ellipse
from line_with_circles import LineWithCircles
from cube import Cube
from my_table import MyTable


class ToolTip:
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tip = None

        self.widget.bind("<Enter>", self.show)
        self.widget.bind("<Leave>", self.hide)

    def show(self, event=None):
        if self.tip is not None:
            return

        x = self.widget.winfo_rootx() + 10
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 5

        self.tip = tk.Toplevel(self.widget)
        self.tip.wm_overrideredirect(True)
        self.tip.wm_geometry(f"+{x}+{y}")

        label = tk.Label(
            self.tip,
            text=self.text,
            background="#ffffe0",
            relief="solid",
            borderwidth=1,
            padx=5,
            pady=3
        )
        label.pack()

    def hide(self, event=None):
        if self.tip is not None:
            self.tip.destroy()
            self.tip = None


class MyEditor:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, root):
        if getattr(self, "_initialized", False):
            return

        self._initialized = True

        self.root = root
        self.root.geometry("800x600")

        self.current_shape = ShapeType.POINT
        self.shape_var = tk.StringVar(value=self.current_shape.name)

        self.max_shapes = 112
        self.shapes = [None] * self.max_shapes
        self.shape_count = 0

        self.selected_index = None

        self.table = MyTable(
            self.root,
            on_select=self.select_table_row,
            on_delete=self.delete_table_row
        )

        self.start_x = 0
        self.start_y = 0

        self.tooltips = []
        self.icons = []

        self.create_menu()
        self.create_toolbar()
        self.create_canvas()

        self.update_title()
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def update_title(self):
        self.root.title(
            f"Lab5 - Графічний редактор | {self.current_shape.value}"
        )

    def select_shape(self, shape_type):
        self.current_shape = shape_type
        self.shape_var.set(shape_type.name)
        self.update_title()

    def create_menu(self):
        self.menu = tk.Menu(self.root)

        file_menu = tk.Menu(self.menu, tearoff=0)

        file_menu.add_command(
            label="Зберегти",
            command=self.save_shapes
        )

        file_menu.add_command(
            label="Завантажити",
            command=self.load_shapes
        )

        file_menu.add_separator()

        file_menu.add_command(
            label="Вихід",
            command=self.close
        )

        self.menu.add_cascade(
            label="Файл",
            menu=file_menu
        )

        objects_menu = tk.Menu(self.menu, tearoff=0)

        for shape_type in ShapeType:
            objects_menu.add_radiobutton(
                label=shape_type.value,
                variable=self.shape_var,
                value=shape_type.name,
                command=partial(self.select_shape, shape_type)
            )

        self.menu.add_cascade(
            label="Об'єкти",
            menu=objects_menu
        )

        table_menu = tk.Menu(self.menu, tearoff=0)
        table_menu.add_command(
            label="Відкрити / закрити таблицю",
            command=self.toggle_table
        )

        self.menu.add_cascade(
            label="Таблиця",
            menu=table_menu
        )

        help_menu = tk.Menu(self.menu, tearoff=0)
        help_menu.add_command(
            label="Про програму",
            command=self.show_about
        )

        self.menu.add_cascade(
            label="Довідка",
            menu=help_menu
        )

        self.root.config(menu=self.menu)

    def save_shapes(self):
        file_path = filedialog.asksaveasfilename(
            title="Зберегти об'єкти",
            defaultextension=".pkl",
            filetypes=[
                ("Pickle files", "*.pkl"),
                ("All files", "*.*")
            ]
        )

        if not file_path:
            return

        try:
            objects = self.shapes[:self.shape_count]

            with open(file_path, "wb") as file:
                pickle.dump(objects, file)

            messagebox.showinfo(
                "Збереження",
                "Об'єкти успішно збережено!"
            )

        except Exception as error:
            messagebox.showerror(
                "Помилка",
                f"Не вдалося зберегти об'єкти:\n{error}"
            )

    def load_shapes(self):
        file_path = filedialog.askopenfilename(
            title="Завантажити об'єкти",
            filetypes=[
                ("Pickle files", "*.pkl"),
                ("All files", "*.*")
            ]
        )

        if not file_path:
            return

        try:
            with open(file_path, "rb") as file:
                loaded_shapes = pickle.load(file)

            if not isinstance(loaded_shapes, list):
                raise ValueError("Файл має неправильний формат!")

            if len(loaded_shapes) > self.max_shapes:
                raise ValueError(
                    "У файлі більше об'єктів, ніж дозволено програмою!"
                )

            if not all(
                isinstance(obj, Shape) for obj in loaded_shapes
            ):
                raise ValueError(
                    "Файл містить непідтримувані об'єкти!"
                )

            self.shapes = [None] * self.max_shapes

            for i, obj in enumerate(loaded_shapes):
                self.shapes[i] = obj

            self.shape_count = len(loaded_shapes)
            self.selected_index = None

            self.redraw()
            self.update_table()

            messagebox.showinfo(
                "Завантаження",
                "Об'єкти успішно завантажено!"
            )

        except Exception as error:
            messagebox.showerror(
                "Помилка",
                f"Не вдалося завантажити об'єкти:\n{error}"
            )

    def create_icon(self, shape_type):
        icons = {
            ShapeType.POINT: "point.png",
            ShapeType.LINE: "line.png",
            ShapeType.RECTANGLE: "rectangle.png",
            ShapeType.ELLIPSE: "ellipse.png",
            ShapeType.LINE_WITH_CIRCLES: "line_with_circles.png",
            ShapeType.CUBE: "cube.png"
        }

        icon_path = os.path.join(
            os.path.dirname(__file__),
            "icons",
            icons[shape_type]
        )

        return tk.PhotoImage(file=icon_path)

    def create_toolbar(self):
        self.toolbar = tk.Frame(
            self.root,
            bd=1,
            relief=tk.RAISED
        )
        self.toolbar.pack(side=tk.TOP, fill=tk.X)

        for shape_type in ShapeType:
            icon = self.create_icon(shape_type)
            self.icons.append(icon)

            button = tk.Button(
                self.toolbar,
                image=icon,
                command=partial(self.select_shape, shape_type),
                width=40,
                height=32,
                padx=0,
                pady=0,
                bd=1
            )
            button.pack(side=tk.LEFT, padx=1, pady=1)

            tooltip = ToolTip(button, shape_type.value)
            self.tooltips.append(tooltip)

    def create_canvas(self):
        self.canvas = tk.Canvas(
            self.root,
            bg="white"
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.canvas.bind("<ButtonPress-1>", self.start_drawing)
        self.canvas.bind("<B1-Motion>", self.preview_drawing)
        self.canvas.bind("<ButtonRelease-1>", self.finish_drawing)

    def start_drawing(self, event):
        self.start_x = event.x
        self.start_y = event.y

    def preview_drawing(self, event):
        self.canvas.delete("preview")

        x1 = self.start_x
        y1 = self.start_y
        x2 = event.x
        y2 = event.y

        preview_style = {
            "outline": "red",
            "width": 1,
            "dash": (2, 2),
            "tags": "preview"
        }

        if self.current_shape == ShapeType.POINT:
            self.canvas.create_oval(
                x2 - 4, y2 - 4,
                x2 + 4, y2 + 4,
                fill="red",
                outline="red",
                tags="preview"
            )

        elif self.current_shape == ShapeType.LINE:
            self.canvas.create_line(
                x1, y1, x2, y2,
                fill="red",
                width=1,
                dash=(2, 2),
                tags="preview"
            )

        elif self.current_shape == ShapeType.RECTANGLE:
            dx = abs(x2 - x1)
            dy = abs(y2 - y1)

            self.canvas.create_rectangle(
                x1 - dx, y1 - dy,
                x1 + dx, y1 + dy,
                **preview_style
            )

        elif self.current_shape == ShapeType.ELLIPSE:
            self.canvas.create_oval(
                min(x1, x2),
                min(y1, y2),
                max(x1, x2),
                max(y1, y2),
                fill="yellow",
                **preview_style
            )

        elif self.current_shape == ShapeType.LINE_WITH_CIRCLES:
            self.canvas.create_line(
                x1, y1, x2, y2,
                fill="red",
                width=1,
                dash=(2, 2),
                tags="preview"
            )

            radius = 5

            for cx, cy in [(x1, y1), (x2, y2)]:
                self.canvas.create_oval(
                    cx - radius, cy - radius,
                    cx + radius, cy + radius,
                    fill="red",
                    outline="red",
                    width=1,
                    tags="preview"
                )

        elif self.current_shape == ShapeType.CUBE:
            dx = abs(x2 - x1)
            dy = abs(y2 - y1)

            offset_x = dx * 0.4
            offset_y = dy * 0.4

            self.canvas.create_rectangle(
                x1 - dx, y1 - dy,
                x1 + dx, y1 + dy,
                **preview_style
            )

            self.canvas.create_rectangle(
                x1 - dx + offset_x,
                y1 - dy - offset_y,
                x1 + dx + offset_x,
                y1 + dy - offset_y,
                **preview_style
            )

            for sx, sy, ex, ey in [
                (
                    x1 - dx, y1 - dy,
                    x1 - dx + offset_x, y1 - dy - offset_y
                ),
                (
                    x1 + dx, y1 - dy,
                    x1 + dx + offset_x, y1 - dy - offset_y
                ),
                (
                    x1 - dx, y1 + dy,
                    x1 - dx + offset_x, y1 + dy - offset_y
                ),
                (
                    x1 + dx, y1 + dy,
                    x1 + dx + offset_x, y1 + dy - offset_y
                )
            ]:
                self.canvas.create_line(
                    sx, sy, ex, ey,
                    fill="red",
                    width=1,
                    dash=(2, 2),
                    tags="preview"
                )

    def finish_drawing(self, event):
        self.canvas.delete("preview")

        if self.shape_count >= self.max_shapes:
            messagebox.showwarning(
                "Увага",
                "Досягнуто максимальної кількості об'єктів!"
            )
            return

        x1 = self.start_x
        y1 = self.start_y
        x2 = event.x
        y2 = event.y

        if self.current_shape == ShapeType.POINT:
            obj = Point(x2, y2)

        elif self.current_shape == ShapeType.LINE:
            obj = Line(x1, y1, x2, y2)

        elif self.current_shape == ShapeType.RECTANGLE:
            obj = Rectangle(x1, y1, x2, y2)

        elif self.current_shape == ShapeType.ELLIPSE:
            obj = Ellipse(x1, y1, x2, y2)

        elif self.current_shape == ShapeType.LINE_WITH_CIRCLES:
            obj = LineWithCircles(x1, y1, x2, y2)

        elif self.current_shape == ShapeType.CUBE:
            obj = Cube(x1, y1, x2, y2)

        else:
            return

        self.shapes[self.shape_count] = obj
        self.shape_count += 1

        self.redraw()
        self.update_table()

    def toggle_table(self):
        if self.table.window is not None and self.table.window.winfo_exists():
            self.table.close()
        else:
            self.table.show()
            self.update_table()

    def update_table(self):
        objects = []

        for i in range(self.shape_count):
            obj = self.shapes[i]
            coords = obj.get_coords()

            objects.append({
                "type": obj.__class__.__name__,
                "coordinates": str(coords)
            })

        self.table.refresh(objects)

    def select_table_row(self, index):
        self.selected_index = index
        self.redraw()

    def delete_table_row(self, index):
        if index < 0 or index >= self.shape_count:
            return

        for i in range(index, self.shape_count - 1):
            self.shapes[i] = self.shapes[i + 1]

        self.shape_count -= 1
        self.shapes[self.shape_count] = None

        self.selected_index = None

        self.redraw()
        self.update_table()

    def redraw(self):
        self.canvas.delete("all")

        for i in range(self.shape_count):
            obj = self.shapes[i]

            old_items = set(self.canvas.find_all())

            obj.show(self.canvas)

            new_items = [
                item for item in self.canvas.find_all()
                if item not in old_items
            ]

            if i == self.selected_index and new_items:
                boxes = [
                    self.canvas.bbox(item)
                    for item in new_items
                    if self.canvas.bbox(item) is not None
                ]

                if boxes:
                    x1 = min(box[0] for box in boxes) - 5
                    y1 = min(box[1] for box in boxes) - 5
                    x2 = max(box[2] for box in boxes) + 5
                    y2 = max(box[3] for box in boxes) + 5

                    self.canvas.create_rectangle(
                        x1, y1, x2, y2,
                        outline="blue",
                        width=2,
                        dash=(4, 2),
                        tags="selection"
                    )

    def show_about(self):
        messagebox.showinfo(
            "Про програму",
            "Графічний редактор Lab5"
        )

    def close(self):
        self.table.close()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = MyEditor(root)
    root.mainloop()
    del app