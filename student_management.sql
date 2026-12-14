-- ============================================================================
-- Student Management System - MySQL Database Script
-- File: student_management.sql
-- Description: Creates the database, tables, constraints, and sample data
--              (12 students, 6 courses, 36 marks records).
-- ============================================================================

CREATE DATABASE IF NOT EXISTS student_management_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE student_management_db;

-- Drop existing tables in reverse dependency order for clean re-initialization
DROP TABLE IF EXISTS marks;
DROP TABLE IF EXISTS courses;
DROP TABLE IF EXISTS students;

-- ============================================================================
-- 1. Students Table
-- ============================================================================
CREATE TABLE students (
    student_id INT AUTO_INCREMENT PRIMARY KEY,
    student_name VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    phone VARCHAR(20) NOT NULL,
    department VARCHAR(80) NOT NULL,
    year INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_student_year CHECK (year BETWEEN 1 AND 4)
) ENGINE=InnoDB;

-- ============================================================================
-- 2. Courses Table
-- ============================================================================
CREATE TABLE courses (
    course_id INT AUTO_INCREMENT PRIMARY KEY,
    course_name VARCHAR(120) NOT NULL,
    course_code VARCHAR(20) NOT NULL UNIQUE,
    credits INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_course_credits CHECK (credits BETWEEN 1 AND 10)
) ENGINE=InnoDB;

-- ============================================================================
-- 3. Marks Table
-- ============================================================================
CREATE TABLE marks (
    mark_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    course_id INT NOT NULL,
    marks_obtained DECIMAL(5,2) NOT NULL,
    maximum_marks DECIMAL(5,2) NOT NULL DEFAULT 100.00,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_marks_student
        FOREIGN KEY (student_id) REFERENCES students(student_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT fk_marks_course
        FOREIGN KEY (course_id) REFERENCES courses(course_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT uq_student_course UNIQUE (student_id, course_id),
    CONSTRAINT chk_marks_non_negative CHECK (marks_obtained >= 0),
    CONSTRAINT chk_max_marks_positive CHECK (maximum_marks > 0),
    CONSTRAINT chk_marks_within_max CHECK (marks_obtained <= maximum_marks)
) ENGINE=InnoDB;

-- Helpful indexes for search and joins
CREATE INDEX idx_students_name ON students(student_name);
CREATE INDEX idx_students_department ON students(department);
CREATE INDEX idx_marks_student ON marks(student_id);
CREATE INDEX idx_marks_course ON marks(course_id);

-- ============================================================================
-- Sample Data: 12 Students
-- ============================================================================
INSERT INTO students (student_name, email, phone, department, year) VALUES
('Aarav Sharma',      'aarav.sharma@university.edu',      '9876543210', 'Computer Science',       3),
('Priya Nair',        'priya.nair@university.edu',        '9876543211', 'Computer Science',       3),
('Rohan Verma',       'rohan.verma@university.edu',       '9876543212', 'Information Technology', 2),
('Ananya Iyer',       'ananya.iyer@university.edu',       '9876543213', 'Computer Science',       4),
('Vikram Patel',      'vikram.patel@university.edu',      '9876543214', 'Electronics',            2),
('Sneha Kulkarni',    'sneha.kulkarni@university.edu',    '9876543215', 'Information Technology', 3),
('Kabir Mehta',       'kabir.mehta@university.edu',       '9876543216', 'Data Science',           4),
('Diya Chatterjee',   'diya.chatterjee@university.edu',   '9876543217', 'Data Science',           1),
('Aditya Reddy',      'aditya.reddy@university.edu',      '9876543218', 'Computer Science',       2),
('Meera Krishnan',    'meera.krishnan@university.edu',    '9876543219', 'Electronics',            3),
('Siddharth Joshi',   'siddharth.joshi@university.edu',   '9876543220', 'Information Technology', 1),
('Nandini Rao',       'nandini.rao@university.edu',       '9876543221', 'Data Science',           2);

-- ============================================================================
-- Sample Data: 6 Courses
-- ============================================================================
INSERT INTO courses (course_name, course_code, credits) VALUES
('Database Management Systems', 'CS301', 4),
('Data Structures & Algorithms', 'CS201', 4),
('Operating Systems',           'CS302', 3),
('Computer Networks',           'CS303', 3),
('Web Application Development', 'IT204', 3),
('Python for Data Analytics',   'DS202', 4);

-- ============================================================================
-- Sample Data: 36 Marks Records
-- Note: Student 12 (Nandini Rao) intentionally has no marks yet to demonstrate
--       LEFT JOIN queries showing ungraded students.
-- ============================================================================
INSERT INTO marks (student_id, course_id, marks_obtained, maximum_marks) VALUES
-- Aarav Sharma (ID 1) - High performer (~88.75%)
(1, 1, 91.00, 100.00),
(1, 2, 88.00, 100.00),
(1, 3, 86.00, 100.00),
(1, 4, 90.00, 100.00),

-- Priya Nair (ID 2) - Class Topper (~94.50%)
(2, 1, 96.00, 100.00),
(2, 2, 94.00, 100.00),
(2, 3, 93.00, 100.00),
(2, 5, 95.00, 100.00),

-- Rohan Verma (ID 3) - Average (~71.67%)
(3, 1, 74.00, 100.00),
(3, 2, 68.00, 100.00),
(3, 5, 73.00, 100.00),

-- Ananya Iyer (ID 4) - Above 80% (~85.75%)
(4, 1, 89.00, 100.00),
(4, 3, 84.00, 100.00),
(4, 4, 82.00, 100.00),
(4, 6, 88.00, 100.00),

-- Vikram Patel (ID 5) - Needs improvement (~58.00%)
(5, 2, 55.00, 100.00),
(5, 3, 61.00, 100.00),
(5, 4, 58.00, 100.00),

-- Sneha Kulkarni (ID 6) - Above 80% (~82.33%)
(6, 1, 85.00, 100.00),
(6, 5, 84.00, 100.00),
(6, 6, 78.00, 100.00),

-- Kabir Mehta (ID 7) - Strong performer (~87.00%)
(7, 1, 86.00, 100.00),
(7, 2, 89.00, 100.00),
(7, 6, 86.00, 100.00),

-- Diya Chatterjee (ID 8) - Good (~76.67%)
(8, 2, 79.00, 100.00),
(8, 5, 74.00, 100.00),
(8, 6, 77.00, 100.00),

-- Aditya Reddy (ID 9) - Moderate (~65.67%)
(9, 1, 64.00, 100.00),
(9, 2, 69.00, 100.00),
(9, 3, 64.00, 100.00),

-- Meera Krishnan (ID 10) - Good (~79.33%)
(10, 3, 81.00, 100.00),
(10, 4, 78.00, 100.00),
(10, 5, 79.00, 100.00),

-- Siddharth Joshi (ID 11) - Low/Borderline (~50.67%)
(11, 1, 52.00, 100.00),
(11, 4, 48.00, 100.00),
(11, 5, 52.00, 100.00);
