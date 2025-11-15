from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton


def main_menu_keyboard():
    kb = InlineKeyboardBuilder()

    kb.row(
        InlineKeyboardButton(text="Everyday topics", callback_data="everyday")
    )
    kb.row(
        InlineKeyboardButton(text="Business topics", callback_data="business")
    )
    kb.row(
        InlineKeyboardButton(text="Social topics", callback_data="social")
    )

    return kb.as_markup()


def question_keyboard():
    kb = InlineKeyboardBuilder()

    kb.row(
        InlineKeyboardButton(text="Next question ▶", callback_data="next"),
        InlineKeyboardButton(text="Back to main menu ⬅️", callback_data="back")
    )

    return kb.as_markup()
