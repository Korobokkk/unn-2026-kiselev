"""SQLite3 storage file."""
from pizza_bot.storage import User, Storage

import json
import os
import sqlite3
from typing import Any

class SqliteStorage(Storage):
    """SQLite storage class."""

    def __init__(self, path: str, migrations_dir: str) -> None:
        """Init SQLite."""
        parent = os.path.dirname(path) # noqa: PTH120
        if parent:
            os.makedirs(parent, exist_ok=True) # noqa: PTH103
        self._connection = sqlite3.connect(path)
        self._connection.row_factory = sqlite3.Row
        self._migrate(migrations_dir)

    def add_update(self, update: dict[str, Any], created_at: int) -> None:
        """Add update in db."""
        self._connection.execute(
            'INSERT INTO telegram_updates (created_at, "update") VALUES (?, ?)',
            (created_at, json.dumps(update, ensure_ascii=False)),
        )
        self._connection.commit()

    def get_user(self, telegram_user_id: int) -> User | None:
        """Get User from db."""
        row = self._connection.execute(
            """
            SELECT id, telegram_user_id, telegram_first_name, telegram_last_name,
                   telegram_username, created_at, updated_at, state, "order"
            FROM users
            WHERE telegram_user_id = ?
            """,
            (telegram_user_id,),
        ).fetchone()
        if row is None:
            return None
        return _user_from_row(row)

    def create_user( # noqa: PLR0913,PLR0917
        self,
        telegram_user_id: int,
        telegram_first_name: str,
        telegram_last_name: str | None,
        telegram_username: str | None,
        created_at: int,
        updated_at: int,
        state: str,
        order: dict[str, str],
    ) -> User:
        """Create user."""
        self._connection.execute(
            """
            INSERT INTO users (
                telegram_user_id, telegram_first_name, telegram_last_name,
                telegram_username, created_at, updated_at, state, "order"
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                telegram_user_id,
                telegram_first_name,
                telegram_last_name,
                telegram_username,
                created_at,
                updated_at,
                state,
                json.dumps(order, ensure_ascii=False),
            ),
        )
        self._connection.commit()
        user = self.get_user(telegram_user_id)
        if user is None:
            raise RuntimeError("created user is missing")
        return user

    def update_profile(
        self,
        telegram_user_id: int,
        telegram_first_name: str,
        telegram_last_name: str | None,
        telegram_username: str | None,
        updated_at: int,
    ) -> None:
        """Update profile function."""
        self._connection.execute(
            """
            UPDATE users
            SET telegram_first_name = ?,
                telegram_last_name = ?,
                telegram_username = ?,
                updated_at = ?
            WHERE telegram_user_id = ?
            """,
            (
                telegram_first_name,
                telegram_last_name,
                telegram_username,
                updated_at,
                telegram_user_id,
            ),
        )
        self._connection.commit()

    def save_order(
        self,
        telegram_user_id: int,
        state: str,
        order: dict[str, str],
        updated_at: int,
    ) -> None:
        """Save order in db."""
        self._connection.execute(
            """
            UPDATE users
            SET state = ?, "order" = ?, updated_at = ?
            WHERE telegram_user_id = ?
            """,
            (
                state,
                json.dumps(order, ensure_ascii=False),
                updated_at,
                telegram_user_id,
            ),
        )
        self._connection.commit()

    def _migrate(self, migrations_dir: str) -> None:
        names = sorted(
            name for name in os.listdir(migrations_dir) if name.endswith(".sql")
        )
        for name in names:
            with open(os.path.join(migrations_dir, name), encoding="utf-8") as sql_file:
                self._connection.executescript(sql_file.read())


def _user_from_row(row: sqlite3.Row) -> User:
    """Get user from row db."""
    return User(
        id=_cell_int(row, "id"),
        telegram_user_id=_cell_int(row, "telegram_user_id"),
        telegram_first_name=_cell_str(row, "telegram_first_name"),
        telegram_last_name=_cell_optional_str(row, "telegram_last_name"),
        telegram_username=_cell_optional_str(row, "telegram_username"),
        created_at=_cell_int(row, "created_at"),
        updated_at=_cell_int(row, "updated_at"),
        state=_cell_str(row, "state"),
        order=_parse_order(_cell_str(row, "order")),
    )

def _cell(row: sqlite3.Row, name: str) -> object:
    """Returns a value from a database row by column name."""
    return row[name]

def _cell_int(row: sqlite3.Row, name: str) -> int:
    """Returns a database row by column name as an integer."""
    return int(str(_cell(row, name)))

def _cell_str(row: sqlite3.Row, name: str) -> str:
    """Returns a database row by column name as an integer."""
    return str(_cell(row, name))

def _cell_optional_str(row: sqlite3.Row, name: str) -> str | None:
    """Returns a database row value as a string or None."""
    value = _cell(row, name)
    return  None if value is None else str(value)

def _parse_order(payload: str) -> dict[str, str]:
    """Parses a JSON string into an order dictionary."""
    raw: object = json.loads(payload)
    if not isinstance(raw, dict):
        return {}
    order: dict[str, str] = {}
    for key, value in raw.items():
        if isinstance(key, str) and isinstance(value, str):
            order[key] = value # noqa: PERF403
    return order
