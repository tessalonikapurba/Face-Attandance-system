import cv2
import os
import sqlite3
import time
import threading
import tkinter as tk
from tkinter import messagebox

# ------------------- Fungsi utama ------------------- #
def start_registration():
    student_id = entry_id.get().strip()
    name = entry_name.get().strip()
    student_class = entry_class.get().strip()

    if not student_id or not name or not student_class:
        messagebox.showerror("Error", "All fields are required!")
        return

    # Cek database
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS students (id TEXT PRIMARY KEY, name TEXT, class TEXT)")
    cursor.execute("SELECT * FROM students WHERE id=?", (student_id,))
    if cursor.fetchone():
        messagebox.showerror("Error", "ID already registered!")
        conn.close()
        return

    # Simpan ke database
    cursor.execute("INSERT INTO students VALUES (?, ?, ?)", (student_id, name, student_class))
    conn.commit()
    conn.close()

    # Buat folder untuk foto
    path = f"dataset/{name}"
    os.makedirs(path, exist_ok=True)

    # Jalankan capture di thread terpisah agar UI tidak freeze
    threading.Thread(target=capture_photos, args=(path,)).start()

# ------------------- Fungsi capture foto ------------------- #
def capture_photos(path):
    
    video = cv2.VideoCapture(0)
    if not video.isOpened():
        messagebox.showerror("Error", "Camera not detected!")
        return

    max_photos = 30
    count = 0
    time.sleep(5)
    while count < max_photos:
        ret, frame = video.read()
        if not ret:
            break

        cv2.imshow("Register Face", frame)
        count += 1
        cv2.imwrite(f"{path}/{count}.jpg", frame)

        # Update count di UI
        label_count.config(text=f"Photos Captured: {count}/{max_photos}")
        root.update_idletasks()

        time.sleep(1.2)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    video.release()
    cv2.destroyAllWindows()
    messagebox.showinfo("Done", "Registration complete!")

# ------------------- UI ------------------- #
root = tk.Tk()
root.title("Student Registration")

tk.Label(root, text="Student ID").grid(row=0, column=0, padx=10, pady=5)
tk.Label(root, text="Name").grid(row=1, column=0, padx=10, pady=5)
tk.Label(root, text="Class").grid(row=2, column=0, padx=10, pady=5)

entry_id = tk.Entry(root)
entry_name = tk.Entry(root)
entry_class = tk.Entry(root)

entry_id.grid(row=0, column=1, padx=10, pady=5)
entry_name.grid(row=1, column=1, padx=10, pady=5)
entry_class.grid(row=2, column=1, padx=10, pady=5)

btn_start = tk.Button(root, text="Start Registration", command=start_registration)
btn_start.grid(row=3, column=0, columnspan=2, pady=10)

label_count = tk.Label(root, text="Photos Captured: 0/30")
label_count.grid(row=4, column=0, columnspan=2, pady=5)

root.mainloop()