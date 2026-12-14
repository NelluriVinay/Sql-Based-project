"""Student Management System - Flask Application."""

import re
from flask import Flask, flash, jsonify, redirect, render_template, request, url_for
from mysql.connector import Error, errorcode

from config import Config
from db import db

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
PHONE_REGEX = re.compile(r"^[0-9+\-\s()]{7,20}$")
COURSE_CODE_REGEX = re.compile(r"^[A-Za-z0-9\-]{2,20}$")

DEPARTMENTS = [
    "Computer Science",
    "Information Technology",
    "Data Science",
    "Electronics",
    "Mechanical Engineering",
    "Civil Engineering",
]


def compute_grade(percentage):
    """Return letter grade and CSS badge class for a numeric percentage."""
    if percentage is None:
        return ("N/A", "badge-muted")
    pct = float(percentage)
    if pct >= 90:
        return ("A+", "badge-success")
    if pct >= 80:
        return ("A", "badge-success")
    if pct >= 70:
        return ("B+", "badge-primary")
    if pct >= 60:
        return ("B", "badge-primary")
    if pct >= 50:
        return ("C", "badge-warning")
    if pct >= 40:
        return ("D", "badge-warning")
    return ("F", "badge-danger")


@app.context_processor
def inject_helpers():
    """Make utility functions and constants available in all Jinja templates."""
    return {
        "compute_grade": compute_grade,
        "departments": DEPARTMENTS,
    }


def validate_student_form(form):
    """Validate student creation/update inputs and return (cleaned_data, errors)."""
    name = (form.get("student_name") or "").strip()
    email = (form.get("email") or "").strip().lower()
    phone = (form.get("phone") or "").strip()
    department = (form.get("department") or "").strip()
    year_raw = (form.get("year") or "").strip()

    errors = []
    if not name or len(name) < 2 or len(name) > 100:
        errors.append("Student name must be between 2 and 100 characters.")
    if not email or not EMAIL_REGEX.match(email) or len(email) > 120:
        errors.append("Please provide a valid email address.")
    if not phone or not PHONE_REGEX.match(phone):
        errors.append("Please provide a valid phone number (7-20 digits/symbols).")
    if not department or len(department) > 80:
        errors.append("Please select or enter a valid department.")

    year = None
    try:
        year = int(year_raw)
        if year < 1 or year > 4:
            errors.append("Academic year must be between 1 and 4.")
    except ValueError:
        errors.append("Academic year must be a valid integer (1-4).")

    cleaned = {
        "student_name": name,
        "email": email,
        "phone": phone,
        "department": department,
        "year": year,
    }
    return cleaned, errors


def validate_course_form(form):
    """Validate course creation/update inputs and return (cleaned_data, errors)."""
    name = (form.get("course_name") or "").strip()
    code = (form.get("course_code") or "").strip().upper()
    credits_raw = (form.get("credits") or "").strip()

    errors = []
    if not name or len(name) < 2 or len(name) > 120:
        errors.append("Course name must be between 2 and 120 characters.")
    if not code or not COURSE_CODE_REGEX.match(code):
        errors.append("Course code must be 2-20 alphanumeric characters (e.g., CS301).")

    credits = None
    try:
        credits = int(credits_raw)
        if credits < 1 or credits > 10:
            errors.append("Credits must be between 1 and 10.")
    except ValueError:
        errors.append("Credits must be a valid integer (1-10).")

    cleaned = {
        "course_name": name,
        "course_code": code,
        "credits": credits,
    }
    return cleaned, errors


