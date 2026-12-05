"""Handlers module."""

from echo_bot.handlers.handler import Handler
from echo_bot.handlers.message_sticker import MessageStickerHandler
from echo_bot.handlers.message_text import MessageTextHandler


def get_handlers() -> list[Handler]:
    """Get the list of handlers."""
    return [
        MessageTextHandler(),
        MessageStickerHandler(),
    ]
