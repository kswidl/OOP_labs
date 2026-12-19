import tkinter as tk
import random
import sys
import subprocess
import os
import atexit


# Зберігаємо PID програми
folder = os.path.dirname(os.path.abspath(__file__))
pid_file = os.path.join(folder, "Object2.pid")

with open(pid_file, "w") as file:
    file.write(str(os.getpid()))


# Видаляємо PID-файл після завершення програми
def remove_pid_file():
    if os.path.exists(pid_file):
        os.remove(pid_file)


atexit.register(remove_pid_file)


# Отримуємо параметри від головної програми
nPoint = int(sys.argv[1])
xMin = int(sys.argv[2])
xMax = int(sys.argv[3])
yMin = int(sys.argv[4])
yMax = int(sys.argv[5])


# Створюємо точки
points = []

for i in range(nPoint):
    x = random.randint(xMin, xMax)
    y = random.randint(yMin, yMax)
    points.append((x, y))


# Створюємо вікно
root = tk.Tk()
root.title("Object2 - Точки")
root.geometry("350x400+450+150")


# Відображаємо точки
label = tk.Label(
    root,
    text="Згенеровані точки",
    font=("Arial", 14)
)
label.pack(pady=10)

text = tk.Text(root, width=35, height=15)
text.pack(padx=10, pady=10)

for x, y in points:
    text.insert(tk.END, f"{x} {y}\n")


# Копіюємо точки в системний Clipboard
clipboard_data = ""

for x, y in points:
    clipboard_data += f"{x} {y}\n"

subprocess.run(
    ["clip.exe"],
    input=clipboard_data,
    text=True
)

print("Дані скопійовано в Clipboard:")
print(clipboard_data)


root.mainloop()