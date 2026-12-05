"""Dispatcher module."""

from typing import Any

from pizza_bot.messenger import Messenger
from pizza_bot.handlers.handlers import Handler, HandlerStatus
from pizza_bot.storage import Storage
from pizza_bot.telegram_update import telegram_user_id


class Dispatcher:
    """Dispatcher class to manage and dispatch updates to handlers."""

    def __init__(self, messenger: Messenger, storage: Storage) -> None:
        """Initialize the dispatcher with a messenger and an empty list of handlers."""
        self._messenger = messenger
        self._storage = storage
        self._handlers: list[Handler] = []

    def add_handlers(self, *handlers: Handler) -> None:
        """Add handlers to the dispatcher."""
        self._handlers.extend(handlers)

    def dispatch(self, update: dict[str, Any]) -> None:
        """Dispatch the update to the appropriate handler."""
        state = self._user_state(update)
        for handler in self._handlers:
            if not handler.can_handle(update, state):
                continue
            status = handler.handle(update, state, self._messenger, self._storage)
            if status == HandlerStatus.STOP:
                break

    def _user_state(self, update: dict[str, Any]) -> str | None:
        user_id = telegram_user_id(update)
        if user_id is None:
            return None
        user = self._storage.get_user(user_id)
        if user is None:
            return None
        return user.state
