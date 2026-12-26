from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import Message

from locales import t
from services import db
from services.formatters import format_money

router = Router()


@router.message(Command("stats"))
@router.message(F.text.in_({"📊 Statistika", "📊 Статистика"}))
async def show_stats(message: Message):
    uid = message.from_user.id
    await db.ensure_user(uid, message.from_user.username, message.from_user.full_name)
    lang = await db.get_lang(uid)
    currency = "сум" if lang == "ru" else "so'm"

    month = await db.month_totals(uid)
    cats = await db.expense_by_category(uid)
    recent = await db.recent_transactions(uid, 6)

    lines = [
        t(lang, "stats_title"),
        f"\n{t(lang, 'month_income')}: <b>{format_money(month['income'], currency)}</b>",
        f"{t(lang, 'month_expense')}: <b>{format_money(month['expense'], currency)}</b>",
        f"{t(lang, 'month_net')}: <b>{format_money(month['net'], currency)}</b>\n",
    ]

    if cats:
        lines.append(f"<b>{t(lang, 'top_categories')}</b>")
        for c in cats[:5]:
            cat_name = t(lang, f"cat_{c['category']}")
            lines.append(f"• {cat_name}: {format_money(c['total'], currency)}")
        lines.append("")

    if recent:
        lines.append(f"<b>{t(lang, 'recent_tx')}</b>")
        for tx in recent:
            sign = "+" if tx["type"] == "income" else "−"
            cat_name = t(lang, f"cat_{tx['category']}")
            note = f" — {tx['note']}" if tx.get("note") else ""
            lines.append(
                f"{sign}{format_money(tx['amount'], currency)} | {cat_name}{note}"
            )
    else:
        lines.append(t(lang, "no_data"))

    await message.answer("\n".join(lines), parse_mode="HTML")
