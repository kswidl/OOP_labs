import tkinter as tk
import os
import atexit


# Зберігаємо PID програми
folder = os.path.dirname(os.path.abspath(__file__))
pid_file = os.path.join(folder, "Object3.pid")

with open(pid_file, "w") as file:
    file.write(str(os.getpid()))


# Видаляємо PID-файл після завершення програми
def remove_pid_file():
    if os.path.exists(pid_file):
        os.remove(pid_file)


atexit.register(remove_pid_file)


# Створюємо вікно
root = tk.Tk()
root.title("Object3 - Графік")
root.geometry("700x500+820+150")


# Створюємо область для графіка
canvas = tk.Canvas(root, width=650, height=400, bg="white")
canvas.pack(padx=10, pady=10)


# Зберігаємо попередні дані
last_clipboard_data = None


# Будуємо графік
def draw_graph(points):
    canvas.delete("all")

    if not points:
        canvas.create_text(
            325, 200,
            text="Немає даних у Clipboard",
            font=("Arial", 14)
        )
        return

    # Сортуємо точки за зростанням X
    points.sort(key=lambda point: point[0])

    x_values = [point[0] for point in points]
    y_values = [point[1] for point in points]

    x_min = min(x_values)
    x_max = max(x_values)
    y_min = min(y_values)
    y_max = max(y_values)

    def get_x(x):
        if x_max == x_min:
            return 325
        return 50 + (x - x_min) * 550 / (x_max - x_min)

    def get_y(y):
        if y_max == y_min:
            return 200
        return 350 - (y - y_min) * 300 / (y_max - y_min)

    # Малюємо осі
    canvas.create_line(50, 370, 50, 20, arrow=tk.LAST)
    canvas.create_line(30, 350, 620, 350, arrow=tk.LAST)

    # Малюємо точки та підписи
    for x, y in points:
        canvas.create_oval(
            get_x(x) - 4,
            get_y(y) - 4,
            get_x(x) + 4,
            get_y(y) + 4,
            fill="blue"
        )

        canvas.create_text(
            get_x(x),
            get_y(y) - 15,
            text=f"({x}, {y})"
        )

    # З'єднуємо точки лініями
    for i in range(len(points) - 1):
        x1, y1 = points[i]
        x2, y2 = points[i + 1]

        canvas.create_line(
            get_x(x1),
            get_y(y1),
            get_x(x2),
            get_y(y2),
            fill="red",
            width=2
        )


# Перевіряємо Clipboard на наявність нових даних
def check_clipboard():
    global last_clipboard_data

    try:
        clipboard_data = root.clipboard_get()

        if clipboard_data != last_clipboard_data:
            points = []

            for line in clipboard_data.strip().split("\n"):
                if line.strip():
                    x, y = map(int, line.split())
                    points.append((x, y))

            draw_graph(points)

            last_clipboard_data = clipboard_data

    except (tk.TclError, ValueError):
        pass

    # Повторюємо перевірку через 500 мс
    root.after(500, check_clipboard)


# Запускаємо перевірку Clipboard
root.after(300, check_clipboard)


root.mainloop()