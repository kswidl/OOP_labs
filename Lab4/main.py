import tkinter as tk
from tkinter import messagebox
from functools import partial
import math

from shape_type import ShapeType
from point import Point
from line import Line
from rectangle import Rectangle
from ellipse import Ellipse
from line_with_circles import LineWithCircles
from cube import Cube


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
    def __init__(self, root):
        self.root = root
        self.root.geometry("800x600")

        self.current_shape = ShapeType.POINT
        self.shape_var = tk.StringVar(value=self.current_shape.name)

        self.max_shapes = 112
        self.shapes = [None] * self.max_shapes
        self.shape_count = 0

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
            f"Lab4 - Графічний редактор | {self.current_shape.value}"
        )

    def select_shape(self, shape_type):
        self.current_shape = shape_type
        self.shape_var.set(shape_type.name)
        self.update_title()

    def create_menu(self):
        self.menu = tk.Menu(self.root)

        file_menu = tk.Menu(self.menu, tearoff=0)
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

    def create_icon(self, shape_type):
        image = tk.PhotoImage(width=40, height=32)

        def pixel(x, y):
            if 0 <= x < 40 and 0 <= y < 32:
                image.put("black", (int(x), int(y)))

        def draw_line(x1, y1, x2, y2):
            x1, y1 = int(x1), int(y1)
            x2, y2 = int(x2), int(y2)

            dx = abs(x2 - x1)
            dy = abs(y2 - y1)

            sx = 1 if x1 < x2 else -1
            sy = 1 if y1 < y2 else -1

            error = dx - dy

            while True:
                pixel(x1, y1)

                if x1 == x2 and y1 == y2:
                    break

                error2 = 2 * error

                if error2 > -dy:
                    error -= dy
                    x1 += sx

                if error2 < dx:
                    error += dx
                    y1 += sy

        def draw_circle(cx, cy, radius, filled=False):
            for x in range(-radius, radius + 1):
                for y in range(-radius, radius + 1):
                    distance = x * x + y * y

                    if filled and distance <= radius * radius:
                        pixel(cx + x, cy + y)
                    elif not filled and abs(distance - radius * radius) <= radius:
                        pixel(cx + x, cy + y)

        def draw_rectangle(x1, y1, x2, y2):
            draw_line(x1, y1, x2, y1)
            draw_line(x2, y1, x2, y2)
            draw_line(x2, y2, x1, y2)
            draw_line(x1, y2, x1, y1)

        def draw_ellipse(cx, cy, rx, ry):
            for x in range(-rx, rx + 1):
                value = 1 - (x * x) / (rx * rx)
                if value >= 0:
                    y = int(ry * math.sqrt(value))
                    pixel(cx + x, cy + y)
                    pixel(cx + x, cy - y)

            for y in range(-ry, ry + 1):
                value = 1 - (y * y) / (ry * ry)
                if value >= 0:
                    x = int(rx * math.sqrt(value))
                    pixel(cx + x, cy + y)
                    pixel(cx - x, cy + y)

        if shape_type == ShapeType.POINT:
            draw_circle(20, 16, 4, filled=True)

        elif shape_type == ShapeType.LINE:
            draw_line(6, 25, 34, 7)

        elif shape_type == ShapeType.RECTANGLE:
            draw_rectangle(7, 6, 33, 26)

        elif shape_type == ShapeType.ELLIPSE:
            draw_ellipse(20, 16, 14, 9)

        elif shape_type == ShapeType.LINE_WITH_CIRCLES:
            draw_line(8, 16, 32, 16)
            draw_circle(8, 16, 5)
            draw_circle(32, 16, 5)

        elif shape_type == ShapeType.CUBE:
            draw_rectangle(5, 11, 25, 29)
            draw_rectangle(14, 4, 34, 22)

            draw_line(5, 11, 14, 4)
            draw_line(25, 11, 34, 4)
            draw_line(5, 29, 14, 22)
            draw_line(25, 29, 34, 22)

        return image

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

    def redraw(self):
        self.canvas.delete("all")

        for i in range(self.shape_count):
            self.shapes[i].show(self.canvas)

    def show_about(self):
        messagebox.showinfo(
            "Про програму",
            "Графічний редактор Lab4"
        )

    def close(self):
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = MyEditor(root)
    root.mainloop()
    del app