"""Reply functions file."""

import logging
import urllib.error

from typing import Any

from pizza_bot.catalog import inline_keyboard
from pizza_bot.messenger import Messenger
from pizza_bot.storage import Storage
from pizza_bot.telegram_update import callback_message_id, callback_query_id, chat_id

logger = logging.getLogger(__name__)


def send_menu(
    messenger: Messenger,
    chat_id: int,
    text: str,
    options: tuple[tuple[str, str], ...],
) -> None:
    """Send menu function."""
    messenger.send_message(
        chat_id=chat_id,
        text=text,
        reply_markup=inline_keyboard(options),
    )


def drop_keyboard(update: dict[str, Any], messenger: Messenger) -> None:
    """Delete message containing the inline keyboard."""
    message_id = callback_message_id(update)
    target_chat = chat_id(update)

    if message_id is None or target_chat is None:
        return

    try:
        messenger.delete_message(chat_id=target_chat, message_id=message_id)
    except urllib.error.HTTPError as error:
        error_body = error.read().decode("utf-8", errors="replace")

        if "message to delete not found" in error_body:
            logger.warning("Message %s was already deleted", message_id)
            return

        raise


def acknowledge(update: dict[str, Any], messenger: Messenger) -> None:
    """Acknowledge callback query."""
    query_id = callback_query_id(update)
    if query_id is None:
        return

    try:
        messenger.answer_callback_query(callback_query_id=query_id)
    except urllib.error.HTTPError as error:
        error_body = error.read().decode("utf-8", errors="replace")

        if "query is too old" in error_body or "query ID is invalid" in error_body:
            logger.warning("Callback query is no longer valid: %s", error_body)
            return

        raise


def remembered_order(storage: Storage, telegram_user_id: int) -> dict[str, str]:
    """Remembered order function."""
    user = storage.get_user(telegram_user_id)
    if user is None:
        return {}
    return dict(user.order)
