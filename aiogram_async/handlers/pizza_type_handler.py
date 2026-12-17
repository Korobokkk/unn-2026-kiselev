"""Start a fresh order with the selected pizza."""

from aiogram import Bot, F, Router
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery

from aiogram_async.catalog import FINISHED, PIZZAS, WAITING_FOR_PIZZA_TYPE
from aiogram_async.handlers.reply import advance


def register(router: Router, *, next_state: str) -> None:
    """Accept pizza buttons before /start, at the pizza menu or after checkout."""

    @router.callback_query(StateFilter(None, WAITING_FOR_PIZZA_TYPE, FINISHED), F.data.in_(dict(PIZZAS)))
    async def select_pizza(callback: CallbackQuery, bot: Bot, state: FSMContext) -> None:
        await state.set_data({"type": callback.data})
        await advance(bot, callback, state, next_state)
