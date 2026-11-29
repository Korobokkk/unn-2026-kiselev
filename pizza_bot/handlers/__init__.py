"""Init file for handlers package."""

from update_logger_handler import UpdateLoggerHandler
from ensure_user_handler import EnsureUserHandler
from pizza_type_handler import PizzaTypeHandler
from pizza_size_handler import PizzaSizeHandler
from pizza_drink_handler import PizzaDrinkHandler
from handlers import Handler, HandlerStatus
from pizza_bot import Clock

__all__ = [
    "EnsureUserHandler",
    "Handler",
    "HandlerStatus",
    "PizzaDrinkHandler",
    "PizzaSizeHandler",
    "PizzaTypeHandler",
    "UpdateLoggerHandler"
    ]


def get_hanlers(clock: Clock) -> list[Handler]:
    """Get list handlers."""
    return [
        UpdateLoggerHandler(clock),
        EnsureUserHandler(clock),
        PizzaTypeHandler(clock),
        PizzaSizeHandler(clock),
        PizzaDrinkHandler(clock),
    ]
