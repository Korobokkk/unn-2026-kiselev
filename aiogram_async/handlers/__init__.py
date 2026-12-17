"""Assemble a fresh pizza order router for each dispatcher."""

from aiogram import Router

from aiogram_async.catalog import FINISHED, WAITING_FOR_DRINK, WAITING_FOR_PIZZA_SIZE
from aiogram_async.handlers import (
    inline_callback_handler,
    pizza_drink_handler,
    pizza_size_handler,
    pizza_type_handler,
    start_handler,
    unknown_choice_handler,
)


def get_router() -> Router:
    """Register specific callbacks before the fallback that repeats the menu."""
    router = Router(name="pizza-order")
    start_handler.register(router)
    inline_callback_handler.register(router)
    pizza_type_handler.register(router, next_state=WAITING_FOR_PIZZA_SIZE)
    pizza_size_handler.register(router, next_state=WAITING_FOR_DRINK)
    pizza_drink_handler.register(router, next_state=FINISHED)
    unknown_choice_handler.register(router)
    return router
