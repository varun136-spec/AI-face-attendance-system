import os
import sqlite3
import subprocess
import sys

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    send_from_directory,
    send_file
)

from werkzeug.security import check_password_hash
from openpyxl import Workbook

from database import (
    create_database,
    insert_student,
    get_all_students,
    get_student,
    update_student,
    delete_student,
    get_all_attendance,
    get_attendance_by_student,
    student_count,
    attendance_count,
    today_attendance_count,
    register_student_account,
    authenticate_student,
    change_student_password
)

from facecapture import capture_faces
from upload_faces import save_uploaded_faces


app = Flask(__name__)
app.secret_key = "attendance_system_secret_key"


# =====================================================
# ADMIN LOGIN
# =====================================================

@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("database/students.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT password FROM admins WHERE username=?",
            (username,)
        )

        admin = cursor.fetchone()
        conn.close()

        if admin and check_password_hash(admin[0], password):

            session.clear()
            session["admin"] = username

            return redirect(url_for("dashboard"))

        return render_template(
            "login.html",
            error="Invalid username or password."
        )

    return render_template("login.html")


# =====================================================
# ADMIN DASHBOARD
# =====================================================

@app.route("/dashboard")
def dashboard():

    if "admin" not in session:
        return redirect(url_for("login"))

    return render_template(
        "index.html",
        total_students=student_count(),
        total_attendance=attendance_count(),
        today_attendance=today_attendance_count()
    )


# =====================================================
# STUDENT REGISTRATION
# =====================================================

