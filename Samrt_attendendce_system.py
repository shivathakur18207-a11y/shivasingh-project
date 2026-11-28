import streamlit as st
import sqlite3
import pandas as pd
import hashlib
from datetime import date, datetime

# ========== DATABASE ==========

conn = sqlite3.connect(
    "attendance.db",
    check_same_thread=False
)

conn.execute("""
CREATE TABLE IF NOT EXISTS students (
    student_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    pin_hash TEXT NOT NULL
)
""")

conn.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id TEXT NOT NULL,
    attendance_date TEXT NOT NULL,
    attendance_time TEXT NOT NULL,
    UNIQUE(student_id, attendance_date),
    FOREIGN KEY(student_id) REFERENCES students(student_id)
)
""")

conn.commit()


# ========== FUNCTIONS ==========

def hash_pin(pin):
    return hashlib.sha256(pin.encode()).hexdigest()


def add_student(student_id, name, pin):
    try:
        conn.execute(
            "INSERT INTO students VALUES (?, ?, ?)",
            (student_id, name, hash_pin(pin))
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False


def mark_attendance(student_id, pin):

    student = conn.execute(
        """SELECT * FROM students
        WHERE student_id=? AND pin_hash=?""",
        (student_id, hash_pin(pin))
    ).fetchone()

    if not student:
        return "Invalid Student ID or PIN"

    today = date.today().isoformat()
    current_time = datetime.now().strftime("%H:%M:%S")

    try:
        conn.execute(
            """INSERT INTO attendance
            (student_id, attendance_date, attendance_time)
            VALUES (?, ?, ?)""",
            (student_id, today, current_time)
        )
        conn.commit()
        return "Attendance marked successfully!"

    except sqlite3.IntegrityError:
        return "Attendance already marked today!"


def get_report():

    query = """
    SELECT
        students.student_id AS 'Student ID',
        students.name AS 'Student Name',
        attendance.attendance_date AS 'Date',
        attendance.attendance_time AS 'Time'
    FROM attendance
    JOIN students
    ON students.student_id = attendance.student_id
    ORDER BY attendance.attendance_date DESC
    """

    return pd.read_sql_query(query, conn)


# ========== PAGE CONFIGURATION ==========

st.set_page_config(
    page_title="TECH TITANS Attendance",
    page_icon="📚",
    layout="wide"
)

st.title("📚 SMART ATTENDANCE SYSTEM")
st.subheader("Developed by TECH TITANS")
st.caption("Digital Student Attendance Management System")

st.divider()


# ========== SIDEBAR ==========

menu = st.sidebar.selectbox(
    "Navigation",
    [
        "Home",
        "Student Attendance",
        "Admin Login"
    ]
)


# ========== HOME PAGE ==========

if menu == "Home":

    st.header("Welcome to Smart Attendance System")

    st.write("""
    Our project makes student attendance
    management simple, fast and digital.
    """)

    col1, col2, col3 = st.columns(3)

    students_count = conn.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    attendance_count = conn.execute(
        "SELECT COUNT(*) FROM attendance"
    ).fetchone()[0]

    today_count = conn.execute(
        "SELECT COUNT(*) FROM attendance WHERE attendance_date=?",
        (date.today().isoformat(),)
    ).fetchone()[0]

    col1.metric("Total Students", students_count)
    col2.metric("Total Records", attendance_count)
    col3.metric("Today's Attendance", today_count)

    st.success("System is running successfully!")


# ========== STUDENT ATTENDANCE ==========

elif menu == "Student Attendance":
 st.header("Student Attendance")

 student_id = st.text_input("Enter Student ID")
pin = st.text_input("Enter PIN", type="password")

if st.button("Mark Attendance"):

        if student_id and pin:

            result = mark_attendance(student_id, pin)

            if result == "Attendance marked successfully!":
                st.success(result)
            else:
                st.warning(result)

        else:
            st.error("Please enter Student ID and PIN")    