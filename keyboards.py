from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def get_start_keyboard() -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(text="✍️ Написать посты", callback_data="write_post")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_result_keyboard() -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(text="🔄 Переписать этот пост", callback_data="rewrite_post")],
        [InlineKeyboardButton(text="📝 Написать новый пост", callback_data="write_post")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_limit_keyboard(url: str) -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(text="Перейти на сайт", url=url)]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)