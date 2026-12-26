from aiogram import F, Router
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery

from keyboards.menus import categories_kb, wallets_kb, main_menu, cancel_kb
from locales import t
from services import db
from services.formatters import format_money, parse_amount

router = Router()


class TxStates(StatesGroup):
    amount = State()
    category = State()
    wallet = State()
    note = State()


@router.message(Command("income"))
@router.message(F.text.in_({"➕ Daromad", "➕ Доход"}))
async def start_income(message: Message, state: FSMContext):
    await state.clear()
    await state.update_data(tx_type="income")
    lang = await db.get_lang(message.from_user.id)
    await state.set_state(TxStates.amount)
    await message.answer(t(lang, "enter_amount"), reply_markup=cancel_kb(lang))


@router.message(Command("expense"))
@router.message(F.text.in_({"➖ Xarajat", "➖ Расход"}))
async def start_expense(message: Message, state: FSMContext):
    await state.clear()
    await state.update_data(tx_type="expense")
    lang = await db.get_lang(message.from_user.id)
    await state.set_state(TxStates.amount)
    await message.answer(t(lang, "enter_amount"), reply_markup=cancel_kb(lang))


@router.message(StateFilter(TxStates.amount), F.text)
async def process_amount(message: Message, state: FSMContext):
    lang = await db.get_lang(message.from_user.id)
    if message.text in (t(lang, "cancel"), "❌ Bekor qilish", "❌ Отмена"):
        await state.clear()
        await message.answer(t(lang, "cancel"), reply_markup=main_menu(lang))
        return

    amount = parse_amount(message.text)
    if not amount:
        await message.answer(t(lang, "invalid_amount"))
        return

    data = await state.get_data()
    await state.update_data(amount=amount)
    await state.set_state(TxStates.category)
    await message.answer(
        t(lang, "choose_category"),
        reply_markup=categories_kb(lang, data["tx_type"]),
    )


@router.callback_query(StateFilter(TxStates.category), F.data.startswith("cat:"))
async def process_category(callback: CallbackQuery, state: FSMContext):
    category = callback.data.split(":")[1]
    await state.update_data(category=category)
    lang = await db.get_lang(callback.from_user.id)
    wallets = await db.get_wallets(callback.from_user.id)
    if not wallets:
        await state.clear()
        await callback.message.edit_text(t(lang, "no_wallets"))
        await callback.answer()
        return
    await state.set_state(TxStates.wallet)
    await callback.message.edit_text(
        t(lang, "choose_wallet"),
        reply_markup=wallets_kb(lang, wallets),
    )
    await callback.answer()


@router.callback_query(StateFilter(TxStates.wallet), F.data.startswith("wallet:"))
async def process_wallet(callback: CallbackQuery, state: FSMContext):
    wallet_id = int(callback.data.split(":")[1])
    await state.update_data(wallet_id=wallet_id)
    lang = await db.get_lang(callback.from_user.id)
    await state.set_state(TxStates.note)
    await callback.message.edit_text(t(lang, "enter_note"))
    await callback.answer()


@router.message(StateFilter(TxStates.note), F.text)
async def process_note(message: Message, state: FSMContext):
    lang = await db.get_lang(message.from_user.id)
    note = "" if message.text.strip() in ("/skip", "-") else message.text.strip()
    data = await state.get_data()
    currency = "сум" if lang == "ru" else "so'm"

    try:
        await db.add_transaction(
            user_id=message.from_user.id,
            tx_type=data["tx_type"],
            amount=data["amount"],
            category=data["category"],
            wallet_id=data["wallet_id"],
            note=note,
        )
        key = "income_added" if data["tx_type"] == "income" else "expense_added"
        await message.answer(
            t(lang, key, amount=format_money(data["amount"], currency)),
            reply_markup=main_menu(lang),
            parse_mode="HTML",
        )
    except Exception:
        await message.answer(t(lang, "error"), reply_markup=main_menu(lang))
    await state.clear()
