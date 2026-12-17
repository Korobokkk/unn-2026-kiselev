"""Start or reset the order from any state."""

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from aiogram_async.catalog import PIZZA_PROMPT, PIZZAS, WAITING_FOR_PIZZA_TYPE
from aiogram_async.handlers.reply import menu


def register(router: Router) -> None:
    """Match only the exact /start command."""

    @router.message(F.text == "/start")
    async def start(message: Message, state: FSMContext) -> None:
        await state.clear()
        await state.set_state(WAITING_FOR_PIZZA_TYPE)
        await message.answer(PIZZA_PROMPT, reply_markup=menu(PIZZAS))
