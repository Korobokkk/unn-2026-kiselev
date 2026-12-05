"""Pizza type handler step."""

from pizza_bot.catalog import (
    FINISHED,
    PIZZA_PROMPT,
    PIZZAS,
    SIZE_PROMPT,
    SIZES,
    WAITING_FOR_PIZZA_SIZE,
    WAITING_FOR_PIZZA_TYPE,
    choice,
)

from typing import Any
from pizza_bot.clock import Clock
from pizza_bot.messenger import Messenger
from pizza_bot.storage import Storage
from pizza_bot.handlers.handlers import Handler, HandlerStatus
from pizza_bot.handlers.reply import acknowledge, drop_keyboard, send_menu
from pizza_bot.telegram_update import callback_data, chat_id, telegram_user, telegram_user_id


class PizzaTypeHandler(Handler):
    """Pizza type handler function."""

    def __init__(self, clock: Clock) -> None:
        """Init funtion."""
        self._clock = clock

    def can_handle(self, update: dict[str, Any], state: str | None) -> bool:
        """Can Handle function."""
        if telegram_user(update) is None:
            return False
        if _message_text(update) == "/start":
            return True
        return state in {None, WAITING_FOR_PIZZA_TYPE, FINISHED}

    def handle(
        self,
        update: dict[str, Any],
        state: str | None,
        messenger: Messenger,
        storage: Storage,
    ) -> HandlerStatus:
        """Handle function."""
        user_id = telegram_user_id(update)
        target_chat = chat_id(update)
        if user_id is None or target_chat is None:
            return HandlerStatus.STOP
        drop_keyboard(update, messenger)
        if _message_text(update) == "/start" or state == FINISHED:
            storage.save_order(
                telegram_user_id=user_id,
                state=WAITING_FOR_PIZZA_TYPE,
                order={},
                updated_at=self._clock.now(),
            )
            send_menu(messenger, target_chat, PIZZA_PROMPT, PIZZAS)
            acknowledge(update, messenger)
            return HandlerStatus.STOP
        selected = choice(PIZZAS, callback_data(update))
        if selected is not None:
            storage.save_order(
                telegram_user_id=user_id,
                state=WAITING_FOR_PIZZA_SIZE,
                order={"type": selected},
                updated_at=self._clock.now(),
            )
            send_menu(messenger, target_chat, SIZE_PROMPT, SIZES)
            acknowledge(update, messenger)
            return HandlerStatus.STOP
        send_menu(messenger, target_chat, PIZZA_PROMPT, PIZZAS)
        acknowledge(update, messenger)
        return HandlerStatus.STOP


def _message_text(update: dict[str, Any]) -> str | None:
    """Get Message text fucntion."""
    message = update.get("message")
    if not isinstance(message, dict):
        return None
    text = message.get("text")
    if isinstance(text, str):
        return text
    return None
