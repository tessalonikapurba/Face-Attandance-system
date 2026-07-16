import tkinter as tk
from tkinter import ttk
import cv2
from PIL import Image, ImageTk
import sqlite3
from datetime import datetime
from deepface import DeepFace
import os
import json
import threading

# ======================
# CONFIG
# ======================
THRESHOLD = 0.5
dataset_path = "dataset"
scan_interval = 15
cooldown_seconds = 3

# ======================
# WINDOW
# ======================
root = tk.Tk()
root.title("Face Attendance System")
root.geometry("1200x650")
root.configure(bg="#121212")

# ======================
# VARIABLES
# ======================
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

checkcount = 0
checkname = "Unknown"
minimal_checkcount = 10
minimal_confidence = 80
cap = None
running = False
frame_count = 0
last_recognition_time = None
last_name = "Unknown"
last_confidence = 0
is_recognizing = False  # Prevent multi-thread spamming

# ======================
# DATABASE
# ======================
def mark_attendance(name):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM students WHERE name LIKE ?",
        (f"%{name}%",)
    )
    student = cursor.fetchone()

    if not student:
        conn.close()
        return False

    student_id, name, student_class = student
    now = datetime.now()
    date = now.strftime("%d-%m-%Y")
    time_now = now.strftime("%H:%M:%S")

    cursor.execute(
        "SELECT * FROM attendance WHERE id=? AND date=?",
        (student_id, date)
    )
    already_marked = cursor.fetchone()

    if already_marked:
        conn.close()
        return False

    status = "PRESENT"

    cursor.execute(
        "INSERT INTO attendance VALUES (?, ?, ?, ?, ?, ?)",
        (student_id, name, student_class, date, time_now, status)
    )

    conn.commit()
    conn.close()

    save_attendance_json({
        "id": student_id,
        "name": name,
        "class": student_class,
        "date": date,
        "time": time_now,
        "status": status
    })

    return True

def save_attendance_json(record):
    folder = "attendance"
    os.makedirs(folder, exist_ok=True)
    file_path = os.path.join(folder, f"{record['date']}.json")

    if os.path.exists(file_path):
        with open(file_path, "r") as f:
            data = json.load(f)
    else:
        data = []

    data.append(record)
    with open(file_path, "w") as f:
        json.dump(data, f, indent=4)

def load_today_attendance():
    attendance_listbox.delete(0, tk.END)
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    today = datetime.now().strftime("%d-%m-%Y")
    cursor.execute(
        "SELECT name, status FROM attendance WHERE date=?",
        (today,)
    )

    records = cursor.fetchall()
    conn.close()

    for i, (name, status) in enumerate(records, start=1):
        attendance_listbox.insert(
            tk.END,
            f"{i}. {name} - {status}"
        )

    total_label.config(text=f"Total Present: {len(records)}")

# ======================
# RECOGNITION (THREAD)
# ======================
def recognize_face(frame):
    global last_name, last_confidence
    global last_recognition_time, is_recognizing
    global checkcount, minimal_checkcount
    global minimal_confidence
    global checkname

    try:
        result = DeepFace.find(
            img_path=frame,
            db_path=dataset_path,
            model_name="ArcFace",
            enforce_detection=True
        )

        if len(result[0]) > 0:
            best_match = result[0].iloc[0]
            distance = best_match["distance"]

            if distance < THRESHOLD:
                identity = best_match["identity"]
                name = identity.split(os.sep)[1]
                confidence = round((1 - distance) * 100, 2)

                last_name = name
                last_confidence = confidence

                if last_name == "Unknown":
                    checkcount = 0
                    checkname = "Unknown"

                elif checkname == last_name:
                    if confidence > minimal_confidence:
                        checkcount += 1
                        if checkcount > minimal_checkcount:
                            checkcount = minimal_checkcount
                            success = mark_attendance(name)
                            if success:
                                last_recognition_time = datetime.now()
                                load_today_attendance()
                    else:
                        checkcount = 0
                else:
                    checkname = last_name
                    checkcount = 0
            else:
                # Distance too high → Unknown
                last_name = "Unknown"
                last_confidence = 0
                checkcount = 0
                checkname = "Unknown"
        else:
            # No face match
            last_name = "Unknown"
            last_confidence = 0
            checkcount = 0
            checkname = "Unknown"

    except Exception as e:
        print("Recognition Error:", e)
        last_name = "Unknown"
        last_confidence = 0
        checkcount = 0
        checkname = "Unknown"

    is_recognizing = False

