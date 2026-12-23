import tkinter as tk
from tkinter import messagebox
import subprocess
import sys
import os
import time


# Створюємо головне вікно
root = tk.Tk()
root.title("Lab6 - Головна програма")
root.geometry("350x350+20+150")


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


# Перевіряємо, чи є процес потрібною програмою
def get_program_pid(filename, script_name):
    pid_file = os.path.join(folder, filename)

    if not os.path.exists(pid_file):
        return None

    try:
        with open(pid_file, "r") as file:
            pid = int(file.read().strip())

        command = (
            f"$p = Get-CimInstance Win32_Process "
            f"-Filter 'ProcessId = {pid}'; "
            f"if ($p) {{ $p.CommandLine }}"
        )

        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", command],
            capture_output=True,
            text=True,
            creationflags=subprocess.CREATE_NO_WINDOW
        )

        command_line = os.path.normcase(result.stdout.strip())
        expected_path = os.path.normcase(
            os.path.join(folder, script_name)
        )

        if expected_path in command_line:
            return pid

    except (ValueError, OSError, subprocess.SubprocessError):
        pass

    # Видаляємо застарілий PID-файл
    if os.path.exists(pid_file):
        os.remove(pid_file)

    return None


# Завершуємо програму за PID
def stop_by_pid(filename, script_name):
    pid = get_program_pid(filename, script_name)

    if pid is not None:
        subprocess.run(
            ["taskkill", "/PID", str(pid), "/T", "/F"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )

    pid_file = os.path.join(folder, filename)

    if os.path.exists(pid_file):
        os.remove(pid_file)


# Запускаємо програму, якщо вона ще не працює
def start_one_program(filename, script_name):
    pid = get_program_pid(filename, script_name)

    if pid is not None:
        print(script_name, "вже запущена")
        return

    script_path = os.path.join(folder, script_name)

    process = subprocess.Popen(
        [sys.executable, script_path]
    )

    processes.append(process)

    # Чекаємо створення PID-файлу
    for i in range(30):
        pid = get_program_pid(filename, script_name)

        if pid is not None:
            print(script_name, "запущена")
            return

        if process.poll() is not None:
            break

        time.sleep(0.1)

    raise RuntimeError(
        f"Не вдалося запустити {script_name}"
    )


# Закриваємо обидві дочірні програми
def stop_programs():
    stop_by_pid("Object2.pid", "Object2.py")
    stop_by_pid("Object3.pid", "Object3.py")

    for process in processes:
        if process.poll() is None:
            try:
                process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()

    processes.clear()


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
        # Передаємо нові параметри
        write_parameters(nPoint, xMin, xMax, yMin, yMax)

        # Перевіряємо та запускаємо програми
        start_one_program("Object2.pid", "Object2.py")
        start_one_program("Object3.pid", "Object3.py")

    except Exception as error:
        messagebox.showerror("Помилка запуску", str(error))


# Закриття головної програми
def close_program():
    stop_programs()

    if os.path.exists(parameters_file):
        os.remove(parameters_file)

    temp_file = parameters_file + ".tmp"

    if os.path.exists(temp_file):
        os.remove(temp_file)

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