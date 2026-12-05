"""File with abstract base class for messenger implementations."""

from abc import ABC, abstractmethod
from typing import Any


class Messenger(ABC):
    """Abstract base class for messenger implementations."""

    @abstractmethod
    def get_updates(self, **params: object) -> list[dict[str, Any]]:
        """Get updates from messenger."""
        pass

    @abstractmethod
    def send_message(self, **params: object) -> dict[str, Any]:
        """Send a message to the specified chat."""
        pass

    @abstractmethod
    def send_sticker(self, **params: object) -> dict[str, Any]:
        """Send a sticker to the specified chat."""
        pass

    @abstractmethod
    def answer_callback_query(self, **params: object) -> dict[str, Any]:
        """Answer callback query through messenger."""
        pass

    @abstractmethod
    def delete_message(self, **params: object) -> dict[str, Any]:
        """Delete message through messenger."""
        pass
