from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import Message

from locales import t
from services import db
from services.formatters import format_money

router = Router()


@router.message(Command("balance"))
@router.message(F.text.in_({"💰 Balans", "💰 Баланс"}))
async def show_balance(message: Message):
    uid = message.from_user.id
    await db.ensure_user(uid, message.from_user.username, message.from_user.full_name)
    lang = await db.get_lang(uid)
    currency = "сум" if lang == "ru" else "so'm"

    total = await db.total_balance(uid)
    month = await db.month_totals(uid)
    wallets = await db.get_wallets(uid)

    lines = [
        t(lang, "balance_title"),
        f"<b>{format_money(total, currency)}</b>\n",
        f"{t(lang, 'month_income')}: {format_money(month['income'], currency)}",
        f"{t(lang, 'month_expense')}: {format_money(month['expense'], currency)}",
        f"{t(lang, 'month_net')}: {format_money(month['net'], currency)}\n",
    ]
    for w in wallets:
        lines.append(f"• {w['name']}: {format_money(w['balance'], currency)}")

    await message.answer("\n".join(lines), parse_mode="HTML")
