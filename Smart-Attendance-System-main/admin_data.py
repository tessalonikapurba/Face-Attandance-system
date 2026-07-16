import sqlite3
from datetime import datetime
import os

DB_FILE = "database.db"

# ======================
# 1️⃣ KONEKSI & BUAT TABEL
# ======================
def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    # Tabel siswa
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            student_class TEXT NOT NULL
        )
    """)

    # Tabel kehadiran
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER,
            name TEXT,
            student_class TEXT,
            date TEXT,
            time TEXT,
            status TEXT
        )
    """)

    conn.commit()
    conn.close()
    print("Database dan tabel siap digunakan.")



# ======================
# 4️⃣ LIHAT DAFTAR SISWA
# ======================
def list_students():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    conn.close()
    if not students:
        print("Belum ada siswa terdaftar.")
        return

    print("Daftar Siswa:")
    for s in students:
        print(f"ID: {s[0]}  |  Nama: {s[1]}  |  Kelas: {s[2]}")



# ======================
# 6️⃣ LIHAT KEHADIRAN HARI INI
# ======================
def view_attendance():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    today = datetime.now().strftime("%d-%m-%Y")
    cursor.execute("SELECT * FROM attendance")
    records = cursor.fetchall()
    conn.close()

    if not records:
        print("Belum ada kehadiran.")
        return

    print(f"Hari Ini Adalah({today}):")
    for r in records:
        print(" | ".join(str(p) for p in r))

# ======================
# 7️⃣ EKSEKUSI SQL MANUAL
# ======================
def execute_manual_sql():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    print("\n=== SQL Manual Mode ===")
    print("Ketik 'exit' untuk kembali ke menu utama.")
    while True:
        sql = input("SQL> ")
        if sql.lower() == "exit":
            break
        try:
            cursor.execute(sql)

            # Jika SELECT, tampilkan hasil
            if sql.strip().lower().startswith("select"):
                rows = cursor.fetchall()
                if rows:
                    for r in rows:
                        print(" | ".join(str(p) for p in r))
                else:
                    print("Tidak ada hasil.")
            else:
                conn.commit()
                print("Query berhasil dijalankan.")
        except sqlite3.Error as e:
            print(f"Error: {e}")

    conn.close()

# ======================
# MENU UTAMA
# ======================
def menu():
    init_db()
    while True:
        print("\n=== Database Manager ===")
        print("1. Lihat Daftar Siswa")
        print("2. Lihat Kehadiran")
        print("3. Manual SQL")
        print("0. Keluar")

        choice = input("Pilih menu: ")

        
        if choice == "1":
            list_students()
        elif choice == "2":
            view_attendance()
            
        elif choice == "3":
            execute_manual_sql()
        elif choice == "0":
            print("Keluar...")
            break
        else:
            print("Pilihan tidak valid!")

if __name__ == "__main__":
    menu()