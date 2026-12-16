"""One outstanding poll with independent update handling tasks."""

import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.exceptions import TelegramAPIError
from aiogram.methods import GetUpdates
from aiogram.types import Update

logger = logging.getLogger(__name__)


async def dispatch_update(dispatcher: Dispatcher, bot: Bot, update: Update) -> None:
    """Log handler failures without stopping polling or another user's order."""
    try:
        await dispatcher.feed_update(bot, update)
    except Exception:
        logger.exception("Failed to handle update_id=%s", update.update_id)


async def start_long_polling(dispatcher: Dispatcher, bot: Bot) -> None:
    """Accept each batch in full and immediately start the next poll."""
    offset = 0
    tasks: set[asyncio.Task[None]] = set()
    try:
        while True:
            try:
                updates = await bot(
                    GetUpdates(
                        offset=offset, limit=100, timeout=30, allowed_updates=["message", "callback_query"]
                    ),
                    request_timeout=40,
                )
            except TelegramAPIError:
                logger.exception("Polling failed; retrying in 5 seconds")
                await asyncio.sleep(5)
                continue
            for update in updates:
                offset = max(offset, update.update_id + 1)
                task = asyncio.create_task(dispatch_update(dispatcher, bot, update))
                tasks.add(task)
                task.add_done_callback(tasks.discard)
    finally:
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
