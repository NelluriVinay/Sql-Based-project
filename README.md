# Student Management System Using SQL

A beginner-friendly, full-stack **Student Management System** built with **Python Flask**, **MySQL**, and a clean **blue-and-white academic dashboard** (HTML, CSS, JavaScript). Designed as a practical SQL portfolio project demonstrating relational database design, parameterized queries, CRUD operations, joins, subqueries, and aggregate analytics.

---

## 1. Project Introduction

Educational institutions rely on structured relational databases to manage student profiles, course enrollments, and examination marks accurately. This project implements a complete web-based Student Management System backed by MySQL, allowing administrators or instructors to manage students, courses, and subject-wise marks while generating real-time academic performance reports.

## 2. Problem Statement

Managing student records and examination scores in scattered spreadsheets leads to:
- Data redundancy and inconsistent student or course details.
- Risk of invalid data (such as marks exceeding maximum limits or duplicate subject entries).
- Time-consuming manual calculation of totals, averages, grades, toppers, and course-wise reports.

A normalized relational SQL database paired with an intuitive web dashboard eliminates these issues by enforcing constraints at the database level and automating calculations through SQL queries.

## 3. Project Objectives

- Design a normalized 3-table MySQL relational database (`students`, `courses`, `marks`) with primary keys, foreign keys, `UNIQUE`, and `CHECK` constraints.
- Implement full **CRUD** (Create, Read, Update, Delete) operations for Students, Courses, and Marks.
- Prevent SQL injection by using **parameterized SQL queries** (`%s` placeholders) via MySQL Connector.
- Validate user inputs on both the client side and server side with user-friendly error handling.
- Demonstrate core and intermediate SQL concepts (`CREATE`, `INSERT`, `SELECT`, `UPDATE`, `DELETE`, `WHERE`, `ORDER BY`, `GROUP BY`, `HAVING`, `INNER JOIN`, `LEFT JOIN`, Subqueries, `COUNT`, `SUM`, `AVG`, `MAX`, `MIN`).
- Deliver a responsive, clean academic UI ready for GitHub portfolio presentation.

## 4. Technology Stack

| Layer | Technology |
| :--- | :--- |
| **Frontend** | HTML5, CSS3 (Custom Responsive Academic Theme), Vanilla JavaScript |
| **Backend** | Python 3, Flask 3.1 |
| **Database** | MySQL 8.0+ |
| **DB Connectivity** | Flask-MySQL Connector wrapper (`db.py` powered by `mysql-connector-python`) |
| **Configuration** | `python-dotenv` (`.env` environment variables) |

---

## 5. Project Structure

```text
SQL BAASED PROJECT/
├── app.py                    # Flask routes, input validation, error handling & SQL queries
├── config.py                 # Environment-based Flask & MySQL configuration
├── db.py                     # FlaskMySQLConnector extension & parameterized query helpers
├── init_db.py                # Python helper to initialize DB & seed sample data
├── student_management.sql    # Complete MySQL schema + 12 students, 6 courses, 36 marks
├── requirements.txt          # Python package dependencies
├── .env.example              # Sample environment variable configuration
├── .gitignore                # Git ignore rules
├── static/
│   ├── css/
│   │   └── style.css         # Responsive blue-and-white academic dashboard stylesheet
│   └── js/
│       └── main.js           # Modals, AJAX student profile view, form validation, tabs
└── templates/
    ├── base.html             # Sidebar navigation, topbar, flash alerts & shared modals
    ├── dashboard.html        # KPI stats, top performers, department breakdown, recent marks
    ├── students.html         # Student CRUD + search by name/ID/email & department filter
    ├── courses.html          # Course CRUD + enrollment & score summaries
    ├── marks.html            # Marks CRUD + student totals, averages & grades
    ├── reports.html          # Class topper, >80% list, ranking, course reports, SQL showcase
    └── error.html            # Clean 404 / 500 error page
```

---

## 6. Database Schema

Database name: **`student_management_db`**

### Table 1: `students`
| Column | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `student_id` | `INT` | `PRIMARY KEY`, `AUTO_INCREMENT` | Unique student identifier |
| `student_name` | `VARCHAR(100)` | `NOT NULL` | Full name of the student |
| `email` | `VARCHAR(120)` | `NOT NULL`, `UNIQUE` | Institutional email address |
| `phone` | `VARCHAR(20)` | `NOT NULL` | Contact phone number |
| `department` | `VARCHAR(80)` | `NOT NULL` | Academic department |
| `year` | `INT` | `NOT NULL`, `CHECK (year BETWEEN 1 AND 4)` | Current year of study (1–4) |
| `created_at` | `TIMESTAMP` | `DEFAULT CURRENT_TIMESTAMP` | Record creation timestamp |

