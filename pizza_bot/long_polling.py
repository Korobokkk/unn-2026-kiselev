"""Long polling module."""

import logging
import time

from pizza_bot.dispatcher import Dispatcher
from pizza_bot.messenger import Messenger
from pizza_bot.constants import RETRY_DELAY

logger = logging.getLogger(__name__)


def poll_once(dispatcher: Dispatcher, messenger: Messenger, offset: int) -> int:
    """Poll for updates once and dispatch them."""
    updates = messenger.get_updates(
        offset=offset,
        limit=10,
        timeout=30,
        allowed_updates=["message", "callback_query"],
    )

    for update in updates:
        update_id = update["update_id"]
        logger.info("Processing update_id=%s", update_id)

        dispatcher.dispatch(update)

        offset = update_id + 1
        logger.info("Successfully processed update_id=%s", update_id)

    return offset


def start_long_polling(dispatcher: Dispatcher, messenger: Messenger) -> None:
    """Start long polling for updates and dispatch them."""
    offset = 0
    while True:
        try:
            offset = poll_once(dispatcher, messenger, offset)
        except Exception:
            logger.exception("Polling failed, retrying in %s s", RETRY_DELAY)
            time.sleep(RETRY_DELAY)
