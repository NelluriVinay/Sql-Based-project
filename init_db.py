"""Helper script to initialize the MySQL database from student_management.sql."""

from pathlib import Path
import mysql.connector
from mysql.connector import Error
from config import Config


def initialize_database():
    """Read student_management.sql and execute each statement against MySQL."""
    sql_path = Path(__file__).parent / "student_management.sql"
    if not sql_path.exists():
        raise FileNotFoundError(f"SQL file not found: {sql_path}")

    sql_script = sql_path.read_text(encoding="utf-8")

    # Strip full-line comments before splitting on semicolons
    cleaned_lines = [
        line for line in sql_script.splitlines() if not line.strip().startswith("--")
    ]
    statements = [
        stmt.strip() for stmt in "\n".join(cleaned_lines).split(";") if stmt.strip()
    ]

    conn = None
    try:
        conn = mysql.connector.connect(
            host=Config.MYSQL_HOST,
            port=Config.MYSQL_PORT,
            user=Config.MYSQL_USER,
            password=Config.MYSQL_PASSWORD,
        )
        cursor = conn.cursor()
        for stmt in statements:
            cursor.execute(stmt)
        conn.commit()
        cursor.close()
        print("Database 'student_management_db' initialized successfully with sample data.")
    except Error as err:
        print(f"MySQL Error: {err}")
        raise
    finally:
        if conn is not None and conn.is_connected():
            conn.close()


if __name__ == "__main__":
    initialize_database()
