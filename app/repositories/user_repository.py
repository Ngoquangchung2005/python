from typing import Optional

from app.models.user import User
from app.repositories.base_repository import BaseRepository


class UserRepository(BaseRepository):
    @staticmethod
    def _map_user(row: dict) -> User:
        return User(
            id=row["id"],
            username=row["username"],
            password=row["password"],
            full_name=row["full_name"],
            role=row["role"],
            created_at=row.get("created_at"),
            email=row.get("email"),
        )

    def find_by_username(self, username: str) -> Optional[User]:
        query = """
            SELECT id, username, password, full_name, email, role, created_at
            FROM users
            WHERE username = %s OR email = %s
            LIMIT 1
        """
        return self._fetch_one(query, (username, username), self._map_user)

    def find_by_email(self, email: str) -> Optional[User]:
        query = """
            SELECT id, username, password, full_name, email, role, created_at
            FROM users
            WHERE email = %s
            LIMIT 1
        """
        return self._fetch_one(query, (email,), self._map_user)

    def get_user_by_id(self, user_id: int) -> Optional[User]:
        query = """
            SELECT id, username, password, full_name, email, role, created_at
            FROM users
            WHERE id = %s
            LIMIT 1
        """
        return self._fetch_one(query, (user_id,), self._map_user)

    def get_all_users(self) -> list[User]:
        query = """
            SELECT id, username, password, full_name, email, role, created_at
            FROM users
            ORDER BY created_at DESC, id DESC
        """
        return self._fetch_all(query, mapper=self._map_user)

    def create_user(self, username: str, password: str, full_name: str, role: str, email: str = "") -> int:
        query = """
            INSERT INTO users (username, password, full_name, role, email)
            VALUES (%s, %s, %s, %s, %s)
        """
        with self._cursor() as cursor:
            cursor.execute(query, (username, password, full_name, role, email or None))
            return int(cursor.lastrowid)

    def update_user(self, user_id: int, full_name: str, role: str, email: str = "") -> bool:
        query = """
            UPDATE users
            SET full_name = %s, role = %s, email = %s
            WHERE id = %s
        """
        with self._cursor() as cursor:
            cursor.execute(query, (full_name, role, email or None, user_id))
            return cursor.rowcount > 0

    def update_password(self, user_id: int, password: str) -> bool:
        query = "UPDATE users SET password = %s WHERE id = %s"
        with self._cursor() as cursor:
            cursor.execute(query, (password, user_id))
            return cursor.rowcount > 0

    def delete_user(self, user_id: int) -> bool:
        query = "DELETE FROM users WHERE id = %s"
        with self._cursor() as cursor:
            cursor.execute(query, (user_id,))
            return cursor.rowcount > 0

    def count_by_role(self, role: str) -> int:
        return self._count(
            "SELECT COUNT(*) AS total FROM users WHERE role = %s",
            (role,),
        )
