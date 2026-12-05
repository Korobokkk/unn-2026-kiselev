"""Telegram messenger implementation."""

import logging
import urllib.request as urreq
import json
import urllib.error

from pizza_bot.messenger import Messenger
from typing import Any

from pizza_bot.constants import REQUEST_TIMEOUT

logger = logging.getLogger(__name__)


class TelegramMessenger(Messenger):
    """Telegram messenger class implementation."""

    def __init__(self, token: str, base_url: str) -> None:
        """Initialize the Telegram messenger."""
        self._url = f"{base_url.rstrip('/')}/bot{token}"

    def get_updates(self, **params: object) -> list[dict[str, Any]]:
        """Get updates from Telegram."""
        updates: list[dict[str, Any]] = self._request("getUpdates", params)["result"]
        return updates

    def send_message(self, **params: object) -> dict[str, Any]:
        """Send a message to the specified chat on Telegram."""
        message: dict[str, Any] = self._request("sendMessage", params)
        return message

    def send_sticker(self, **params: object) -> dict[str, Any]:
        """Send a sticker to the specified chat on Telegram."""
        sticker: dict[str, Any] = self._request("sendSticker", params)
        return sticker

    def answer_callback_query(self, **params: object) -> dict[str, Any]:
        """Answer callback query to telegram api."""
        return self._request("answerCallbackQuery", params)

    def delete_message(self, **params: object) -> dict[str, Any]:
        """Delete message from telegram api."""
        return self._request("deleteMessage", params)

    def _request(self, method: str, params: dict[str, object]) -> dict[str, Any]:
        """Make a request to the Telegram API."""
        request = urreq.Request(
            f"{self._url}/{method}",
            data=json.dumps(params).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urreq.urlopen(request, timeout=REQUEST_TIMEOUT) as response:
                result = json.loads(response.read())
                if not isinstance(result, dict):
                    raise TypeError("Telegram API response must be a JSON object")

                return result

        except urllib.error.HTTPError as error:
            error_body = error.read().decode("utf-8")
            logger.error(
                "Telegram API error: HTTP %s, response: %s",
                error.code,
                error_body,
            )
            raise
