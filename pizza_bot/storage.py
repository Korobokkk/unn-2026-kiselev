"""Storage file."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class User:
    """User class."""

    id: int
    telegram_user_id: int
    telegram_first_name: str
    telegram_last_name: str | None
    telegram_username: str | None
    created_at: int
    updated_at: int
    state: str
    order: dict[str, str]


class Storage(ABC):
    """Storage class."""

    @abstractmethod
    def add_update(self, update: dict[str, Any], created_at: int) -> None:
        """Add update function."""
        pass

    @abstractmethod
    def get_user(self, telegram_user_id: int) -> User | None:
        """Get user from db."""
        pass

    @abstractmethod
    def create_user(  # noqa: PLR0913, PLR0917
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
        pass

    @abstractmethod
    def update_profile(
        self,
        telegram_user_id: int,
        telegram_first_name: str,
        telegram_last_name: str | None,
        telegram_username: str | None,
        updated_at: int,
    ) -> None:
        """Update profile."""
        pass

    @abstractmethod
    def save_order(
        self,
        telegram_user_id: int,
        state: str,
        order: dict[str, str],
        updated_at: int,
    ) -> None:
        """Save order."""
        pass
