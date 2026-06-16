from decimal import Decimal
from typing import Any

from app.core.constants import RANK_BRONZE, RANK_DIAMOND, RANK_GOLD, RANK_SILVER
from app.repositories.base_repository import BaseRepository


class LoyaltySettingsRepository(BaseRepository):
    DEFAULT_SETTINGS = [
        (RANK_BRONZE, 0, Decimal("0.00")),
        (RANK_SILVER, 100, Decimal("2.00")),
        (RANK_GOLD, 300, Decimal("5.00")),
        (RANK_DIAMOND, 700, Decimal("10.00")),
    ]

    def ensure_table(self) -> None:
        query = """
            CREATE TABLE IF NOT EXISTS loyalty_settings (
                rank_level ENUM('bronze','silver','gold','diamond') PRIMARY KEY,
                min_points INT NOT NULL DEFAULT 0,
                discount_percent DECIMAL(5,2) NOT NULL DEFAULT 0,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    ON UPDATE CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """
        with self._cursor() as cursor:
            cursor.execute(query)

    def seed_defaults(self) -> None:
        self.ensure_table()
        query = """
            INSERT INTO loyalty_settings (rank_level, min_points, discount_percent)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE rank_level = VALUES(rank_level)
        """
        with self._cursor() as cursor:
            cursor.executemany(query, self.DEFAULT_SETTINGS)

    def get_all(self) -> list[dict[str, Any]]:
        self.seed_defaults()
        query = """
            SELECT rank_level, min_points, discount_percent, updated_at
            FROM loyalty_settings
            ORDER BY FIELD(rank_level, 'bronze', 'silver', 'gold', 'diamond')
        """
        with self._cursor() as cursor:
            cursor.execute(query)
            return list(cursor.fetchall())

    def save_many(self, rows: list[dict[str, Any]]) -> bool:
        self.ensure_table()
        query = """
            INSERT INTO loyalty_settings (rank_level, min_points, discount_percent)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE
                min_points = VALUES(min_points),
                discount_percent = VALUES(discount_percent)
        """
        params = [
            (
                row["rank_level"],
                int(row["min_points"]),
                Decimal(str(row["discount_percent"])),
            )
            for row in rows
        ]
        with self._cursor() as cursor:
            cursor.executemany(query, params)
            return True
