"""Main entry point for the pizza bot."""

import logging
import os
from pizza_bot import TelegramMessenger

logger= logging.getLogger(__name__)

def main()-> None:
    """Start the pizza bot."""
    logger.info("Starting bot!!!")

    messenger = TelegramMessenger( # noqa: F841
        token=os.environ["TELEGRAM_TOKEN"],
        base_url=os.environ["TELEGRAM_BASE_URL"],
    )

    # TODO: <> # noqa: TD003,TD002,FIX002
    ...

if __name__ == "__main__":
    main()
