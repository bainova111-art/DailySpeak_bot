import os
import random
import logging
import asyncio
from dotenv import load_dotenv

from aiogram import Bot, Dispatcher
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command

from questions import business_questions, social_questions, everyday_questions
from keyboards import main_menu_keyboard, question_keyboard

load_dotenv()
TOKEN = os.getenv("TG_BOT_TOKEN")

if not TOKEN:
    raise RuntimeError("TG_BOT_TOKEN not set in .env")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

bot = Bot(token=TOKEN)
dp = Dispatcher()

# Простая in-memory система хранения состояния пользователей.
# Структура: {user_id: {"category": "business"/"social"/"everyday", "last_question": "..." } }
user_state = {}

def get_random_question_for(category: str) -> str:
    if category == "business":
        pool = business_questions
    elif category == "social":
        pool = social_questions
    else:
        pool = everyday_questions

    if not pool:
        return "No questions are available in this category."

    return random.choice(pool)

@dp.message(Command(commands=["start"]))
async def start_handler(message: Message):
    user_id = message.from_user.id
    # Сброс состояния при новом /start
    user_state.pop(user_id, None)
    await message.answer(
        "Welcome to DailySpeak_bot! Choose a topic to practice English:",
        reply_markup=main_menu_keyboard()
    )

@dp.callback_query(lambda c: c.data in ["business", "social", "everyday"])
async def category_chosen_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    category = callback.data  # "business" | "social" | "everyday"
    # Сохраняем состояние
    user_state[user_id] = {"category": category}
    question = get_random_question_for(category)
    # Сохраним последний вопрос (опционально)
    user_state[user_id]["last_question"] = question
    await callback.message.edit_text(
        f"Category: *{category.capitalize()}*\n\n{question}",
        parse_mode="Markdown",
        reply_markup=question_keyboard()
    )
    await callback.answer()  # убираем "часики" у пользователя

@dp.callback_query(lambda c: c.data == "next")
async def next_question_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    state = user_state.get(user_id)
    if not state or "category" not in state:
        # Если не знаем категорию — вернём в главное меню
        await callback.message.edit_text(
            "Please choose a category first.",
            reply_markup=main_menu_keyboard()
        )
        await callback.answer()
        return

    category = state["category"]
    question = get_random_question_for(category)
    # Опционально: избежать повтора последнего вопроса
    last = state.get("last_question")
    tries = 0
    while tries < 5 and question == last:
        question = get_random_question_for(category)
        tries += 1

    user_state[user_id]["last_question"] = question

    # Обновляем текст сообщения (карточка)
    try:
        await callback.message.edit_text(
            f"Category: *{category.capitalize()}*\n\n{question}",
            parse_mode="Markdown",
            reply_markup=question_keyboard()
        )
    except Exception as e:
        logger.exception("Failed to edit message for next question: %s", e)
        # Если не удалось редактировать (например, удалили сообщение), просто отправим новое
        await callback.message.answer(
            f"Category: *{category.capitalize()}*\n\n{question}",
            parse_mode="Markdown",
            reply_markup=question_keyboard()
        )
    await callback.answer()


@dp.callback_query(lambda c: c.data == "back")
async def back_to_main_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    # Сбрасываем состояние
    user_state.pop(user_id, None)
    try:
        await callback.message.edit_text(
            "Back to main menu. Choose a topic:",
            reply_markup=main_menu_keyboard()
        )
    except Exception:
        # Если не можем редактировать (сообщение удалено) — отправим новое
        await callback.message.answer(
            "Back to main menu. Choose a topic:",
            reply_markup=main_menu_keyboard()
        )
    await callback.answer()

async def main():
    try:
        logger.info("Starting bot...")
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())
