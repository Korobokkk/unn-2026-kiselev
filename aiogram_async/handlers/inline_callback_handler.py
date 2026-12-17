"""Handle callbacks without a chat message."""

from aiogram import F, Router
from aiogram.types import CallbackQuery


def register(router: Router) -> None:
    """Acknowledge inline callbacks without changing the order."""

    @router.callback_query(~F.message)
    async def acknowledge_inline(callback: CallbackQuery) -> None:
        await callback.answer()
