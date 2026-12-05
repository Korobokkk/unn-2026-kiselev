"""Init file for handlers package."""

from pizza_bot.handlers.update_logger_handler import UpdateLoggerHandler
from pizza_bot.handlers.ensure_user_handler import EnsureUserHandler
from pizza_bot.handlers.pizza_type_handler import PizzaTypeHandler
from pizza_bot.handlers.pizza_size_handler import PizzaSizeHandler
from pizza_bot.handlers.pizza_drink_handler import PizzaDrinkHandler
from pizza_bot.handlers.handlers import Handler, HandlerStatus
from pizza_bot.clock import Clock

__all__ = [
    "EnsureUserHandler",
    "Handler",
    "HandlerStatus",
    "PizzaDrinkHandler",
    "PizzaSizeHandler",
    "PizzaTypeHandler",
    "UpdateLoggerHandler"
    ]


def get_handlers(clock: Clock) -> list[Handler]:
    """Get list handlers."""
    return [
        UpdateLoggerHandler(clock),
        EnsureUserHandler(clock),
        PizzaTypeHandler(clock),
        PizzaSizeHandler(clock),
        PizzaDrinkHandler(clock),
    ]
