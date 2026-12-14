"""Application configuration loaded from environment variables."""

import os

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass


class Config:
    """Configuration class for Flask and MySQL connection settings."""

    SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "dev-student-mgmt-secret-key")
    DEBUG = os.getenv("FLASK_DEBUG", "True").lower() in ("1", "true", "yes")

    MYSQL_HOST = os.getenv("MYSQL_HOST", "127.0.0.1")
    MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
    MYSQL_USER = os.getenv("MYSQL_USER", "root")
    MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
    MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "student_management_db")
