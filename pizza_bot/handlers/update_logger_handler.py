"""UpdateLoggerHandler module."""

from typing import Any

from pizza_bot.clock import Clock
from pizza_bot.messenger import Messenger
from pizza_bot.storage import Storage
from pizza_bot.handlers.handlers import Handler, HandlerStatus


class UpdateLoggerHandler(Handler):
    """UpdateLoggerHandler."""

    def __init__(self, clock: Clock) -> None:
        """Init UpdateLoggerHandler class."""
        self._clock = clock

    def can_handle(self, update: dict[str, Any], state: str | None) -> bool:  # noqa: ARG002
        """Check if the handler can handle the update."""
        return True

    def handle(
        self,
        _update: dict[str, Any],
        _state: str | None,
        _messenger: Messenger,
        storage: Storage,
    ) -> HandlerStatus:
        """Handle function."""
        storage.add_update(_update, self._clock.now())
        return HandlerStatus.CONTINUE
