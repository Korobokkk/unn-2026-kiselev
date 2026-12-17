"""Repeat the current menu for unknown or out-of-step buttons."""

from aiogram import Bot, F, Router
from aiogram.types import CallbackQuery

from aiogram_async.catalog import MENUS, WAITING_FOR_PIZZA_TYPE
from aiogram_async.handlers.reply import answer_menu


def register(router: Router) -> None:
    """Handle remaining menu callbacks after all valid selections."""

    @router.callback_query(F.message)
    async def repeat_menu(callback: CallbackQuery, bot: Bot, raw_state: str | None) -> None:
        step = raw_state if raw_state and raw_state in MENUS else WAITING_FOR_PIZZA_TYPE
        await answer_menu(bot, callback, step)
