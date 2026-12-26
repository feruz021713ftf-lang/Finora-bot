from aiogram import F, Router
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery

from keyboards.menus import main_menu, categories_kb, cancel_kb
from locales import t
from services import db
from services.formatters import format_money, parse_amount

router = Router()


class BudgetStates(StatesGroup):
    category = State()
    limit = State()


@router.message(Command("budgets"))
@router.message(F.text.in_({"📋 Budjetlar", "📋 Бюджеты"}))
async def list_budgets(message: Message, state: FSMContext):
    await state.clear()
    uid = message.from_user.id
    await db.ensure_user(uid, message.from_user.username, message.from_user.full_name)
    lang = await db.get_lang(uid)
    currency = "сум" if lang == "ru" else "so'm"
    budgets = await db.get_budgets(uid)

    lines = [t(lang, "budget_list"), ""]
    if not budgets:
        lines.append(t(lang, "no_data"))
    else:
        for b in budgets:
            cat = t(lang, f"cat_{b['category']}")
            status = f" ⚠️ {t(lang, 'budget_over')}" if b["spent"] > b["limit_amount"] else ""
            lines.append(
                f"• <b>{cat}</b>{status}\n"
                f"  {t(lang, 'budget_spent')}: {format_money(b['spent'], currency)} / "
                f"{format_money(b['limit_amount'], currency)} ({b['percent']}%)\n"
                f"  {t(lang, 'budget_left')}: {format_money(b['remaining'], currency)}"
            )
    lines.append(f"\n{t(lang, 'budget_create')} — /newbudget")
    await message.answer("\n".join(lines), parse_mode="HTML")


@router.message(Command("newbudget"))
async def new_budget(message: Message, state: FSMContext):
    lang = await db.get_lang(message.from_user.id)
    await state.set_state(BudgetStates.category)
    await message.answer(
        t(lang, "choose_category"),
        reply_markup=categories_kb(lang, "expense"),
    )


@router.callback_query(StateFilter(BudgetStates.category), F.data.startswith("cat:"))
async def budget_category(callback: CallbackQuery, state: FSMContext):
    category = callback.data.split(":")[1]
    await state.update_data(category=category)
    lang = await db.get_lang(callback.from_user.id)
    await state.set_state(BudgetStates.limit)
    await callback.message.edit_text(t(lang, "budget_limit"))
    await callback.answer()


@router.message(StateFilter(BudgetStates.limit), F.text)
async def budget_limit(message: Message, state: FSMContext):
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
    await db.create_budget(message.from_user.id, data["category"], amount)
    await state.clear()
    await message.answer(t(lang, "budget_created"), reply_markup=main_menu(lang))
