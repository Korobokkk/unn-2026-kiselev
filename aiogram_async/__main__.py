"""Run the asynchronous pizza bot with python -m aiogram_async."""

import asyncio
import logging
import os
import signal

from aiogram import Bot
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.client.telegram import TelegramAPIServer

from aiogram_async.dispatcher import create_dispatcher
from aiogram_async.long_polling import start_long_polling


async def main() -> None:
    """Configure Telegram and graceful process shutdown."""
    token = os.environ["TELEGRAM_TOKEN"]
    base_url = os.environ.get("TELEGRAM_BASE_URL", "https://api.telegram.org").rstrip("/")
    session = AiohttpSession(api=TelegramAPIServer.from_base(base_url))
    dispatcher = create_dispatcher()
    task = asyncio.current_task()
    loop = asyncio.get_running_loop()
    if task is not None:
        loop.add_signal_handler(signal.SIGTERM, task.cancel)
    try:
        async with Bot(token=token, session=session) as bot:
            await start_long_polling(dispatcher, bot)
    finally:
        loop.remove_signal_handler(signal.SIGTERM)
        await dispatcher.emit_shutdown()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    try:
        asyncio.run(main())
    except KeyboardInterrupt, asyncio.CancelledError:
        logging.getLogger(__name__).info("Bot stopped")
