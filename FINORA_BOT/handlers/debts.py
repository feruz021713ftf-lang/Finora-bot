from aiogram import F, Router
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery

from keyboards.menus import main_menu, debt_type_kb, cancel_kb
from locales import t
from services import db
from services.formatters import format_money, parse_amount

router = Router()


class DebtStates(StatesGroup):
    dtype = State()
    person = State()
    amount = State()


@router.message(Command("debts"))
@router.message(F.text.in_({"🤝 Qarzlar", "🤝 Долги"}))
async def list_debts(message: Message, state: FSMContext):
    await state.clear()
    uid = message.from_user.id
    await db.ensure_user(uid, message.from_user.username, message.from_user.full_name)
    lang = await db.get_lang(uid)
    currency = "сум" if lang == "ru" else "so'm"
    debts = await db.get_debts(uid)

    lines = [t(lang, "debt_list"), ""]
    if not debts:
        lines.append(t(lang, "no_data"))
    else:
        for d in debts:
            dtype = t(lang, "debt_lent" if d["debt_type"] == "lent" else "debt_borrowed")
            lines.append(
                f"• <b>{d['person_name']}</b> ({dtype})\n"
                f"  {format_money(d['amount'], currency)} · "
                f"{t(lang, 'debt_remaining')}: {format_money(d['remaining'], currency)}"
            )
    lines.append(f"\n{t(lang, 'debt_create')} — /newdebt")
    await message.answer("\n".join(lines), parse_mode="HTML")


@router.message(Command("newdebt"))
async def new_debt(message: Message, state: FSMContext):
    lang = await db.get_lang(message.from_user.id)
    await state.set_state(DebtStates.dtype)
    await message.answer(t(lang, "choose_category") if False else "Tur:", reply_markup=debt_type_kb(lang))


@router.callback_query(StateFilter(DebtStates.dtype), F.data.startswith("dtype:"))
async def debt_type(callback: CallbackQuery, state: FSMContext):
    dtype = callback.data.split(":")[1]
    await state.update_data(dtype=dtype)
    lang = await db.get_lang(callback.from_user.id)
    await state.set_state(DebtStates.person)
    await callback.message.edit_text(t(lang, "debt_person"))
    await callback.answer()


@router.message(StateFilter(DebtStates.person), F.text)
async def debt_person(message: Message, state: FSMContext):
    lang = await db.get_lang(message.from_user.id)
    if message.text in (t(lang, "cancel"), "❌ Bekor qilish", "❌ Отмена"):
        await state.clear()
        await message.answer(t(lang, "cancel"), reply_markup=main_menu(lang))
        return
    await state.update_data(person=message.text.strip()[:80])
    await state.set_state(DebtStates.amount)
    await message.answer(t(lang, "debt_amount"))


@router.message(StateFilter(DebtStates.amount), F.text)
async def debt_amount(message: Message, state: FSMContext):
    lang = await db.get_lang(message.from_user.id)
    amount = parse_amount(message.text)
    if not amount:
        await message.answer(t(lang, "invalid_amount"))
        return
    data = await state.get_data()
    await db.create_debt(
        message.from_user.id,
        data["person"],
        amount,
        data["dtype"],
    )
    await state.clear()
    await message.answer(t(lang, "debt_created"), reply_markup=main_menu(lang))
