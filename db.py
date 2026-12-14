"""Flask-MySQL Connector wrapper for managing MySQL connections and parameterized queries."""

from contextlib import contextmanager
from flask import current_app, g
import mysql.connector
from mysql.connector import Error


class FlaskMySQLConnector:
    """Lightweight Flask extension wrapping mysql-connector-python."""

    def __init__(self, app=None):
        self.app = app
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        """Register teardown handler with the Flask application."""
        app.teardown_appcontext(self.close_connection)

    def get_connection(self):
        """Return a per-request MySQL connection stored on Flask's `g` object."""
        if "mysql_conn" not in g or not g.mysql_conn.is_connected():
            g.mysql_conn = mysql.connector.connect(
                host=current_app.config["MYSQL_HOST"],
                port=current_app.config["MYSQL_PORT"],
                user=current_app.config["MYSQL_USER"],
                password=current_app.config["MYSQL_PASSWORD"],
                database=current_app.config["MYSQL_DATABASE"],
                autocommit=False,
            )
        return g.mysql_conn

    @staticmethod
    def close_connection(exception=None):
        """Close the MySQL connection at the end of the request context."""
        conn = g.pop("mysql_conn", None)
        if conn is not None and conn.is_connected():
            conn.close()

    @contextmanager
    def cursor(self, dictionary=True):
        """Context manager providing a cursor with automatic commit/rollback."""
        conn = self.get_connection()
        cur = conn.cursor(dictionary=dictionary)
        try:
            yield cur
            conn.commit()
        except Error:
            conn.rollback()
            raise
        finally:
            cur.close()

    def fetch_all(self, query, params=None):
        """Execute a parameterized SELECT query and return all rows."""
        with self.cursor(dictionary=True) as cur:
            cur.execute(query, params or ())
            return cur.fetchall()

    def fetch_one(self, query, params=None):
        """Execute a parameterized SELECT query and return a single row."""
        with self.cursor(dictionary=True) as cur:
            cur.execute(query, params or ())
            return cur.fetchone()

    def execute(self, query, params=None):
        """Execute a parameterized INSERT, UPDATE, or DELETE query and return affected info."""
        with self.cursor(dictionary=True) as cur:
            cur.execute(query, params or ())
            return {
                "rowcount": cur.rowcount,
                "lastrowid": cur.lastrowid,
            }


db = FlaskMySQLConnector()
