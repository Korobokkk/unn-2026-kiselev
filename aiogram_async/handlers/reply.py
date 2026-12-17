"""Build keyboards and send concurrent replies to menu callbacks."""

import asyncio
import logging

from aiogram import Bot
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardMarkup

from aiogram_async.catalog import FINISHED, MENUS, Options, format_order, inline_keyboard

logger = logging.getLogger(__name__)


def menu(options: Options) -> InlineKeyboardMarkup:
    """Convert catalog options to an aiogram keyboard."""
    return InlineKeyboardMarkup.model_validate(inline_keyboard(options))


async def advance(bot: Bot, callback: CallbackQuery, state: FSMContext, next_state: str) -> None:
    """Show the configured next menu or the receipt at checkout."""
    await state.set_state(next_state)
    if next_state == FINISHED:
        await answer_step(bot, callback, format_order(await state.get_data()))
        return
    await answer_menu(bot, callback, next_state)


async def answer_menu(bot: Bot, callback: CallbackQuery, step: str) -> None:
    """Display a menu without changing the order."""
    prompt, options = MENUS[step]
    await answer_step(bot, callback, prompt, menu(options))


async def answer_step(
    bot: Bot,
    callback: CallbackQuery,
    text: str,
    keyboard: InlineKeyboardMarkup | None = None,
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