def validate_marks_form(form, require_ids=True):
    """Validate mark entry/update inputs and return (cleaned_data, errors)."""
    student_id_raw = (form.get("student_id") or "").strip()
    course_id_raw = (form.get("course_id") or "").strip()
    obtained_raw = (form.get("marks_obtained") or "").strip()
    maximum_raw = (form.get("maximum_marks") or "100").strip()

    errors = []
    student_id = None
    course_id = None

    if require_ids:
        try:
            student_id = int(student_id_raw)
            if student_id <= 0:
                raise ValueError
        except ValueError:
            errors.append("Please select a valid student.")

        try:
            course_id = int(course_id_raw)
            if course_id <= 0:
                raise ValueError
        except ValueError:
            errors.append("Please select a valid course.")

    marks_obtained = None
    maximum_marks = None
    try:
        marks_obtained = round(float(obtained_raw), 2)
        if marks_obtained < 0:
            errors.append("Marks obtained cannot be negative.")
    except ValueError:
        errors.append("Marks obtained must be a valid number.")

    try:
        maximum_marks = round(float(maximum_raw), 2)
        if maximum_marks <= 0 or maximum_marks > 1000:
            errors.append("Maximum marks must be between 1 and 1000.")
    except ValueError:
        errors.append("Maximum marks must be a valid number.")

    if (
        marks_obtained is not None
        and maximum_marks is not None
        and marks_obtained > maximum_marks
    ):
        errors.append("Marks obtained cannot exceed maximum marks.")

    cleaned = {
        "student_id": student_id,
        "course_id": course_id,
        "marks_obtained": marks_obtained,
        "maximum_marks": maximum_marks,
    }
    return cleaned, errors


def format_db_error(err, entity="record"):
    """Translate MySQL exceptions into clear, beginner-friendly messages."""
    if err.errno == errorcode.ER_DUP_ENTRY:
        msg = str(err).lower()
        if "email" in msg:
            return "A student with this email address already exists."
        if "course_code" in msg:
            return "A course with this course code already exists."
        if "uq_student_course" in msg:
            return "Marks for this student and course already exist. Please edit the existing record."
        return f"Duplicate {entity} entry detected."
    if err.errno in (errorcode.ER_NO_REFERENCED_ROW_2, errorcode.ER_ROW_IS_REFERENCED_2):
        return "Referenced student or course record does not exist or is in use."
    return f"Database error: {err.msg}"


# ============================================================================
# 1. Dashboard
# ============================================================================
@app.route("/")
def dashboard():
    """Render the main academic dashboard with summary stats and top performers."""
    stats = db.fetch_one(
        """
        SELECT
            (SELECT COUNT(*) FROM students) AS total_students,
            (SELECT COUNT(*) FROM courses) AS total_courses,
            (SELECT COUNT(*) FROM marks) AS total_marks,
            COALESCE(ROUND(AVG((marks_obtained / maximum_marks) * 100), 2), 0) AS overall_avg,
            COALESCE(MAX(marks_obtained), 0) AS highest_mark,
            COALESCE(MIN(marks_obtained), 0) AS lowest_mark
        FROM marks
        """
    )

    top_students = db.fetch_all(
        """
        SELECT
            s.student_id,
            s.student_name,
            s.department,
            s.year,
            COUNT(m.mark_id) AS courses_count,
            SUM(m.marks_obtained) AS total_obtained,
            SUM(m.maximum_marks) AS total_maximum,
            ROUND(AVG((m.marks_obtained / m.maximum_marks) * 100), 2) AS avg_percentage
        FROM students s
        INNER JOIN marks m ON s.student_id = m.student_id
        GROUP BY s.student_id, s.student_name, s.department, s.year
        ORDER BY avg_percentage DESC, total_obtained DESC
        LIMIT 5
        """
    )

    department_stats = db.fetch_all(
        """
        SELECT
            s.department,
            COUNT(DISTINCT s.student_id) AS student_count,
            ROUND(AVG((m.marks_obtained / m.maximum_marks) * 100), 2) AS avg_percentage
        FROM students s
        LEFT JOIN marks m ON s.student_id = m.student_id
        GROUP BY s.department
        ORDER BY student_count DESC, s.department ASC
        """
    )

    recent_marks = db.fetch_all(
        """
        SELECT
            m.mark_id,
            s.student_name,
            c.course_code,
            c.course_name,
            m.marks_obtained,
            m.maximum_marks,
            ROUND((m.marks_obtained / m.maximum_marks) * 100, 2) AS percentage
        FROM marks m
        INNER JOIN students s ON m.student_id = s.student_id
        INNER JOIN courses c ON m.course_id = c.course_id
        ORDER BY m.updated_at DESC, m.mark_id DESC
        LIMIT 6
        """
    )

    return render_template(
        "dashboard.html",
        active_page="dashboard",
        stats=stats,
        top_students=top_students,
        department_stats=department_stats,
        recent_marks=recent_marks,
    )


