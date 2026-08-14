"""Validates Telegram WebApp `initData` per Telegram's documented algorithm:
https://core.telegram.org/bots/webapps#validating-data-received-via-the-web-app
"""

import hashlib
import hmac
import json
import time
from dataclasses import dataclass
from urllib.parse import parse_qsl

from fastapi import HTTPException

from . import config

MAX_AUTH_AGE_SECONDS = 24 * 60 * 60


@dataclass
class TelegramUser:
    id: int
    username: str | None


DEV_FALLBACK_USER = TelegramUser(id=0, username="dev")


def _compute_hash(data_check_string: str, bot_token: str) -> str:
    secret_key = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    return hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()


def validate_init_data(init_data: str) -> TelegramUser:
    if not init_data:
        if config.ALLOW_INSECURE_DEV:
            return DEV_FALLBACK_USER
        raise HTTPException(status_code=401, detail="init_data отсутствует")

    if not config.BOT_TOKEN:
        if config.ALLOW_INSECURE_DEV:
            return DEV_FALLBACK_USER
        raise HTTPException(status_code=401, detail="BOT_TOKEN не настроен на сервере")

    pairs = parse_qsl(init_data, keep_blank_values=True)
    data = dict(pairs)
    received_hash = data.pop("hash", None)
    if not received_hash:
        raise HTTPException(status_code=401, detail="init_data повреждён")

    data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(data.items()))
    computed_hash = _compute_hash(data_check_string, config.BOT_TOKEN)

    if not hmac.compare_digest(computed_hash, received_hash):
        raise HTTPException(status_code=401, detail="Подпись init_data не совпадает")

    auth_date = data.get("auth_date")
    if auth_date and time.time() - int(auth_date) > MAX_AUTH_AGE_SECONDS:
        raise HTTPException(status_code=401, detail="init_data устарел")

    user_raw = data.get("user")
    if not user_raw:
        raise HTTPException(status_code=401, detail="init_data не содержит пользователя")

    user = json.loads(user_raw)
    return TelegramUser(id=user["id"], username=user.get("username"))
