from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)

from locales import t
from services.db import EXPENSE_CATS, INCOME_CATS


def main_menu(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=t(lang, "menu_balance")),
                KeyboardButton(text=t(lang, "menu_stats")),
            ],
            [
                KeyboardButton(text=t(lang, "menu_income")),
                KeyboardButton(text=t(lang, "menu_expense")),
            ],
            [
                KeyboardButton(text=t(lang, "menu_wallets")),
                KeyboardButton(text=t(lang, "menu_budgets")),
            ],
            [
                KeyboardButton(text=t(lang, "menu_savings")),
                KeyboardButton(text=t(lang, "menu_debts")),
            ],
            [
                KeyboardButton(text=t(lang, "menu_settings")),
                KeyboardButton(text=t(lang, "menu_help")),
            ],
        ],
        resize_keyboard=True,
    )


def lang_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇺🇿 O‘zbek", callback_data="lang:uz"),
                InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang:ru"),
            ]
        ]
    )


def cancel_kb(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=t(lang, "cancel"))]],
        resize_keyboard=True,
    )


def categories_kb(lang: str, tx_type: str) -> InlineKeyboardMarkup:
    cats = INCOME_CATS if tx_type == "income" else EXPENSE_CATS
    buttons = []
    row = []
    for cat in cats:
        row.append(
            InlineKeyboardButton(
                text=t(lang, f"cat_{cat}"),
                callback_data=f"cat:{cat}",
            )
        )
        if len(row) == 2:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append(
        [InlineKeyboardButton(text=t(lang, "cancel"), callback_data="cancel")]
    )
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def wallets_kb(lang: str, wallets: list[dict]) -> InlineKeyboardMarkup:
    buttons = [
        [
            InlineKeyboardButton(
                text=f"{w['name']} ({w['balance']})",
                callback_data=f"wallet:{w['id']}",
            )
        ]
        for w in wallets
    ]
    buttons.append(
        [InlineKeyboardButton(text=t(lang, "cancel"), callback_data="cancel")]
    )
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def wallet_type_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "wallet_type_cash"), callback_data="wtype:cash"
                ),
                InlineKeyboardButton(
                    text=t(lang, "wallet_type_card"), callback_data="wtype:card"
                ),
            ],
            [
                InlineKeyboardButton(
                    text=t(lang, "wallet_type_bank"), callback_data="wtype:bank"
                ),
            ],
            [InlineKeyboardButton(text=t(lang, "cancel"), callback_data="cancel")],
        ]
    )


def debt_type_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "debt_lent"), callback_data="dtype:lent"
                ),
                InlineKeyboardButton(
                    text=t(lang, "debt_borrowed"), callback_data="dtype:borrowed"
                ),
            ],
            [InlineKeyboardButton(text=t(lang, "cancel"), callback_data="cancel")],
        ]
    )


def settings_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "settings_lang"), callback_data="settings:lang"
                )
            ],
            [
                InlineKeyboardButton(
                    text=t(lang, "settings_export"), callback_data="settings:export"
                )
            ],
        ]
    )


def savings_actions_kb(lang: str, saving_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "savings_add"),
                    callback_data=f"saveadd:{saving_id}",
                )
            ]
        ]
    )
