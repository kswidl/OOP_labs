import tkinter as tk
import random
import subprocess
import os
import atexit


# Зберігаємо PID програми
folder = os.path.dirname(os.path.abspath(__file__))
pid_file = os.path.join(folder, "Object2.pid")
parameters_file = os.path.join(folder, "parameters.txt")

my_pid = os.getpid()

with open(pid_file, "w") as file:
    file.write(str(my_pid))


# Видаляємо PID-файл після завершення програми
def remove_pid_file():
    if os.path.exists(pid_file):
        try:
            with open(pid_file, "r") as file:
                saved_pid = int(file.read().strip())

            if saved_pid == my_pid:
                os.remove(pid_file)

        except (ValueError, OSError):
            pass


atexit.register(remove_pid_file)


# Створюємо вікно
root = tk.Tk()
root.title("Object2 - Точки")
root.geometry("350x400+390+150")


# Відображаємо точки
label = tk.Label(
    root,
    text="Згенеровані точки",
    font=("Arial", 14)
)
label.pack(pady=10)

text = tk.Text(root, width=35, height=15)
text.pack(padx=10, pady=10)


# Зберігаємо номер останнього оновлення
last_request_id = None


# Генеруємо та відображаємо нові точки
def generate_points(nPoint, xMin, xMax, yMin, yMax):
    points = []

    for i in range(nPoint):
        x = random.randint(xMin, xMax)
        y = random.randint(yMin, yMax)
        points.append((x, y))

    # Оновлюємо текстове поле
    text.delete("1.0", tk.END)

    clipboard_data = ""

    for x, y in points:
        text.insert(tk.END, f"{x} {y}\n")
        clipboard_data += f"{x} {y}\n"

    # Копіюємо нові координати
    subprocess.run(
        ["clip.exe"],
        input=clipboard_data,
        text=True,
        check=True
    )

    print("Дані оновлено в Clipboard:")
    print(clipboard_data)


# Перевіряємо наявність нових параметрів
def check_parameters():
    global last_request_id

    try:
        with open(parameters_file, "r", encoding="utf-8") as file:
            data = file.read().strip()

        values = list(map(int, data.split()))

        if len(values) != 6:
            raise ValueError("Неправильний формат параметрів")

        request_id, nPoint, xMin, xMax, yMin, yMax = values

        if request_id != last_request_id:
            if nPoint <= 0 or xMin > xMax or yMin > yMax:
                raise ValueError("Некоректні параметри")

            generate_points(nPoint, xMin, xMax, yMin, yMax)

            last_request_id = request_id

    except FileNotFoundError:
        pass

    except (ValueError, OSError, subprocess.SubprocessError) as error:
        print("Помилка оновлення:", error)

    # Повторюємо перевірку через 500 мс
    root.after(500, check_parameters)


# Запускаємо перевірку параметрів
root.after(100, check_parameters)

root.mainloop()