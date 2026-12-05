"""Pizza select size handler."""

from typing import Any

from pizza_bot.catalog import (
    DRINK_PROMPT,
    DRINKS,
    SIZE_PROMPT,
    SIZES,
    WAITING_FOR_DRINK,
    WAITING_FOR_PIZZA_SIZE,
    choice,
)
from pizza_bot.clock import Clock
from pizza_bot.messenger import Messenger
from pizza_bot.storage import Storage
from pizza_bot.handlers.handlers import Handler, HandlerStatus
from pizza_bot.handlers.reply import acknowledge, drop_keyboard, remembered_order, send_menu
from pizza_bot.telegram_update import callback_data, chat_id, telegram_user, telegram_user_id


class PizzaSizeHandler(Handler):
    """Select pizza size handler."""

    def __init__(self, clock: Clock) -> None:
        """Init function."""
        self._clock = clock

    def can_handle(self, update: dict[str, Any], state: str | None) -> bool:
        """Can handle function."""
        return state == WAITING_FOR_PIZZA_SIZE and telegram_user(update) is not None

    def handle(
        self,
        update: dict[str, Any],
        _state: str | None,
        messenger: Messenger,
        storage: Storage,
    ) -> HandlerStatus:
        """Handle function."""
        user_id = telegram_user_id(update)
        target_chat = chat_id(update)
        if user_id is None or target_chat is None:
            return HandlerStatus.STOP
        drop_keyboard(update, messenger)
        selected = choice(SIZES, callback_data(update))
        if selected is not None:
            order = remembered_order(storage, user_id)
            order["size"] = selected
            storage.save_order(
                telegram_user_id=user_id,
                state=WAITING_FOR_DRINK,
                order=order,
                updated_at=self._clock.now(),
            )
            send_menu(messenger, target_chat, DRINK_PROMPT, DRINKS)
            acknowledge(update, messenger)
            return HandlerStatus.STOP
        send_menu(messenger, target_chat, SIZE_PROMPT, SIZES)
        acknowledge(update, messenger)
        return HandlerStatus.STOP
