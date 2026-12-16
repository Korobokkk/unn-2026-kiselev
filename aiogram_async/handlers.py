"""Pizza order handlers and concurrent replies for each step."""

import asyncio
import logging

from aiogram import Bot, F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, Message

from aiogram_async.catalog import (
    DRINK_PROMPT,
    DRINKS,
    FINISHED,
    PIZZA_PROMPT,
    PIZZAS,
    SIZE_PROMPT,
    SIZES,
    WAITING_FOR_DRINK,
    WAITING_FOR_PIZZA_SIZE,
    WAITING_FOR_PIZZA_TYPE,
    choice,
    format_order,
    inline_keyboard,
)

logger = logging.getLogger(__name__)


def menu(options: tuple[tuple[str, str], ...]) -> InlineKeyboardMarkup:
    """Convert the shared catalog keyboard to aiogram's Telegram model."""
    return InlineKeyboardMarkup.model_validate(inline_keyboard(options))


async def start(message: Message, bot: Bot, state: FSMContext) -> None:
    """Reset the order at any step and send only the pizza menu."""
    await state.clear()
    await state.set_state(WAITING_FOR_PIZZA_TYPE)
    await bot.send_message(chat_id=message.chat.id, text=PIZZA_PROMPT, reply_markup=menu(PIZZAS))


async def select(callback: CallbackQuery, bot: Bot, state: FSMContext) -> None:
    """Advance a valid choice or repeat the current menu for an unknown button."""
    if callback.message is None:
        await bot.answer_callback_query(callback_query_id=callback.id)
        return

    order = await state.get_data()
    step = await state.get_state()
    if step == WAITING_FOR_PIZZA_SIZE:
        options, field, next_state = SIZES, "size", WAITING_FOR_DRINK
    elif step == WAITING_FOR_DRINK:
        options, field, next_state = DRINKS, "drink", FINISHED
    else:
        options, field, next_state = PIZZAS, "type", WAITING_FOR_PIZZA_SIZE
        if step == FINISHED:
            order = {}
            step = WAITING_FOR_PIZZA_TYPE

    selected = choice(options, callback.data)
    if selected is not None:
        order[field] = selected
        step = next_state
        await state.set_data(order)
        await state.set_state(step)

    keyboard: InlineKeyboardMarkup | None
    if step == FINISHED:
        text, keyboard = format_order(order), None
    elif step == WAITING_FOR_DRINK:
        text, keyboard = DRINK_PROMPT, menu(DRINKS)
    elif step == WAITING_FOR_PIZZA_SIZE:
        text, keyboard = SIZE_PROMPT, menu(SIZES)
    else:
        text, keyboard = PIZZA_PROMPT, menu(PIZZAS)
    await answer_step(bot, callback, text, keyboard)


async def answer_step(
    bot: Bot,
    callback: CallbackQuery,
    text: str,
    keyboard: InlineKeyboardMarkup | None,
) -> None:
    """Send all three requests together and hold the FSM lock until all have finished."""
    if callback.message is None:
        return
    results = await asyncio.gather(
        bot.delete_message(chat_id=callback.message.chat.id, message_id=callback.message.message_id),
        bot.send_message(chat_id=callback.message.chat.id, text=text, reply_markup=keyboard),
        bot.answer_callback_query(callback_query_id=callback.id),
        return_exceptions=True,
    )
    for result in results:
        if isinstance(result, TelegramBadRequest) and any(
            reason in result.message.lower()
            for reason in ("message to delete not found", "query is too old", "query id is invalid")
        ):
            logger.warning("Ignoring an expired callback or deleted message: %s", result.message)
        elif isinstance(result, BaseException):
            raise result


def get_router() -> Router:
    """Register an exact /start command and callback choices; ignore other text."""
    router = Router(name="pizza-order")
    router.message.register(start, F.text == "/start")
    router.callback_query.register(select)
    return router