# ============================================================================
# 2. Student Management (CRUD + Search)
# ============================================================================
@app.route("/students")
def students_page():
    """List students with optional search (by name or ID) and department filter."""
    search_query = (request.args.get("q") or "").strip()
    dept_filter = (request.args.get("department") or "").strip()

    sql = """
        SELECT
            s.student_id,
            s.student_name,
            s.email,
            s.phone,
            s.department,
            s.year,
            COUNT(m.mark_id) AS courses_taken,
            ROUND(AVG((m.marks_obtained / m.maximum_marks) * 100), 2) AS avg_percentage
        FROM students s
        LEFT JOIN marks m ON s.student_id = m.student_id
        WHERE 1=1
    """
    params = []

    if search_query:
        if search_query.isdigit():
            sql += " AND (s.student_id = %s OR s.student_name LIKE %s)"
            params.extend([int(search_query), f"%{search_query}%"])
        else:
            sql += " AND (s.student_name LIKE %s OR s.email LIKE %s)"
            params.extend([f"%{search_query}%", f"%{search_query}%"])

    if dept_filter:
        sql += " AND s.department = %s"
        params.append(dept_filter)

    sql += """
        GROUP BY s.student_id, s.student_name, s.email, s.phone, s.department, s.year
        ORDER BY s.student_id ASC
    """

    students = db.fetch_all(sql, tuple(params))
    dept_rows = db.fetch_all(
        "SELECT DISTINCT department FROM students ORDER BY department ASC"
    )
    existing_depts = [row["department"] for row in dept_rows]

    return render_template(
        "students.html",
        active_page="students",
        students=students,
        search_query=search_query,
        dept_filter=dept_filter,
        existing_depts=existing_depts,
    )


