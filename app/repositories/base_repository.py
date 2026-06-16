from contextlib import contextmanager
from typing import Any, Iterator, Optional

from mysql.connector import Error
from mysql.connector.connection import MySQLConnection

from app.core.database import Database, DatabaseError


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


def get_field(source: Any, field_name: str, default: Any = None) -> Any:
    if isinstance(source, dict):
        return source.get(field_name, default)
    return getattr(source, field_name, default)
