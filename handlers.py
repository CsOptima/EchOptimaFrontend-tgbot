from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import FSInputFile
from aiogram.utils.chat_action import ChatActionSender

import config
import keyboards
from storage import UserStorage
from services import processor


class PostStates(StatesGroup):
    waiting_for_text = State()


router = Router()
storage = UserStorage()


@router.message(Command("start"))
async def cmd_start(message: types.Message):
    photo_file = FSInputFile(config.WELCOME_IMAGE_PATH)

    caption_text = (
        "Привет! Я — умный ассистент от проекта Echoptima, "
        "созданный специально для хакатона «МПИТ — 2025».\n\n"
        "Я умею превращать одну ссылку в целую серию готовых постов "
        "для разных соцсетей. Давай сэкономим твое время!\n\n"
        "Нажми кнопку ниже, чтобы начать ;-)"
    )

    await message.answer_photo(
        photo=photo_file,
        caption=caption_text,
        reply_markup=keyboards.get_start_keyboard()
    )

@router.callback_query(F.data == "write_post")
async def start_writing(callback: types.CallbackQuery, state: FSMContext):
    if storage.is_limit_reached(callback.from_user.id, config.MAX_ATTEMPTS):
        await send_limit_message(callback.message)
        await callback.answer()
        return

    await callback.message.answer("Отправьте мне ссылку на новость или пост:")
    await state.set_state(PostStates.waiting_for_text)
    await callback.answer()


@router.message(PostStates.waiting_for_text)
async def process_user_text(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    text = message.text

    storage.set_last_text(user_id, text)

    await run_generation_flow(message, user_id, text)

    await state.clear()


@router.callback_query(F.data == "rewrite_post")
async def rewrite_text(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    user_data = storage.get_user(user_id)

    if not user_data.last_text:
        await callback.message.answer("Ссылка не найдена или не работает. Пришли пожалуйста новую")
        return

    if storage.is_limit_reached(user_id, config.MAX_ATTEMPTS):
        await send_limit_message(callback.message)
        await callback.answer()
        return

    await callback.answer()

    await callback.message.answer("Перегенерирую старый текст...")
    await run_generation_flow(callback.message, user_id, user_data.last_text)


async def run_generation_flow(message: types.Message, user_id: int, text: str):
    """Общая логика вызова API и обновления лимитов"""

    wait_message = await message.answer("⏳ Думаю над вариантами...")

    try:
        async with ChatActionSender.typing(bot=message.bot, chat_id=message.chat.id):

            result = await processor.process_text(text)

        if not result.variants:
            await message.answer("API не вернул вариантов текста.")
            return

        storage.increment_attempts(user_id)
        count = len(result.variants)

        for index, item in enumerate(result.variants):
            title = item.get("title", "Без заголовка")
            body = item.get("body", "")
            hashtags = " ".join(item.get("hashtags", []))

            formatted_text = f"<b>Вариант {index + 1}: {title}</b>\n\n{body}\n\n{hashtags}"

            is_last_message = (index == count - 1)
            keyboard = keyboards.get_result_keyboard() if is_last_message else None

            if index == 0 and result.image_url:
                await message.answer_photo(
                    photo=result.image_url,
                    caption=formatted_text,
                    parse_mode="HTML",
                    reply_markup=keyboard
                )
            else:
                await message.answer(
                    text=formatted_text,
                    parse_mode="HTML",
                    reply_markup=keyboard
                )

    except Exception as e:
        print(f"Error: {e}")
        await message.answer("Произошла ошибка при генерации постов")

    finally:
        try:
            await wait_message.delete()
        except:
            pass

async def send_limit_message(message: types.Message):
    """Отправка сообщения о лимитах"""
    await message.answer(
        "У вас закончились лимиты — продолжите на сайте echoptima.ru",
        reply_markup=keyboards.get_limit_keyboard(config.SITE_URL)
    )