### Table 2: `courses`
| Column | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `course_id` | `INT` | `PRIMARY KEY`, `AUTO_INCREMENT` | Unique course identifier |
| `course_name` | `VARCHAR(120)` | `NOT NULL` | Subject / course title |
| `course_code` | `VARCHAR(20)` | `NOT NULL`, `UNIQUE` | Unique code (e.g., `CS301`) |
| `credits` | `INT` | `NOT NULL`, `CHECK (credits BETWEEN 1 AND 10)` | Course credit hours |
| `created_at` | `TIMESTAMP` | `DEFAULT CURRENT_TIMESTAMP` | Record creation timestamp |

### Table 3: `marks`
| Column | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `mark_id` | `INT` | `PRIMARY KEY`, `AUTO_INCREMENT` | Unique mark record ID |
| `student_id` | `INT` | `NOT NULL`, `FOREIGN KEY -> students(student_id) ON DELETE CASCADE` | References student |
| `course_id` | `INT` | `NOT NULL`, `FOREIGN KEY -> courses(course_id) ON DELETE CASCADE` | References course |
| `marks_obtained` | `DECIMAL(5,2)` | `NOT NULL`, `CHECK (marks_obtained >= 0)` | Score achieved |
| `maximum_marks` | `DECIMAL(5,2)` | `NOT NULL`, `DEFAULT 100.00`, `CHECK (maximum_marks > 0)` | Maximum possible score |
| `updated_at` | `TIMESTAMP` | `DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP` | Last updated timestamp |
| *Table Constraints* | — | `UNIQUE (student_id, course_id)`, `CHECK (marks_obtained <= maximum_marks)` | Prevents duplicate course marks per student |

---

## 7. ER Diagram

```mermaid
erDiagram
    STUDENTS ||--o{ MARKS : earns
    COURSES ||--o{ MARKS : evaluated_in

    STUDENTS {
        int student_id PK
        varchar student_name
        varchar email UK
        varchar phone
        varchar department
        int year
        timestamp created_at
    }

    COURSES {
        int course_id PK
        varchar course_name
        varchar course_code UK
        int credits
        timestamp created_at
    }

    MARKS {
        int mark_id PK
        int student_id FK
        int course_id FK
        decimal marks_obtained
        decimal maximum_marks
        timestamp updated_at
    }
```

**Relationships:**
- One **Student** can have many **Marks** records (`1:N`).
- One **Course** can have many **Marks** records (`1:N`).
- Together, `marks` resolves the **Many-to-Many (`M:N`)** relationship between `students` and `courses`, enforcing one unique mark entry per `(student_id, course_id)` pair.

---

## 8. SQL Concepts & Queries Used

### 1. Dashboard Summary (`COUNT`, `AVG`, `MAX`, `MIN`, Subqueries)
```sql
SELECT
    (SELECT COUNT(*) FROM students) AS total_students,
    (SELECT COUNT(*) FROM courses) AS total_courses,
    (SELECT COUNT(*) FROM marks) AS total_marks,
    COALESCE(ROUND(AVG((marks_obtained / maximum_marks) * 100), 2), 0) AS overall_avg,
    COALESCE(MAX(marks_obtained), 0) AS highest_mark,
    COALESCE(MIN(marks_obtained), 0) AS lowest_mark
FROM marks;
```

### 2. Search Students by Name or ID (`SELECT`, `WHERE`, `LEFT JOIN`, `GROUP BY`, `ORDER BY`)
```sql
SELECT
    s.student_id, s.student_name, s.email, s.phone, s.department, s.year,
    COUNT(m.mark_id) AS courses_taken,
    ROUND(AVG((m.marks_obtained / m.maximum_marks) * 100), 2) AS avg_percentage
FROM students s
LEFT JOIN marks m ON s.student_id = m.student_id
WHERE (s.student_id = %s OR s.student_name LIKE %s)
GROUP BY s.student_id, s.student_name, s.email, s.phone, s.department, s.year
ORDER BY s.student_id ASC;
```

### 3. Insert, Update & Delete (`INSERT`, `UPDATE`, `DELETE`)
```sql
INSERT INTO students (student_name, email, phone, department, year)
VALUES (%s, %s, %s, %s, %s);

UPDATE marks
SET marks_obtained = %s, maximum_marks = %s
WHERE mark_id = %s;

DELETE FROM courses
WHERE course_id = %s;
```

### 4. Students Scoring Above 80% (`INNER JOIN`, `GROUP BY`, `HAVING`, `ORDER BY`)
```sql
SELECT
    s.student_id, s.student_name, s.department, s.year,
    COUNT(m.mark_id) AS courses_count,
    SUM(m.marks_obtained) AS total_obtained,
    SUM(m.maximum_marks) AS total_maximum,
    ROUND(AVG((m.marks_obtained / m.maximum_marks) * 100), 2) AS avg_percentage
FROM students s
INNER JOIN marks m ON s.student_id = m.student_id
GROUP BY s.student_id, s.student_name, s.department, s.year
HAVING AVG((m.marks_obtained / m.maximum_marks) * 100) > 80
ORDER BY avg_percentage DESC;
```

