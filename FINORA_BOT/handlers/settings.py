import json
from io import BytesIO

from aiogram import F, Router
from aiogram.types import Message, CallbackQuery, BufferedInputFile

from keyboards.menus import settings_kb, lang_keyboard, main_menu
from locales import t
from services import db

router = Router()


@router.message(F.text.in_({"⚙️ Sozlamalar", "⚙️ Настройки"}))
async def settings_menu(message: Message):
    lang = await db.get_lang(message.from_user.id)
    await message.answer(
        t(lang, "settings_title"),
        reply_markup=settings_kb(lang),
        parse_mode="HTML",
    )


@router.callback_query(F.data == "settings:lang")
async def settings_lang(callback: CallbackQuery):
    lang = await db.get_lang(callback.from_user.id)
    await callback.message.edit_text(
        t(lang, "choose_lang"),
        reply_markup=lang_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data == "settings:export")
async def settings_export(callback: CallbackQuery):
    uid = callback.from_user.id
    lang = await db.get_lang(uid)
    data = await db.export_user_data(uid)
    content = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
    file = BufferedInputFile(content, filename=f"finora_export_{uid}.json")
    await callback.message.answer_document(file, caption=t(lang, "export_done"))
    await callback.answer()
