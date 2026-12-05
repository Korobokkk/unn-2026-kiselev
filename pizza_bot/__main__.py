"""Main entry point for the pizza bot."""

import logging
import os
from pizza_bot.handlers import get_handlers
from pizza_bot.clock import Clock, SystemClock
from pizza_bot.dispatcher import Dispatcher
from pizza_bot.telegram_messenger import TelegramMessenger
from pizza_bot.storage import Storage
from pizza_bot.sqlite_storage import SqliteStorage
from pizza_bot.long_polling import start_long_polling

logger = logging.getLogger(__name__)


def main() -> None:
    """Start the pizza bot."""
    logger.info("Starting bot!!!")

    messenger = TelegramMessenger(  # noqa: RUF100
        token=os.environ["TELEGRAM_TOKEN"],
        base_url=os.environ.get("TELEGRAM_BASE_URL", "https://api.telegram.org/"),
    )
    storage: Storage = SqliteStorage(  # noqa: F841
        path=os.environ.get("DATABASE_PATH", "database.sqlite"),
        migrations_dir=os.environ.get("MIGRATIONS_DIR", "migrations"),
    )
    clock: Clock = SystemClock()  # noqa: F841
    dispatcher = Dispatcher(messenger, storage)
    dispatcher.add_handlers(*get_handlers(clock))

    try:
        start_long_polling(dispatcher, messenger)
    except KeyboardInterrupt:
        logger.info("Bye!")


if __name__ == "__main__":
    main()
