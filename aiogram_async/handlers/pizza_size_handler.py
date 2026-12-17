"""Save the selected pizza size."""

from aiogram import Bot, F, Router
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery

from aiogram_async.catalog import SIZES, WAITING_FOR_PIZZA_SIZE
from aiogram_async.handlers.reply import advance


def register(router: Router, *, next_state: str) -> None:
    """Accept size buttons only at the size menu."""

    @router.callback_query(StateFilter(WAITING_FOR_PIZZA_SIZE), F.data.in_(dict(SIZES)))
    async def select_size(callback: CallbackQuery, bot: Bot, state: FSMContext) -> None:
        await state.update_data(size=callback.data)
        await advance(bot, callback, state, next_state)