# ======================
# GUI LAYOUT
# ======================
left_frame = tk.Frame(root, bg="#121212")
left_frame.pack(side="left", padx=20, pady=20)

camera_label = tk.Label(left_frame, bg="black")
camera_label.pack()

right_frame = tk.Frame(root, bg="#1e1e1e")
right_frame.pack(side="right", fill="both", expand=True, padx=20, pady=20)

title = tk.Label(right_frame, text="Today's Attendance",
                 font=("Arial", 20, "bold"),
                 fg="white", bg="#1e1e1e")
title.pack(pady=10)

attendance_listbox = tk.Listbox(right_frame,
                                 font=("Arial", 14),
                                 width=40,
                                 height=15,
                                 bg="#2b2b2b",
                                 fg="white")
attendance_listbox.pack(pady=10)

total_label = tk.Label(right_frame,
                       text="Total Present: 0",
                       font=("Arial", 14),
                       fg="lightgreen",
                       bg="#1e1e1e")
total_label.pack(pady=5)

last_detected_label = tk.Label(right_frame,
                               text="Last Detected: -",
                               font=("Arial", 14),
                               fg="cyan",
                               bg="#1e1e1e")
last_detected_label.pack(pady=5)

status_label = tk.Label(right_frame,
                        text="Status: 0/20",
                        font=("Arial", 14),
                        fg="yellow",
                        bg="#1e1e1e")
status_label.pack(pady=5)

# ======================
# CAMERA LOOP
# ======================
def start_camera():
    global cap, running
    cap = cv2.VideoCapture(0)
    running = True
    update_frame()

def stop_camera():
    global running, cap, is_recognizing
    running = False
    is_recognizing = False

    if cap:
        cap.release()
        cap = None

    # Reset status
    global last_name, last_confidence, checkcount, checkname
    last_name = "Unknown"
    last_confidence = 0
    checkcount = 0
    checkname = "Unknown"

    last_detected_label.config(text="Last Detected: -")
    camera_label.config(image="")

def update_frame():
    global running, frame_count
    global last_recognition_time, last_name
    global is_recognizing, checkname, checkcount

    if not running:
        return

    ret, frame = cap.read()
    if not ret:
        return

    frame_count += 1
    current_time = datetime.now()

    # Cooldown
    if last_recognition_time:
        diff = (current_time - last_recognition_time).total_seconds()
        if diff > cooldown_seconds:
            last_name = "Unknown"
            checkcount = 0
            checkname = "Unknown"

    # Scan only if not currently recognizing
    if frame_count % scan_interval == 0 and not is_recognizing:
        is_recognizing = True
        threading.Thread(
            target=recognize_face,
            args=(frame.copy(),),
            daemon=True
        ).start()

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces:
        color = (0, 255, 0) if last_name != "Unknown" else (0, 0, 255)
        cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
        cv2.putText(frame,
                    f"{last_name} ({last_confidence}%)" if last_name != "Unknown" else "Unknown",
                    (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    color,
                    2)

    last_detected_label.config(text=f"Last Detected: {last_name}")

    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    img = Image.fromarray(frame)
    imgtk = ImageTk.PhotoImage(image=img)
    camera_label.imgtk = imgtk
    camera_label.configure(image=imgtk)

    status_text = f"{checkname}: Status: {checkcount}/{minimal_checkcount} "
    if checkcount >= minimal_checkcount:
        status_text += "✅"
    status_label.config(text=status_text)

    root.after(10, update_frame)

# ======================
# BUTTONS
# ======================
button_frame = tk.Frame(right_frame, bg="#1e1e1e")
button_frame.pack(pady=20)

tk.Button(button_frame, text="Start Camera",
          font=("Arial", 12),
          bg="green", fg="white",
          command=start_camera).pack(side="left", padx=10)

tk.Button(button_frame, text="Stop Camera",
          font=("Arial", 12),
          bg="red", fg="white",
          command=stop_camera).pack(side="left", padx=10)

# ======================
# INIT
# ======================
load_today_attendance()
root.mainloop()