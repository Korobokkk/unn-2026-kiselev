"""Handler module."""

from abc import ABC, abstractmethod
from enum import Enum, auto
from typing import Any
from pizza_bot.messenger import Messenger
from pizza_bot.storage import Storage


class HandlerStatus(Enum):
    """Enum for handler status."""

    CONTINUE = auto()
    STOP = auto()


class Handler(ABC):
    """Abstract base class for handlers."""

    @abstractmethod
    def can_handle(self, update: dict[str, Any], state: str | None) -> bool:
        """Check if the handler can handle the update."""
        pass

    @abstractmethod
    def handle(
        self,
        update: dict[str, Any],
        state: str | None,
        messenger: Messenger,
        storage: Storage,
    ) -> HandlerStatus:
        """Handle finction."""
        pass
