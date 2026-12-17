"""Save the selected drink."""

from aiogram import Bot, F, Router
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery

from aiogram_async.catalog import DRINKS, WAITING_FOR_DRINK
from aiogram_async.handlers.reply import advance


def register(router: Router, *, next_state: str) -> None:
    """Accept drink buttons only at the drink menu."""

    @router.callback_query(StateFilter(WAITING_FOR_DRINK), F.data.in_(dict(DRINKS)))
    async def select_drink(callback: CallbackQuery, bot: Bot, state: FSMContext) -> None:
        await state.update_data(drink=callback.data)
        await advance(bot, callback, state, next_state)
