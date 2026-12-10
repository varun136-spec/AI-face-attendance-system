
import sqlite3
import os
import shutil

from werkzeug.security import generate_password_hash, check_password_hash


DB_PATH = "database/students.db"


def get_connection():
    os.makedirs("database", exist_ok=True)
    return sqlite3.connect(DB_PATH)


def create_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            student_id TEXT PRIMARY KEY,
            student_name TEXT,
            department TEXT,
            year TEXT,
            section TEXT,
            email TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            username TEXT PRIMARY KEY,
            password TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS student_accounts (
            student_id TEXT PRIMARY KEY,
            password TEXT NOT NULL,
            FOREIGN KEY(student_id) REFERENCES students(student_id)
        )
    """)

    cursor.execute(
        "SELECT username FROM admins WHERE username = ?",
        ("admin",)
    )

    if cursor.fetchone() is None:
        cursor.execute(
            "INSERT INTO admins (username, password) VALUES (?, ?)",
            ("admin", generate_password_hash("admin123"))
        )

    conn.commit()
    conn.close()


# ---------------- STUDENT CRUD ----------------

def insert_student(student_id, student_name, department, year, section, email):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO students
        (student_id, student_name, department, year, section, email)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (student_id, student_name, department, year, section, email))

    conn.commit()
    conn.close()


def get_all_students():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    conn.close()
    return students


def get_student(student_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM students WHERE student_id = ?",
        (student_id,)
    )

    student = cursor.fetchone()
    conn.close()

    return student


def update_student(student_id, student_name, department, year, section, email):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE students
        SET student_name = ?,
            department = ?,
            year = ?,
            section = ?,
            email = ?
        WHERE student_id = ?
    """, (student_name, department, year, section, email, student_id))

    conn.commit()
    conn.close()


def delete_student(student_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM student_accounts WHERE student_id = ?",
        (student_id,)
    )

    cursor.execute(
        "DELETE FROM attendance WHERE student_id = ?",
        (student_id,)
    )

    cursor.execute(
        "DELETE FROM students WHERE student_id = ?",
        (student_id,)
    )

    conn.commit()
    conn.close()

    student_folder = os.path.join("dataset", student_id)

    if os.path.exists(student_folder):
        shutil.rmtree(student_folder)


def search_students(keyword):
    conn = get_connection()
    cursor = conn.cursor()

    search_value = f"%{keyword}%"

    cursor.execute("""
        SELECT * FROM students
        WHERE student_id LIKE ?
        OR student_name LIKE ?
        OR department LIKE ?
        OR email LIKE ?
    """, (search_value, search_value, search_value, search_value))

    students = cursor.fetchall()
    conn.close()

    return students


# ---------------- STUDENT ACCOUNT AUTHENTICATION ----------------

def register_student_account(student_id, email, password):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT student_id FROM students
        WHERE student_id = ? AND email = ?
    """, (student_id, email))

    student = cursor.fetchone()

    if student is None:
        conn.close()
        return "invalid"

    cursor.execute(
        "SELECT student_id FROM student_accounts WHERE student_id = ?",
        (student_id,)
    )

    existing_account = cursor.fetchone()

    if existing_account:
        conn.close()
        return "exists"

    hashed_password = generate_password_hash(password)

    cursor.execute("""
        INSERT INTO student_accounts (student_id, password)
        VALUES (?, ?)
    """, (student_id, hashed_password))

    conn.commit()
    conn.close()

    return "success"


def create_student_account(student_id, password):
    conn = get_connection()
    cursor = conn.cursor()

    hashed_password = generate_password_hash(password)

    cursor.execute("""
        INSERT OR REPLACE INTO student_accounts (student_id, password)
        VALUES (?, ?)
    """, (student_id, hashed_password))

    conn.commit()
    conn.close()


def authenticate_student(student_id, password):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT password FROM student_accounts
        WHERE student_id = ?
    """, (student_id,))

    account = cursor.fetchone()
    conn.close()

    if account and check_password_hash(account[0], password):
        return True

    return False


def student_account_exists(student_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT student_id FROM student_accounts
        WHERE student_id = ?
    """, (student_id,))

    account = cursor.fetchone()
    conn.close()

    return account is not None


def change_student_password(student_id, current_password, new_password):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT password FROM student_accounts
        WHERE student_id = ?
    """, (student_id,))

    account = cursor.fetchone()

    if account is None:
        conn.close()
        return False

    if not check_password_hash(account[0], current_password):
        conn.close()
        return False

    new_hashed_password = generate_password_hash(new_password)

    cursor.execute("""
        UPDATE student_accounts
        SET password = ?
        WHERE student_id = ?
    """, (new_hashed_password, student_id))

    conn.commit()
    conn.close()

    return True


# ---------------- ATTENDANCE ----------------

def get_all_attendance():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM attendance ORDER BY date DESC, time DESC")
    records = cursor.fetchall()

    conn.close()
    return records


def get_attendance_by_student(student_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM attendance
        WHERE student_id = ?
        ORDER BY date DESC, time DESC
    """, (student_id,))

    records = cursor.fetchall()
    conn.close()

    return records


def get_attendance_by_date(date):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM attendance
        WHERE date = ?
        ORDER BY time DESC
    """, (date,))

    records = cursor.fetchall()
    conn.close()

    return records


def delete_attendance(record_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM attendance WHERE id = ?",
        (record_id,)
    )

    conn.commit()
    conn.close()


def clear_attendance():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM attendance")

    conn.commit()
    conn.close()


# ---------------- DASHBOARD STATISTICS ----------------

def student_count():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM students")
    count = cursor.fetchone()[0]

    conn.close()
    return count


def attendance_count():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM attendance")
    count = cursor.fetchone()[0]

    conn.close()
    return count


def today_attendance_count():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*) FROM attendance
        WHERE date = DATE('now', 'localtime')
    """)

    count = cursor.fetchone()[0]
    conn.close()

    return count
