"""Sends the order confirmation as a chat message via the Bot API.

Best-effort only: the order is already saved before this runs, so a bot
outage or network hiccup here must never fail the order — callers just log
and carry on with notified=False.
"""

import logging

import httpx

from . import config
from .schemas import OrderOut

logger = logging.getLogger("app.telegram_notify")


def _format_message(order: OrderOut) -> str:
    lines = [f"• {item.name} × {item.qty} — {item.price * item.qty} ₽" for item in order.items]
    return (
        "✅ Заказ №"
        f"{order.id} принят!\n\n"
        + "\n".join(lines)
        + f"\n\nИтого: {order.total} ₽\n\nЗаберите через ~10 минут."
    )


async def send_order_confirmation(telegram_user_id: int, order: OrderOut) -> bool:
    if not config.BOT_TOKEN or telegram_user_id <= 0:
        return False

    url = f"https://api.telegram.org/bot{config.BOT_TOKEN}/sendMessage"
    payload = {"chat_id": telegram_user_id, "text": _format_message(order)}

    try:
        async with httpx.AsyncClient(timeout=config.TELEGRAM_API_TIMEOUT_SECONDS) as client:
            response = await client.post(url, json=payload)
            if response.status_code != 200:
                logger.warning(
                    "Telegram sendMessage failed for order %s: %s %s",
                    order.id,
                    response.status_code,
                    response.text,
                )
                return False
            return True
    except httpx.HTTPError as exc:
        logger.warning("Telegram sendMessage errored for order %s: %s", order.id, exc)
        return False
