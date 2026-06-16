from contextlib import contextmanager
from typing import Any, Iterator

# pyrefly: ignore [missing-import]
import mysql.connector
# pyrefly: ignore [missing-import]
from mysql.connector import Error
# pyrefly: ignore [missing-import]
from mysql.connector.connection import MySQLConnection

from config import settings


class DatabaseError(RuntimeError):
    """Raised when database connection or query execution fails."""


class Database:
    @staticmethod
    def get_connection() -> MySQLConnection:
        try:
            return mysql.connector.connect(
                host=settings.DB_HOST,
                user=settings.DB_USER,
                password=settings.DB_PASSWORD,
                database=settings.DB_NAME,
                port=settings.DB_PORT,
                autocommit=False,
            )
        except Error as exc:
            raise DatabaseError(f"Cannot connect to MySQL: {exc}") from exc

    @staticmethod
    def ensure_schema() -> None:
        with Database.cursor() as cursor:
            cursor.execute(
                """
                SELECT COUNT(*) AS total
                FROM INFORMATION_SCHEMA.COLUMNS
                WHERE TABLE_SCHEMA = DATABASE()
                  AND TABLE_NAME = 'invoices'
                  AND COLUMN_NAME = 'status'
                """
            )
            row = cursor.fetchone()
            if row and int(row.get("total", 0) or 0) == 0:
                cursor.execute(
                    """
                    ALTER TABLE invoices
                    ADD COLUMN status ENUM('pending','paid','cancelled')
                    NOT NULL DEFAULT 'paid'
                    AFTER payment_method
                    """
                )

    @staticmethod
    @contextmanager
    def connection() -> Iterator[MySQLConnection]:
        conn = Database.get_connection()
        try:
            yield conn
        finally:
            if conn.is_connected():
                conn.close()

    @staticmethod
    @contextmanager
    def cursor(dictionary: bool = True) -> Iterator[Any]:
        with Database.connection() as conn:
            cursor = conn.cursor(dictionary=dictionary)
            try:
                yield cursor
                conn.commit()
            except Error as exc:
                conn.rollback()
                raise DatabaseError(f"Database query failed: {exc}") from exc
            finally:
                cursor.close()

    @staticmethod
    @contextmanager
    def transaction() -> Iterator[MySQLConnection]:
        conn = Database.get_connection()
        try:
            conn.start_transaction()
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            if conn.is_connected():
                conn.close()
