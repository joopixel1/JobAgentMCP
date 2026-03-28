import logging
import sqlite3
import threading
from pathlib import Path
from typing import Any


class _ThreadLocal(threading.local):
    connections: dict[str, sqlite3.Connection]


class SQLiteConnectionManager:
    """
    SQLite connection manager with thread-local cached connections.

    Designed for apps that may use multiple threads. Each thread gets its own
    SQLite connection, which is required for SQLite safety in threaded usage.

    ---------------------------------------------------------------------------
    Helper Summary
    ---------------------------------------------------------------------------
    • insert_one(sql, params)   → Execute an INSERT and return lastrowid as str
    • select_one(sql, params)   → Execute a SELECT returning one row as dict/None
    • select_all(sql, params)   → Execute a SELECT returning many rows as list[dict]
    • execute(sql, params)      → Execute a non-returning SQL statement
    • execute_script(sql_script)→ Execute a SQL script
    • get_connection()          → Get the current thread's cached connection
    • close_connection()        → Close current thread's cached connection
    """

    def __init__(self, db_path: str | Path) -> None:
        self._local = _ThreadLocal()
        self.logger = logging.getLogger(__name__)
        self.db_path = str(db_path)
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)

    def get_db_path(self) -> str:
        """Return the database file path."""
        return self.db_path

    def get_connection(self) -> sqlite3.Connection:
        """
        Get a thread-local cached SQLite connection.

        Returns:
            sqlite3.Connection configured with WAL mode and sqlite3.Row factory.
        """
        if not hasattr(self._local, "connections"):
            self._local.connections = {}

        conn = self._local.connections.get(self.db_path)
        if conn is not None:
            try:
                conn.execute("SELECT 1")
                return conn
            except sqlite3.Error:
                pass

        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA busy_timeout=10000")
        conn.execute("PRAGMA foreign_keys=ON")
        conn.row_factory = sqlite3.Row

        self._local.connections[self.db_path] = conn
        return conn

    def close_connection(self) -> None:
        """Close the cached connection for the current thread."""
        if hasattr(self._local, "connections"):
            conn = self._local.connections.pop(self.db_path, None)
            if conn is not None:
                conn.close()

    def insert_one(self, sql: str, params: tuple[Any, ...] = ()) -> int | None:
        """
        Execute an INSERT statement and return the inserted row id.

        For SQLite, this returns cursor.lastrowid instead of a RETURNING value.
        """
        conn = self.get_connection()
        try:
            cur = conn.execute(sql, params)
            conn.commit()
            return cur.lastrowid
        except Exception as e:
            conn.rollback()
            self._log_db_exception(e, sql)
            raise

    def select_one(self, sql: str, params: tuple[Any, ...] = ()) -> dict[str, Any] | None:
        """Execute a SELECT query and return one row as a dict, or None."""
        conn = self.get_connection()
        try:
            row = conn.execute(sql, params).fetchone()
            return dict(row) if row is not None else None
        except Exception as e:
            self._log_db_exception(e, sql)
            raise

    def select_all(self, sql: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
        """Execute a SELECT query and return all rows as a list of dicts."""
        conn = self.get_connection()
        try:
            rows = conn.execute(sql, params).fetchall()
            return [dict(row) for row in rows]
        except Exception as e:
            self._log_db_exception(e, sql)
            raise

    def delete_one(self, sql: str, params: tuple[Any, ...] = ()) -> int:
        """Execute a DELETE and return number of rows affected."""
        conn = self.get_connection()
        try:
            cur = conn.execute(sql, params)
            conn.commit()
            return cur.rowcount
        except Exception as e:
            conn.rollback()
            self._log_db_exception(e, sql)
            raise

    def delete_all(self, sql: str, params: tuple[Any, ...] = ()) -> int:
        """Execute a DELETE affecting multiple rows and return count."""
        conn = self.get_connection()
        try:
            cur = conn.execute(sql, params)
            conn.commit()
            return cur.rowcount
        except Exception as e:
            conn.rollback()
            self._log_db_exception(e, sql)
            raise

    def execute(self, sql: str, params: tuple[Any, ...] = ()) -> None:
        """Execute a non-returning SQL statement such as UPDATE, DELETE, or DDL."""
        conn = self.get_connection()
        try:
            conn.execute(sql, params)
            conn.commit()
        except Exception as e:
            conn.rollback()
            self._log_db_exception(e, sql)
            raise

    def execute_script(self, sql_script: str) -> None:
        """Execute a multi-statement SQL script."""
        conn = self.get_connection()
        try:
            conn.executescript(sql_script)
            conn.commit()
        except Exception as e:
            conn.rollback()
            self._log_db_exception(e, sql_script)
            raise

    def _log_db_exception(self, exception: Exception, sql: str) -> None:
        """Log database exceptions consistently for debugging."""
        self.logger.debug(f"SQL: {sql}")
        self.logger.exception(f"[SQLite Exception] {exception}")
