import tkinter as tk
from tkinter import messagebox
import subprocess
import sys
import os


# Створюємо головне вікно
root = tk.Tk()
root.title("Lab6 - Головна програма")
root.geometry("350x350")


# Поля для введення параметрів
tk.Label(root, text="Кількість точок:").pack(pady=5)
nPoint_entry = tk.Entry(root)
nPoint_entry.insert(0, "10")
nPoint_entry.pack()

tk.Label(root, text="Мінімальне значення X:").pack(pady=5)
xMin_entry = tk.Entry(root)
xMin_entry.insert(0, "0")
xMin_entry.pack()

tk.Label(root, text="Максимальне значення X:").pack(pady=5)
xMax_entry = tk.Entry(root)
xMax_entry.insert(0, "100")
xMax_entry.pack()

tk.Label(root, text="Мінімальне значення Y:").pack(pady=5)
yMin_entry = tk.Entry(root)
yMin_entry.insert(0, "0")
yMin_entry.pack()

tk.Label(root, text="Максимальне значення Y:").pack(pady=5)
yMax_entry = tk.Entry(root)
yMax_entry.insert(0, "100")
yMax_entry.pack()


# Зберігаємо запущені програми
processes = []

folder = os.path.dirname(os.path.abspath(__file__))
parameters_file = os.path.join(folder, "parameters.txt")

# Номер оновлення параметрів
request_id = 0


# Записуємо нові параметри у файл
def write_parameters(nPoint, xMin, xMax, yMin, yMax):
    global request_id

    request_id += 1

    temp_file = parameters_file + ".tmp"

    with open(temp_file, "w", encoding="utf-8") as file:
        file.write(
            f"{request_id} {nPoint} {xMin} {xMax} {yMin} {yMax}"
        )

    os.replace(temp_file, parameters_file)


# Завершуємо програму за PID-файлом
def stop_by_pid(filename):
    pid_file = os.path.join(folder, filename)

    if os.path.exists(pid_file):
        try:
            with open(pid_file, "r") as file:
                pid = int(file.read().strip())

            subprocess.run(
                ["taskkill", "/PID", str(pid), "/T", "/F"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )

        except (ValueError, OSError):
            pass

        finally:
            if os.path.exists(pid_file):
                os.remove(pid_file)


# Закриваємо програми
def stop_programs():
    for process in processes:
        if process.poll() is None:
            process.terminate()

    for process in processes:
        if process.poll() is None:
            try:
                process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()

    processes.clear()

    # Закриваємо також програми, запущені окремо
    stop_by_pid("Object2.pid")
    stop_by_pid("Object3.pid")


# Запуск або оновлення програм
def start_programs():
    try:
        nPoint = int(nPoint_entry.get())
        xMin = int(xMin_entry.get())
        xMax = int(xMax_entry.get())
        yMin = int(yMin_entry.get())
        yMax = int(yMax_entry.get())

        if nPoint <= 0:
            raise ValueError(
                "Кількість точок повинна бути більшою за 0"
            )

        if xMin > xMax or yMin > yMax:
            raise ValueError(
                "Мінімальне значення не може бути більшим за максимальне"
            )

    except ValueError as error:
        messagebox.showerror("Помилка", str(error))
        return

    try:
        # Записуємо нові параметри
        write_parameters(nPoint, xMin, xMax, yMin, yMax)

        # Перевіряємо, чи працюють обидві програми
        if len(processes) == 2 and all(
            process.poll() is None for process in processes
        ):
            return

        # Якщо одна з програм не працює,
        # закриваємо попередні екземпляри
        if processes:
            stop_programs()
        else:
            stop_by_pid("Object2.pid")
            stop_by_pid("Object3.pid")

        object2_path = os.path.join(folder, "Object2.py")
        object3_path = os.path.join(folder, "Object3.py")

        # Запускаємо Object2
        object2 = subprocess.Popen(
            [sys.executable, object2_path]
        )

        processes.append(object2)

        # Запускаємо Object3
        object3 = subprocess.Popen(
            [sys.executable, object3_path]
        )

        processes.append(object3)

    except Exception as error:
        stop_programs()
        messagebox.showerror("Помилка запуску", str(error))


# Закриття програм
def close_program():
    stop_programs()

    if os.path.exists(parameters_file):
        os.remove(parameters_file)

    root.destroy()


# Кнопка запуску
start_button = tk.Button(
    root,
    text="Запустити програми",
    command=start_programs
)
start_button.pack(pady=20)


# Обробка закриття головного вікна
root.protocol("WM_DELETE_WINDOW", close_program)

root.mainloop()