"""Init file for handlers package."""

from update_logger_handler import UpdateLoggerHandler
from handlers import Handler, HandlerStatus
from pizza_bot import Clock

__all__ = ["Handler", "HandlerStatus"]


def get_hanlers(clock: Clock) -> list[Handler]:
    """Get list handlers."""
    return [
        UpdateLoggerHandler(clock),
    ]
