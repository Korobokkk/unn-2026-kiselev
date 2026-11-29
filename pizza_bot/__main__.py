"""Main entry point for the pizza bot."""

import logging
import os
from pizza_bot import Clock, Dispatcher, TelegramMessenger, SystemClock, Storage, SqliteStorage
logger= logging.getLogger(__name__)

def main()-> None:
    """Start the pizza bot."""
    logger.info("Starting bot!!!")

    messenger = TelegramMessenger( # noqa: RUF100
        token=os.environ["TELEGRAM_TOKEN"],
        base_url=os.environ["TELEGRAM_BASE_URL"],
    )
    storage: Storage = SqliteStorage( # noqa: F841
        path=os.environ.get("DATABASE_PATH", "database.sqlite"),
        migrations_dir=os.environ.get("MIGRATIONS_DIR", "migrations"),
    )
    clock: Clock = SystemClock() # noqa: F841
    dispather = Dispatcher(messenger=messenger)
    dispather.add_handlers()

    # TODO: <> # noqa: TD003,TD002,FIX002
    ...

if __name__ == "__main__":
    main()
