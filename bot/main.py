import asyncio
import logging
import html
import re

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters.command import Command, CommandStart
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import FSInputFile
from pathlib import Path
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

from config import settings
from parser import parser
from middleware import AccessMiddleware
from logger import log_activity


logging.basicConfig(level=logging.INFO)

# Set up bot and dispatcher
bot = Bot(token=settings.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()
dp.message.middleware(AccessMiddleware())
dp.callback_query.middleware(AccessMiddleware())


def escape_html(text: str) -> str:
    return html.escape(text) if text else ""


@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    ans = "Добро пожаловать в MIPT CTF Bot! 🚀\nИспользуйте команду /tasks, чтобы посмотреть доступные задания."
    log_activity(message.from_user.id, message.from_user.username, message.text, ans)  # type: ignore
    await message.answer(ans)


@dp.message(Command("tasks"))
async def cmd_tasks(message: types.Message):
    categories = parser.get_tasks_by_category()

    if not categories:
        ans = "На данный момент нет доступных заданий."
        log_activity(message.from_user.id, message.from_user.username, message.text, ans)  # type: ignore
        await message.answer(ans)
        return

    text = "<b>🏆 Доступные задания 🏆</b>\n\n"

    keyboard = InlineKeyboardBuilder()

    for category, tasks in sorted(categories.items()):
        text += f"<b>📂 {escape_html(category.upper())}</b>\n"
        for task in sorted(tasks, key=lambda x: x.name):
            text += f"• <code>{escape_html(task.name)}</code>\n"
            keyboard.button(text=f"{task.name}", callback_data=f"task_{task.id}")
        text += "\n"

    keyboard.adjust(2)
    log_activity(message.from_user.id, message.from_user.username, message.text, text)  # type: ignore
    await message.answer(text, reply_markup=keyboard.as_markup())


@dp.callback_query(F.data.startswith("task_"))
async def callback_task(callback: types.CallbackQuery):
    task_id = callback.data.split("task_", 1)[1]  # type: ignore
    task = parser.get_task(task_id)

    if not task:
        ans = "Задание не найдено или скрыто."
        log_activity(callback.from_user.id, callback.from_user.username, f"Callback: {callback.data}", ans)  # type: ignore
        await callback.answer(ans, show_alert=True)
        return

    text = f"<b>{escape_html(task.name)}</b> [<i>{escape_html(task.category)}</i>]\n\n"
    text += f"{escape_html(task.description)}\n\n"

    if task.connection_info:
        text += f"<b>Подключение:</b> <code>{escape_html(task.connection_info)}</code>\n\n"
    if task.attribution:
        attr_html = escape_html(task.attribution)
        attr_html = re.sub(r'\[(.*?)\]\((.*?)\)', r'<a href="\2">\1</a>', attr_html)
        text += f"<i>{attr_html}</i>"

    log_activity(callback.from_user.id, callback.from_user.username, f"Callback: {callback.data}", text)  # type: ignore
    await callback.message.answer(text)  # type: ignore

    # Send files
    if task.files:
        for file_path in task.files:
            full_path = Path(settings.tasks_dir) / task.id / file_path
            if full_path.exists() and full_path.is_file():
                file_obj = FSInputFile(full_path)
                try:
                    await callback.message.answer_document(file_obj)  # type: ignore
                except Exception as e:
                    logging.error(f"Failed to send file {full_path}: {e}")
            else:
                logging.warning(f"File not found: {full_path}")
                await callback.message.answer(f"<i>Не удалось загрузить файл {escape_html(file_path)}.</i>")  # type: ignore

    await callback.answer()


async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
