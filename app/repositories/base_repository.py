from contextlib import contextmanager
from typing import Any, Callable, Iterator, Optional, TypeVar

from mysql.connector import Error
from mysql.connector.connection import MySQLConnection

from app.core.database import Database, DatabaseError


T = TypeVar("T")


class BaseRepository:
    def __init__(self, connection: Optional[MySQLConnection] = None):
        self.connection = connection

    @contextmanager
    def _cursor(self, dictionary: bool = True) -> Iterator[Any]:
        if self.connection is not None:
            cursor = self.connection.cursor(dictionary=dictionary)
            try:
                yield cursor
            except Error as exc:
                raise DatabaseError(f"Database query failed: {exc}") from exc
            finally:
                cursor.close()
            return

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

    def _fetch_one(
        self,
        query: str,
        params: tuple = (),
        mapper: Callable[[dict], T] | None = None,
    ) -> Optional[T]:
        """Execute *query* and return a single mapped row or ``None``."""
        with self._cursor() as cursor:
            cursor.execute(query, params)
            row = cursor.fetchone()
            if row is None:
                return None
            return mapper(row) if mapper else row

    def _fetch_all(
        self,
        query: str,
        params: tuple = (),
        mapper: Callable[[dict], T] | None = None,
    ) -> list[T]:
        """Execute *query* and return all rows mapped via *mapper*."""
        with self._cursor() as cursor:
            cursor.execute(query, params)
            rows = cursor.fetchall()
            if mapper:
                return [mapper(row) for row in rows]
            return rows

    def _count(self, query: str, params: tuple = ()) -> int:
        """Execute a COUNT query and return the integer result."""
        with self._cursor() as cursor:
            cursor.execute(query, params)
            row = cursor.fetchone()
            return int(row["total"]) if row else 0


def get_field(source: Any, field_name: str, default: Any = None) -> Any:
    if isinstance(source, dict):
        return source.get(field_name, default)
    return getattr(source, field_name, default)
