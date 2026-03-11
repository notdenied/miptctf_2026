from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery, TelegramObject
from typing import Callable, Dict, Any, Awaitable
from datetime import datetime, timezone

from config import settings
from logger import log_activity

class AccessMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        user_id = None
        username = None
        text = ""

        if isinstance(event, Message):
            user_id = event.from_user.id
            username = event.from_user.username
            text = event.text or "Media/Other"
        elif isinstance(event, CallbackQuery):
            user_id = event.from_user.id
            username = event.from_user.username
            text = f"Callback: {event.data}"

        if user_id:
            now_aware = datetime.now(timezone.utc)
            start_aware = settings.start_datetime
            if start_aware.tzinfo is None:
                start_aware = start_aware.replace(tzinfo=timezone.utc)
            
            is_admin = user_id in settings.admins

            if now_aware < start_aware and not is_admin:
                msg = "Соревнование еще не началось! ⏳"
                if isinstance(event, Message):
                    await event.answer(msg)
                elif isinstance(event, CallbackQuery):
                    await event.answer(msg, show_alert=True)
                
                log_activity(user_id, username, text, f"BLOCKED: {msg}")
                return

        return await handler(event, data)
