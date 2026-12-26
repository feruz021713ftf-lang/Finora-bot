from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, CallbackQuery

from keyboards.menus import main_menu, lang_keyboard
from locales import t
from services import db

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message):
    user = message.from_user
    await db.ensure_user(user.id, user.username, user.full_name)
    lang = await db.get_lang(user.id)
    await message.answer(
        t(lang, "start"),
        reply_markup=main_menu(lang),
        parse_mode="HTML",
    )


@router.message(Command("help"))
@router.message(F.text.in_({"❓ Yordam", "❓ Помощь"}))
async def cmd_help(message: Message):
    lang = await db.get_lang(message.from_user.id)
    await message.answer(t(lang, "help"), parse_mode="HTML")


@router.message(Command("lang"))
async def cmd_lang(message: Message):
    lang = await db.get_lang(message.from_user.id)
    await message.answer(t(lang, "choose_lang"), reply_markup=lang_keyboard())


@router.callback_query(F.data.startswith("lang:"))
async def on_lang(callback: CallbackQuery):
    lang = callback.data.split(":")[1]
    await db.ensure_user(
        callback.from_user.id,
        callback.from_user.username,
        callback.from_user.full_name,
    )
    await db.set_lang(callback.from_user.id, lang)
    await callback.message.edit_text(t(lang, "lang_set"))
    await callback.message.answer(
        t(lang, "start"),
        reply_markup=main_menu(lang),
        parse_mode="HTML",
    )
    await callback.answer()


@router.callback_query(F.data == "cancel")
async def on_cancel(callback: CallbackQuery):
    lang = await db.get_lang(callback.from_user.id)
    await callback.message.edit_text(t(lang, "cancel"))
    await callback.answer()
