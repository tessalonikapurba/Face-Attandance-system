import tkinter as tk
from tkinter import messagebox
import subprocess
import os
import sys

# ------------------- Fungsi tombol ------------------- #
def open_register():
    if os.path.exists("register.py"):
        subprocess.Popen([sys.executable, "register.py"])  # Jalankan register.py
        root.destroy()  # Tutup main menu
    else:
        messagebox.showerror("Error", "register.py not found!")

def open_vereng():
    if os.path.exists("vereng.py"):
        subprocess.Popen([sys.executable, "vereng.py"])  # Jalankan vereng.py
        root.destroy()  # Tutup main menu
    else:
        messagebox.showerror("Error", "vereng.py not found!")

# ------------------- UI Main Menu ------------------- #
root = tk.Tk()
root.title("Main Menu")
root.geometry("300x150")

tk.Label(root, text="Main Menu", font=("Arial", 16)).pack(pady=10)

btn_register = tk.Button(root, text="Register Student", width=20, command=open_register)
btn_register.pack(pady=5)

btn_vereng = tk.Button(root, text="Attendance Application", width=20, command=open_vereng)
btn_vereng.pack(pady=5)

root.mainloop()