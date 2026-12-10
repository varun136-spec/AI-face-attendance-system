import sqlite3
from datetime import datetime


DATABASE = "database/students.db"


def create_attendance_table():

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS attendance(

        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT,
        student_name TEXT,
        department TEXT,
        year TEXT,
        section TEXT,
        date TEXT,
        time TEXT

    )
    """)

    conn.commit()
    conn.close()


def attendance_exists(student_id):

    today = datetime.now().strftime("%Y-%m-%d")

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
    SELECT *
    FROM attendance
    WHERE student_id=? AND date=?
    """, (student_id, today))

    record = cursor.fetchone()

    conn.close()

    return record is not None


def mark_attendance(student):

    student_id = student[0]
    student_name = student[1]
    department = student[2]
    year = student[3]
    section = student[4]

    if attendance_exists(student_id):

        return False

    now = datetime.now()

    date = now.strftime("%Y-%m-%d")
    time = now.strftime("%H:%M:%S")

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO attendance(

        student_id,
        student_name,
        department,
        year,
        section,
        date,
        time

    )

    VALUES(?,?,?,?,?,?,?)
    """,

    (

        student_id,
        student_name,
        department,
        year,
        section,
        date,
        time

    ))

    conn.commit()
    conn.close()

    return True
if __name__ == "__main__":
    create_attendance_table()
    print("Attendance table created.")