### 5. Identify Class Topper (`Subquery` + `HAVING` + `MAX`)
```sql
SELECT
    s.student_id, s.student_name, s.department, s.year,
    COUNT(m.mark_id) AS courses_count,
    SUM(m.marks_obtained) AS total_obtained,
    SUM(m.maximum_marks) AS total_maximum,
    ROUND(AVG((m.marks_obtained / m.maximum_marks) * 100), 2) AS avg_percentage
FROM students s
INNER JOIN marks m ON s.student_id = m.student_id
GROUP BY s.student_id, s.student_name, s.department, s.year
HAVING ROUND(AVG((m.marks_obtained / m.maximum_marks) * 100), 2) = (
    SELECT MAX(sub.avg_pct)
    FROM (
        SELECT ROUND(AVG((marks_obtained / maximum_marks) * 100), 2) AS avg_pct
        FROM marks
        GROUP BY student_id
    ) AS sub
);
```

### 6. Course-wise Performance Report (`LEFT JOIN`, `COUNT`, `SUM`, `AVG`, `MAX`, `MIN`)
```sql
SELECT
    c.course_id, c.course_code, c.course_name, c.credits,
    COUNT(m.mark_id) AS students_graded,
    ROUND(AVG((m.marks_obtained / m.maximum_marks) * 100), 2) AS avg_percentage,
    MAX(m.marks_obtained) AS max_marks,
    MIN(m.marks_obtained) AS min_marks,
    COALESCE(SUM(m.marks_obtained), 0) AS sum_marks
FROM courses c
LEFT JOIN marks m ON c.course_id = m.course_id
GROUP BY c.course_id, c.course_code, c.course_name, c.credits
ORDER BY avg_percentage DESC, c.course_code ASC;
```

### 7. Ungraded Students (`LEFT JOIN` + `IS NULL`)
```sql
SELECT s.student_id, s.student_name, s.department, s.year, s.email
FROM students s
LEFT JOIN marks m ON s.student_id = m.student_id
WHERE m.mark_id IS NULL
ORDER BY s.student_id ASC;
```

---

## 9. Installation & Local Setup Instructions

### Prerequisites
- **Python 3.10+** installed and on `PATH`
- **MySQL Server 8.0+** running locally (e.g., MySQL Community Server, XAMPP, or Laragon)

### Step 1: Clone or Download the Repository
```bash
git clone https://github.com/your-username/student-management-system-sql.git
cd student-management-system-sql
```

### Step 2: Create a Virtual Environment & Install Dependencies
**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Step 3: Configure Environment Variables
Copy `.env.example` to `.env` and update your MySQL credentials:
```powershell
Copy-Item .env.example .env
```
Edit `.env`:
```env
FLASK_SECRET_KEY=replace-with-a-random-secret-key
FLASK_DEBUG=True
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=student_management_db
```

### Step 4: Initialize the MySQL Database & Sample Data
You can initialize the database using **either** method below:

**Option A — Using the Python helper script (Recommended):**
```bash
python init_db.py
```

**Option B — Using the MySQL CLI directly:**
```bash
mysql -u root -p < student_management.sql
```

This creates `student_management_db` with **12 sample students**, **6 courses**, and **36 marks records**.

### Step 5: Run the Flask Application
```bash
python app.py
```
Open your browser and visit: **http://127.0.0.1:5000**

---

## 10. Screenshots

> Add screenshots of your running application to a `screenshots/` folder before pushing to GitHub:

| Screen | Description |
| :--- | :--- |
| `screenshots/dashboard.png` | Academic Dashboard showing KPI cards, Top-Performing Students, and Department Overview |
| `screenshots/students.png` | Student Management directory with search, department filter, and Add/Edit/View modals |
| `screenshots/courses.png` | Course Management table with enrolled counts and average/high/low scores |
| `screenshots/marks.png` | Marks & Grade Management with subject-wise scores and student totals/averages |
| `screenshots/reports.png` | Performance Reports displaying Class Topper, >80% Achievers, Leaderboard & SQL Showcase |

---

## 11. Expected Outputs (With Default Sample Data)

When initialized with `student_management.sql`, the application produces the following verified metrics:

- **Dashboard KPIs:**
  - **Total Students:** `12`
  - **Total Courses:** `6`
  - **Total Marks Records:** `36`
  - **Overall Average:** `77.50%` (Highest mark: `96.00`, Lowest mark: `48.00`)
- **Class Topper (Subquery):**
  - **Priya Nair** (`#2`, Computer Science, Year 3) — **94.50%** (`378.00 / 400.00` across 4 courses)
- **Students Scoring Above 80% (`HAVING`):**
  1. Priya Nair — `94.50%` (Grade `A+`)
  2. Aarav Sharma — `88.75%` (Grade `A`)
  3. Kabir Mehta — `87.00%` (Grade `A`)
  4. Ananya Iyer — `85.75%` (Grade `A`)
  5. Sneha Kulkarni — `82.33%` (Grade `A`)
- **Ungraded Student (`LEFT JOIN ... WHERE IS NULL`):**
  - **Nandini Rao** (`#12`, Data Science, Year 2) appears in the Ungraded Students tab until marks are entered.

---

## License

This project is open-source and available under the [MIT License](https://opensource.org/licenses/MIT).
