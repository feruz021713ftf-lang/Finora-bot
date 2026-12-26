from aiogram import F, Router
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery

from keyboards.menus import main_menu, wallet_type_kb, cancel_kb
from locales import t
from services import db
from services.formatters import format_money

router = Router()


class WalletStates(StatesGroup):
    name = State()
    wtype = State()


@router.message(Command("wallets"))
@router.message(F.text.in_({"👛 Hamyonlar", "👛 Кошельки"}))
async def list_wallets(message: Message, state: FSMContext):
    await state.clear()
    uid = message.from_user.id
    await db.ensure_user(uid, message.from_user.username, message.from_user.full_name)
    lang = await db.get_lang(uid)
    currency = "сум" if lang == "ru" else "so'm"
    wallets = await db.get_wallets(uid)

    lines = [t(lang, "wallet_list"), ""]
    if not wallets:
        lines.append(t(lang, "no_data"))
    else:
        for w in wallets:
            lines.append(f"• <b>{w['name']}</b> — {format_money(w['balance'], currency)}")
    lines.append(f"\n{t(lang, 'wallet_create')} — /newwallet")

    await message.answer("\n".join(lines), parse_mode="HTML")


@router.message(Command("newwallet"))
async def new_wallet(message: Message, state: FSMContext):
    lang = await db.get_lang(message.from_user.id)
    await state.set_state(WalletStates.name)
    await message.answer(t(lang, "wallet_name"), reply_markup=cancel_kb(lang))


@router.message(StateFilter(WalletStates.name), F.text)
async def wallet_name(message: Message, state: FSMContext):
    lang = await db.get_lang(message.from_user.id)
    if message.text in (t(lang, "cancel"), "❌ Bekor qilish", "❌ Отмена"):
        await state.clear()
        await message.answer(t(lang, "cancel"), reply_markup=main_menu(lang))
        return
    await state.update_data(name=message.text.strip()[:50])
    await state.set_state(WalletStates.wtype)
    await message.answer(
        t(lang, "choose_category") if False else "Turini tanlang / Выберите тип:",
        reply_markup=wallet_type_kb(lang),
    )


@router.callback_query(StateFilter(WalletStates.wtype), F.data.startswith("wtype:"))
async def wallet_type(callback: CallbackQuery, state: FSMContext):
    wtype = callback.data.split(":")[1]
    data = await state.get_data()
    lang = await db.get_lang(callback.from_user.id)
    await db.create_wallet(callback.from_user.id, data["name"], wtype)
    await state.clear()
    await callback.message.edit_text(
        t(lang, "wallet_created", name=data["name"])
    )
    await callback.message.answer(t(lang, "saved"), reply_markup=main_menu(lang))
    await callback.answer()