@app.route("/students/add", methods=["POST"])
def add_student():
    """Insert a new student record using parameterized SQL."""
    cleaned, errors = validate_student_form(request.form)
    if errors:
        for err_msg in errors:
            flash(err_msg, "danger")
        return redirect(url_for("students_page"))

    try:
        db.execute(
            """
            INSERT INTO students (student_name, email, phone, department, year)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (
                cleaned["student_name"],
                cleaned["email"],
                cleaned["phone"],
                cleaned["department"],
                cleaned["year"],
            ),
        )
        flash(f"Student '{cleaned['student_name']}' added successfully.", "success")
    except Error as err:
        flash(format_db_error(err, "student"), "danger")

    return redirect(url_for("students_page"))


@app.route("/students/edit/<int:student_id>", methods=["POST"])
def edit_student(student_id):
    """Update an existing student's details."""
    cleaned, errors = validate_student_form(request.form)
    if errors:
        for err_msg in errors:
            flash(err_msg, "danger")
        return redirect(url_for("students_page"))

    try:
        result = db.execute(
            """
            UPDATE students
            SET student_name = %s,
                email = %s,
                phone = %s,
                department = %s,
                year = %s
            WHERE student_id = %s
            """,
            (
                cleaned["student_name"],
                cleaned["email"],
                cleaned["phone"],
                cleaned["department"],
                cleaned["year"],
                student_id,
            ),
        )
        if result["rowcount"] == 0:
            exists = db.fetch_one(
                "SELECT student_id FROM students WHERE student_id = %s", (student_id,)
            )
            if not exists:
                flash(f"Student ID #{student_id} not found.", "warning")
                return redirect(url_for("students_page"))
        flash(f"Student '{cleaned['student_name']}' updated successfully.", "success")
    except Error as err:
        flash(format_db_error(err, "student"), "danger")

    return redirect(url_for("students_page"))


@app.route("/students/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    """Delete a student record (cascades to associated marks)."""
    try:
        student = db.fetch_one(
            "SELECT student_name FROM students WHERE student_id = %s", (student_id,)
        )
        if not student:
            flash(f"Student ID #{student_id} not found.", "warning")
            return redirect(url_for("students_page"))

        db.execute("DELETE FROM students WHERE student_id = %s", (student_id,))
        flash(
            f"Student '{student['student_name']}' and related marks deleted.", "success"
        )
    except Error as err:
        flash(format_db_error(err, "student"), "danger")

    return redirect(url_for("students_page"))


@app.route("/api/students/<int:student_id>")
def api_student_detail(student_id):
    """Return a single student and their marks as JSON."""
    student = db.fetch_one(
        "SELECT * FROM students WHERE student_id = %s", (student_id,)
    )
    if not student:
        return jsonify({"error": "Student not found"}), 404

    marks = db.fetch_all(
        """
        SELECT
            m.mark_id,
            c.course_code,
            c.course_name,
            c.credits,
            m.marks_obtained,
            m.maximum_marks,
            ROUND((m.marks_obtained / m.maximum_marks) * 100, 2) AS percentage
        FROM marks m
        INNER JOIN courses c ON m.course_id = c.course_id
        WHERE m.student_id = %s
        ORDER BY c.course_code ASC
        """,
        (student_id,),
    )
    return jsonify({"student": student, "marks": marks})


# ============================================================================
# 3. Course Management (CRUD)
# ============================================================================
@app.route("/courses")
def courses_page():
    """Display all courses with enrollment and average score statistics."""
    search_query = (request.args.get("q") or "").strip()

    sql = """
        SELECT
            c.course_id,
            c.course_name,
            c.course_code,
            c.credits,
            COUNT(m.mark_id) AS enrolled_students,
            ROUND(AVG((m.marks_obtained / m.maximum_marks) * 100), 2) AS avg_percentage,
            MAX(m.marks_obtained) AS highest_score,
            MIN(m.marks_obtained) AS lowest_score
        FROM courses c
        LEFT JOIN marks m ON c.course_id = m.course_id
        WHERE 1=1
    """
    params = []

    if search_query:
        sql += " AND (c.course_name LIKE %s OR c.course_code LIKE %s)"
        params.extend([f"%{search_query}%", f"%{search_query}%"])

    sql += """
        GROUP BY c.course_id, c.course_name, c.course_code, c.credits
        ORDER BY c.course_code ASC
    """

    courses = db.fetch_all(sql, tuple(params))
    return render_template(
        "courses.html",
        active_page="courses",
        courses=courses,
        search_query=search_query,
    )


@app.route("/courses/add", methods=["POST"])
def add_course():
    """Insert a new course record."""
    cleaned, errors = validate_course_form(request.form)
    if errors:
        for err_msg in errors:
            flash(err_msg, "danger")
        return redirect(url_for("courses_page"))

    try:
        db.execute(
            """
            INSERT INTO courses (course_name, course_code, credits)
            VALUES (%s, %s, %s)
            """,
            (cleaned["course_name"], cleaned["course_code"], cleaned["credits"]),
        )
        flash(
            f"Course '{cleaned['course_code']} - {cleaned['course_name']}' added.",
            "success",
        )
    except Error as err:
        flash(format_db_error(err, "course"), "danger")

    return redirect(url_for("courses_page"))


@app.route("/courses/edit/<int:course_id>", methods=["POST"])
def edit_course(course_id):
    """Update an existing course record."""
    cleaned, errors = validate_course_form(request.form)
    if errors:
        for err_msg in errors:
            flash(err_msg, "danger")
        return redirect(url_for("courses_page"))

    try:
        result = db.execute(
            """
            UPDATE courses
            SET course_name = %s,
                course_code = %s,
                credits = %s
            WHERE course_id = %s
            """,
            (
                cleaned["course_name"],
                cleaned["course_code"],
                cleaned["credits"],
                course_id,
            ),
        )
        if result["rowcount"] == 0:
            exists = db.fetch_one(
                "SELECT course_id FROM courses WHERE course_id = %s", (course_id,)
            )
            if not exists:
                flash(f"Course ID #{course_id} not found.", "warning")
                return redirect(url_for("courses_page"))
        flash(f"Course '{cleaned['course_code']}' updated successfully.", "success")
    except Error as err:
        flash(format_db_error(err, "course"), "danger")

    return redirect(url_for("courses_page"))


@app.route("/courses/delete/<int:course_id>", methods=["POST"])
def delete_course(course_id):
    """Delete a course record (cascades to associated marks)."""
    try:
        course = db.fetch_one(
            "SELECT course_code, course_name FROM courses WHERE course_id = %s",
            (course_id,),
        )
        if not course:
            flash(f"Course ID #{course_id} not found.", "warning")
            return redirect(url_for("courses_page"))

        db.execute("DELETE FROM courses WHERE course_id = %s", (course_id,))
        flash(
            f"Course '{course['course_code']} - {course['course_name']}' deleted.",
            "success",
        )
    except Error as err:
        flash(format_db_error(err, "course"), "danger")

    return redirect(url_for("courses_page"))


# ============================================================================
# 4. Marks Management (CRUD + Totals, Averages & Grades)
# ============================================================================
@app.route("/marks")
def marks_page():
    """Display subject-wise marks and student-level totals, averages, and grades."""
    student_filter = (request.args.get("student_id") or "").strip()
    course_filter = (request.args.get("course_id") or "").strip()

    sql = """
        SELECT
            m.mark_id,
            m.student_id,
            s.student_name,
            s.department,
            m.course_id,
            c.course_code,
            c.course_name,
            c.credits,
            m.marks_obtained,
            m.maximum_marks,
            ROUND((m.marks_obtained / m.maximum_marks) * 100, 2) AS percentage
        FROM marks m
        INNER JOIN students s ON m.student_id = s.student_id
        INNER JOIN courses c ON m.course_id = c.course_id
        WHERE 1=1
    """
    params = []

    if student_filter.isdigit():
        sql += " AND m.student_id = %s"
        params.append(int(student_filter))

    if course_filter.isdigit():
        sql += " AND m.course_id = %s"
        params.append(int(course_filter))

    sql += " ORDER BY s.student_name ASC, c.course_code ASC"
    marks_records = db.fetch_all(sql, tuple(params))

    student_summaries = db.fetch_all(
        """
        SELECT
            s.student_id,
            s.student_name,
            s.department,
            COUNT(m.mark_id) AS subjects_count,
            COALESCE(SUM(m.marks_obtained), 0) AS total_obtained,
            COALESCE(SUM(m.maximum_marks), 0) AS total_maximum,
            ROUND(AVG((m.marks_obtained / m.maximum_marks) * 100), 2) AS avg_percentage,
            MAX(m.marks_obtained) AS best_score,
            MIN(m.marks_obtained) AS lowest_score
        FROM students s
        LEFT JOIN marks m ON s.student_id = m.student_id
        GROUP BY s.student_id, s.student_name, s.department
        ORDER BY avg_percentage DESC, s.student_name ASC
        """
    )

    students_list = db.fetch_all(
        "SELECT student_id, student_name, department FROM students ORDER BY student_name ASC"
    )
    courses_list = db.fetch_all(
        "SELECT course_id, course_code, course_name FROM courses ORDER BY course_code ASC"
    )

    return render_template(
        "marks.html",
        active_page="marks",
        marks_records=marks_records,
        student_summaries=student_summaries,
        students_list=students_list,
        courses_list=courses_list,
        student_filter=student_filter,
        course_filter=course_filter,
    )


@app.route("/marks/add", methods=["POST"])
def add_mark():
    """Insert a new mark record for a student and course."""
    cleaned, errors = validate_marks_form(request.form, require_ids=True)
    if errors:
        for err_msg in errors:
            flash(err_msg, "danger")
        return redirect(url_for("marks_page"))

    try:
        db.execute(
            """
            INSERT INTO marks (student_id, course_id, marks_obtained, maximum_marks)
            VALUES (%s, %s, %s, %s)
            """,
            (
                cleaned["student_id"],
                cleaned["course_id"],
                cleaned["marks_obtained"],
                cleaned["maximum_marks"],
            ),
        )
        flash("Mark record added successfully.", "success")
    except Error as err:
        flash(format_db_error(err, "mark"), "danger")

    return redirect(url_for("marks_page"))


@app.route("/marks/edit/<int:mark_id>", methods=["POST"])
def edit_mark(mark_id):
    """Update marks_obtained and maximum_marks for an existing mark record."""
    cleaned, errors = validate_marks_form(request.form, require_ids=False)
    if errors:
        for err_msg in errors:
            flash(err_msg, "danger")
        return redirect(url_for("marks_page"))

    try:
        result = db.execute(
            """
            UPDATE marks
            SET marks_obtained = %s,
                maximum_marks = %s
            WHERE mark_id = %s
            """,
            (cleaned["marks_obtained"], cleaned["maximum_marks"], mark_id),
        )
        if result["rowcount"] == 0:
            exists = db.fetch_one(
                "SELECT mark_id FROM marks WHERE mark_id = %s", (mark_id,)
            )
            if not exists:
                flash(f"Mark ID #{mark_id} not found.", "warning")
                return redirect(url_for("marks_page"))
        flash("Mark record updated successfully.", "success")
    except Error as err:
        flash(format_db_error(err, "mark"), "danger")

    return redirect(url_for("marks_page"))


@app.route("/marks/delete/<int:mark_id>", methods=["POST"])
def delete_mark(mark_id):
    """Delete a mark record."""
    try:
        exists = db.fetch_one("SELECT mark_id FROM marks WHERE mark_id = %s", (mark_id,))
        if not exists:
            flash(f"Mark ID #{mark_id} not found.", "warning")
            return redirect(url_for("marks_page"))

        db.execute("DELETE FROM marks WHERE mark_id = %s", (mark_id,))
        flash("Mark record deleted successfully.", "success")
    except Error as err:
        flash(format_db_error(err, "mark"), "danger")

    return redirect(url_for("marks_page"))


# ============================================================================
# 5. Performance Reports & SQL Analytics
# ============================================================================
@app.route("/reports")
def reports_page():
    """Generate analytical SQL reports: >80%, class topper, ranking, course-wise."""
    # Subquery to identify class topper(s) by highest average percentage
    toppers = db.fetch_all(
        """
        SELECT
            s.student_id,
            s.student_name,
            s.email,
            s.department,
            s.year,
            COUNT(m.mark_id) AS courses_count,
            SUM(m.marks_obtained) AS total_obtained,
            SUM(m.maximum_marks) AS total_maximum,
            ROUND(AVG((m.marks_obtained / m.maximum_marks) * 100), 2) AS avg_percentage
        FROM students s
        INNER JOIN marks m ON s.student_id = m.student_id
        GROUP BY s.student_id, s.student_name, s.email, s.department, s.year
        HAVING ROUND(AVG((m.marks_obtained / m.maximum_marks) * 100), 2) = (
            SELECT MAX(sub.avg_pct)
            FROM (
                SELECT ROUND(AVG((marks_obtained / maximum_marks) * 100), 2) AS avg_pct
                FROM marks
                GROUP BY student_id
            ) AS sub
        )
        ORDER BY total_obtained DESC
        """
    )

    # Students who scored above 80% (HAVING + GROUP BY + INNER JOIN)
    above_80 = db.fetch_all(
        """
        SELECT
            s.student_id,
            s.student_name,
            s.department,
            s.year,
            COUNT(m.mark_id) AS courses_count,
            SUM(m.marks_obtained) AS total_obtained,
            SUM(m.maximum_marks) AS total_maximum,
            ROUND(AVG((m.marks_obtained / m.maximum_marks) * 100), 2) AS avg_percentage
        FROM students s
        INNER JOIN marks m ON s.student_id = m.student_id
        GROUP BY s.student_id, s.student_name, s.department, s.year
        HAVING AVG((m.marks_obtained / m.maximum_marks) * 100) > 80
        ORDER BY avg_percentage DESC
        """
    )

    # All students ranked in descending order of average marks
    descending_ranking = db.fetch_all(
        """
        SELECT
            s.student_id,
            s.student_name,
            s.department,
            s.year,
            COUNT(m.mark_id) AS courses_count,
            COALESCE(SUM(m.marks_obtained), 0) AS total_obtained,
            COALESCE(SUM(m.maximum_marks), 0) AS total_maximum,
            ROUND(AVG((m.marks_obtained / m.maximum_marks) * 100), 2) AS avg_percentage,
            MAX(m.marks_obtained) AS highest_score,
            MIN(m.marks_obtained) AS lowest_score
        FROM students s
        LEFT JOIN marks m ON s.student_id = m.student_id
        GROUP BY s.student_id, s.student_name, s.department, s.year
        ORDER BY (COUNT(m.mark_id) = 0) ASC, avg_percentage DESC, s.student_name ASC
        """
    )

    # Course-wise performance report (LEFT JOIN + COUNT, SUM, AVG, MAX, MIN)
    course_reports = db.fetch_all(
        """
        SELECT
            c.course_id,
            c.course_code,
            c.course_name,
            c.credits,
            COUNT(m.mark_id) AS students_graded,
            ROUND(AVG((m.marks_obtained / m.maximum_marks) * 100), 2) AS avg_percentage,
            MAX(m.marks_obtained) AS max_marks,
            MIN(m.marks_obtained) AS min_marks,
            COALESCE(SUM(m.marks_obtained), 0) AS sum_marks
        FROM courses c
        LEFT JOIN marks m ON c.course_id = m.course_id
        GROUP BY c.course_id, c.course_code, c.course_name, c.credits
        ORDER BY avg_percentage DESC, c.course_code ASC
        """
    )

    # Ungraded students using LEFT JOIN + WHERE IS NULL
    ungraded_students = db.fetch_all(
        """
        SELECT s.student_id, s.student_name, s.department, s.year, s.email
        FROM students s
        LEFT JOIN marks m ON s.student_id = m.student_id
        WHERE m.mark_id IS NULL
        ORDER BY s.student_id ASC
        """
    )

    return render_template(
        "reports.html",
        active_page="reports",
        toppers=toppers,
        above_80=above_80,
        descending_ranking=descending_ranking,
        course_reports=course_reports,
        ungraded_students=ungraded_students,
    )


# ============================================================================
# Error Handlers
# ============================================================================
@app.route("/health")
def health_check():
    """Verify Flask and MySQL database connectivity."""
    try:
        row = db.fetch_one("SELECT DATABASE() AS db_name, 1 AS ok")
        return jsonify({"status": "ok", "database": row["db_name"]}), 200
    except Error as err:
        return jsonify({"status": "error", "message": str(err)}), 500


@app.errorhandler(Error)
def handle_mysql_error(err):
    """Render a clear diagnostic page when MySQL connection or query fails."""
    hint = (
        f"MySQL Error ({err.errno}): {err.msg}. "
        "Verify MySQL is running, check your .env credentials, and run 'python init_db.py'."
    )
    return render_template("error.html", code=500, message=hint), 500


@app.errorhandler(404)
def page_not_found(error):
    """Render a clean 404 page."""
    return render_template("error.html", code=404, message="Page not found."), 404


@app.errorhandler(500)
def internal_server_error(error):
    """Render a helpful 500 page when database or server issues occur."""
    return (
        render_template(
            "error.html",
            code=500,
            message="An internal or database error occurred. Please check your MySQL connection settings.",
        ),
        500,
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=Config.DEBUG)