@app.route("/student-register", methods=["GET", "POST"])
def student_register():

    if request.method == "POST":

        student_id = request.form.get("student_id", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not student_id or not email or not password:

            return render_template(
                "student_register.html",
                error="Please fill in all fields."
            )

        if password != confirm_password:

            return render_template(
                "student_register.html",
                error="Passwords do not match."
            )

        if len(password) < 8:

            return render_template(
                "student_register.html",
                error="Password must contain at least 8 characters."
            )

        result = register_student_account(
            student_id,
            email,
            password
        )

        if result == "invalid":

            return render_template(
                "student_register.html",
                error="Student ID or college email is incorrect."
            )

        if result == "exists":

            return render_template(
                "student_register.html",
                error="An account already exists for this Student ID."
            )

        if result == "success":

            return render_template(
                "student_register.html",
                success="Registration successful! You can now log in."
            )

        return render_template(
            "student_register.html",
            error="Registration failed. Please try again."
        )

    return render_template("student_register.html")


# =====================================================
# STUDENT LOGIN
# =====================================================

@app.route("/student-login", methods=["GET", "POST"])
def student_login():

    if request.method == "POST":

        student_id = request.form.get("student_id", "").strip()
        password = request.form.get("password", "")

        if authenticate_student(student_id, password):

            session.clear()
            session["student_id"] = student_id

            return redirect(url_for("student_dashboard"))

        return render_template(
            "student_login.html",
            error="Invalid Student ID or Password."
        )

    return render_template("student_login.html")


# =====================================================
# STUDENT DASHBOARD
# =====================================================

@app.route("/student-dashboard")
def student_dashboard():

    if "student_id" not in session:
        return redirect(url_for("student_login"))

    student_id = session["student_id"]

    student = get_student(student_id)

    if not student:

        session.clear()
        return redirect(url_for("student_login"))

    student_records = get_attendance_by_student(student_id)

    # Find the student's profile photo
    folder = os.path.join("dataset", student_id)

    images = []

    if os.path.isdir(folder):

        images = sorted([
            image
            for image in os.listdir(folder)
            if image.lower().endswith(
                (".jpg", ".jpeg", ".png")
            )
        ])

    avatar = images[0] if images else None

    return render_template(
        "student_dashboard.html",
        student=student,
        records=student_records,
        total_attendance=len(student_records),
        avatar=avatar
    )


# =====================================================
# STUDENT - CHANGE PASSWORD
# =====================================================

@app.route("/student-change-password", methods=["GET", "POST"])
def student_change_password():

    if "student_id" not in session:
        return redirect(url_for("student_login"))

    if request.method == "POST":

        current_password = request.form.get("current_password", "")
        new_password = request.form.get("new_password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not current_password or not new_password or not confirm_password:
            return render_template(
                "change_password.html",
                error="Please fill in all fields."
            )

        if len(new_password) < 8:
            return render_template(
                "change_password.html",
                error="New password must contain at least 8 characters."
            )

        if new_password != confirm_password:
            return render_template(
                "change_password.html",
                error="New passwords do not match."
            )

        success = change_student_password(
            session["student_id"],
            current_password,
            new_password
        )

        if not success:
            return render_template(
                "change_password.html",
                error="Your current password is incorrect."
            )

        return render_template(
            "change_password.html",
            success="Password changed successfully."
        )

    return render_template("change_password.html")


# =====================================================
# STUDENT LOGOUT
# =====================================================

@app.route("/student-logout")
def student_logout():

    session.clear()

    return redirect(url_for("student_login"))


# =====================================================
# ADMIN - REGISTER STUDENT
# =====================================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if "admin" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        student_id = request.form["student_id"]
        student_name = request.form["student_name"]
        department = request.form["department"]
        year = request.form["year"]
        section = request.form["section"]
        email = request.form["email"]

        insert_student(
            student_id,
            student_name,
            department,
            year,
            section,
            email
        )

        files = request.files.getlist("images")

        if len(files) > 0:

            result = save_uploaded_faces(
                student_id,
                files
            )

            print(
                f"Saved: {result['saved']} | "
                f"Rejected: {result['rejected']}"
            )

        return redirect(url_for("students"))

    return render_template("register.html")


# =====================================================
# ADMIN - VIEW STUDENTS
# =====================================================

@app.route("/students")
def students():

    if "admin" not in session:
        return redirect(url_for("login"))

    return render_template(
        "students.html",
        students=get_all_students()
    )


# =====================================================
# ADMIN - STUDENT PROFILE
# =====================================================

@app.route("/profile/<student_id>")
def profile(student_id):

    if "admin" not in session:
        return redirect(url_for("login"))

    student = get_student(student_id)

    if not student:
        return redirect(url_for("students"))

    folder = os.path.join("dataset", student_id)

    images = []
    avatar = None

    if os.path.isdir(folder):

        images = sorted([
            image
            for image in os.listdir(folder)
            if image.lower().endswith(
                (".jpg", ".jpeg", ".png")
            )
        ])

        if images:
            avatar = images[0]

    return render_template(
        "student_profile.html",
        student=student,
        images=images,
        avatar=avatar
    )


# =====================================================
# ADMIN - UPLOAD MORE FACE IMAGES
# =====================================================

@app.route("/upload-images/<student_id>", methods=["GET", "POST"])
def upload_images(student_id):

    if "admin" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        files = request.files.getlist("images")

        result = save_uploaded_faces(
            student_id,
            files
        )

        print(
            f"Saved: {result['saved']} | "
            f"Rejected: {result['rejected']}"
        )

        return redirect(
            url_for("profile", student_id=student_id)
        )

    student = get_student(student_id)

    if not student:
        return redirect(url_for("students"))

    return render_template(
        "upload_images.html",
        student=student
    )


# =====================================================
# SERVE STUDENT FACE IMAGES
# =====================================================

@app.route("/student-image/<student_id>/<filename>")
def student_image(student_id, filename):

    # Only the admin or the matching student can view these images
    is_admin = "admin" in session
    is_own_student = session.get("student_id") == student_id

    if not is_admin and not is_own_student:
        return redirect(url_for("login"))

    folder = os.path.join("dataset", student_id)

    return send_from_directory(folder, filename)


# =====================================================
# ADMIN - DELETE FACE IMAGE
# =====================================================

@app.route("/delete-image/<student_id>/<filename>")
def delete_image(student_id, filename):

    if "admin" not in session:
        return redirect(url_for("login"))

    image_path = os.path.join(
        "dataset",
        student_id,
        filename
    )

    if os.path.exists(image_path):
        os.remove(image_path)

    return redirect(
        url_for("profile", student_id=student_id)
    )


# =====================================================
# ADMIN - EDIT STUDENT
# =====================================================

@app.route("/edit/<student_id>")
def edit(student_id):

    if "admin" not in session:
        return redirect(url_for("login"))

    student = get_student(student_id)

    if not student:
        return redirect(url_for("students"))

    return render_template(
        "edit.html",
        student=student
    )


@app.route("/update", methods=["POST"])
def update():

    if "admin" not in session:
        return redirect(url_for("login"))

    update_student(
        request.form["student_id"],
        request.form["student_name"],
        request.form["department"],
        request.form["year"],
        request.form["section"],
        request.form["email"]
    )

    return redirect(url_for("students"))


# =====================================================
# ADMIN - DELETE STUDENT
# =====================================================

@app.route("/delete/<student_id>")
def delete(student_id):

    if "admin" not in session:
        return redirect(url_for("login"))

    delete_student(student_id)

    return redirect(url_for("students"))


# =====================================================
# ADMIN - CAPTURE FACE
# =====================================================

@app.route("/capture/<student_id>")
def capture(student_id):

    if "admin" not in session:
        return redirect(url_for("login"))

    capture_faces(student_id)

    return redirect(url_for("students"))


# =====================================================
# ADMIN - RUN FACE RECOGNITION ATTENDANCE
# =====================================================

@app.route("/attendance")
def attendance():

    if "admin" not in session:
        return redirect(url_for("login"))

    subprocess.run([
        sys.executable,
        "facerecognizer.py"
    ])

    return redirect(url_for("dashboard"))


# =====================================================
# ADMIN - ATTENDANCE RECORDS
# =====================================================

@app.route("/attendance-records")
def attendance_records():

    if "admin" not in session:
        return redirect(url_for("login"))

    return render_template(
        "attendance.html",
        records=get_all_attendance()
    )


# =====================================================
# ADMIN - EXPORT ATTENDANCE TO EXCEL
# =====================================================

@app.route("/export-attendance")
def export_attendance():

    if "admin" not in session:
        return redirect(url_for("login"))

    records = get_all_attendance()

    workbook = Workbook()

    sheet = workbook.active
    sheet.title = "Attendance Records"

    sheet.append([
        "ID",
        "Student ID",
        "Name",
        "Department",
        "Year",
        "Section",
        "Date",
        "Time"
    ])

    for row in records:

        sheet.append([
            row[0],
            row[1],
            row[2],
            row[3],
            row[4],
            row[5],
            row[6],
            row[7]
        ])

    for column in sheet.columns:

        max_length = 0
        column_letter = column[0].column_letter

        for cell in column:

            if cell.value is not None:

                max_length = max(
                    max_length,
                    len(str(cell.value))
                )

        sheet.column_dimensions[
            column_letter
        ].width = max_length + 2

    os.makedirs("exports", exist_ok=True)

    file_path = os.path.join(
        "exports",
        "attendance_report.xlsx"
    )

    workbook.save(file_path)

    return send_file(
        file_path,
        as_attachment=True,
        download_name="attendance_report.xlsx"
    )


# =====================================================
# ADMIN LOGOUT
# =====================================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))


# =====================================================
# RUN APPLICATION
# =====================================================

if __name__ == "__main__":

    create_database()

    app.run(debug=True)
