from aiogram import F, Router
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery

from keyboards.menus import main_menu, savings_actions_kb, cancel_kb
from locales import t
from services import db
from services.formatters import format_money, parse_amount

router = Router()


class SavingStates(StatesGroup):
    name = State()
    target = State()
    add_amount = State()


@router.message(Command("savings"))
@router.message(F.text.in_({"🎯 Jamg‘armalar", "🎯 Накопления"}))
async def list_savings(message: Message, state: FSMContext):
    await state.clear()
    uid = message.from_user.id
    await db.ensure_user(uid, message.from_user.username, message.from_user.full_name)
    lang = await db.get_lang(uid)
    currency = "сум" if lang == "ru" else "so'm"
    items = await db.get_savings(uid)

    if not items:
        await message.answer(
            f"{t(lang, 'savings_list')}\n\n{t(lang, 'no_data')}\n\n"
            f"{t(lang, 'savings_create')} — /newsaving",
            parse_mode="HTML",
        )
        return

    await message.answer(t(lang, "savings_list"), parse_mode="HTML")
    for s in items:
        text = (
            f"<b>{s['name']}</b>\n"
            f"{format_money(s['current_amount'], currency)} / "
            f"{format_money(s['target_amount'], currency)} ({s['percent']}%)"
        )
        await message.answer(
            text,
            reply_markup=savings_actions_kb(lang, s["id"]),
            parse_mode="HTML",
        )
    await message.answer(f"{t(lang, 'savings_create')} — /newsaving")


@router.message(Command("newsaving"))
async def new_saving(message: Message, state: FSMContext):
    lang = await db.get_lang(message.from_user.id)
    await state.set_state(SavingStates.name)
    await message.answer(t(lang, "savings_name"), reply_markup=cancel_kb(lang))


@router.message(StateFilter(SavingStates.name), F.text)
async def saving_name(message: Message, state: FSMContext):
    lang = await db.get_lang(message.from_user.id)
    if message.text in (t(lang, "cancel"), "❌ Bekor qilish", "❌ Отмена"):
        await state.clear()
        await message.answer(t(lang, "cancel"), reply_markup=main_menu(lang))
        return
    await state.update_data(name=message.text.strip()[:80])
    await state.set_state(SavingStates.target)
    await message.answer(t(lang, "savings_target"))


@router.message(StateFilter(SavingStates.target), F.text)
async def saving_target(message: Message, state: FSMContext):
    lang = await db.get_lang(message.from_user.id)
    amount = parse_amount(message.text)
    if not amount:
        await message.answer(t(lang, "invalid_amount"))
        return
    data = await state.get_data()
    await db.create_saving(message.from_user.id, data["name"], amount)
    await state.clear()
    await message.answer(t(lang, "savings_created"), reply_markup=main_menu(lang))


@router.callback_query(F.data.startswith("saveadd:"))
async def saving_add_start(callback: CallbackQuery, state: FSMContext):
    saving_id = int(callback.data.split(":")[1])
    await state.update_data(saving_id=saving_id)
    lang = await db.get_lang(callback.from_user.id)
    await state.set_state(SavingStates.add_amount)
    await callback.message.answer(t(lang, "enter_amount"))
    await callback.answer()


@router.message(StateFilter(SavingStates.add_amount), F.text)
async def saving_add_amount(message: Message, state: FSMContext):
    lang = await db.get_lang(message.from_user.id)
    amount = parse_amount(message.text)
    if not amount:
        await message.answer(t(lang, "invalid_amount"))
        return
    data = await state.get_data()
    ok = await db.add_to_saving(message.from_user.id, data["saving_id"], amount)
    await state.clear()
    if ok:
        await message.answer(t(lang, "saved"), reply_markup=main_menu(lang))
    else:
        await message.answer(t(lang, "error"), reply_markup=main_menu(lang))
