"""SQLite database layer for FINORA bot."""
from __future__ import annotations

import aiosqlite
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    full_name TEXT,
    lang TEXT DEFAULT 'uz',
    created_at TEXT
);

CREATE TABLE IF NOT EXISTS wallets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    type TEXT DEFAULT 'cash',
    balance INTEGER DEFAULT 0,
    created_at TEXT,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    type TEXT NOT NULL,
    amount INTEGER NOT NULL,
    category TEXT NOT NULL,
    wallet_id INTEGER,
    note TEXT DEFAULT '',
    date TEXT NOT NULL,
    created_at TEXT,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (wallet_id) REFERENCES wallets(id)
);

CREATE TABLE IF NOT EXISTS budgets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    category TEXT NOT NULL,
    limit_amount INTEGER NOT NULL,
    created_at TEXT,
    UNIQUE(user_id, category),
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE IF NOT EXISTS savings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    target_amount INTEGER NOT NULL,
    current_amount INTEGER DEFAULT 0,
    created_at TEXT,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE IF NOT EXISTS debts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    person_name TEXT NOT NULL,
    amount INTEGER NOT NULL,
    paid_amount INTEGER DEFAULT 0,
    debt_type TEXT NOT NULL,
    note TEXT DEFAULT '',
    created_at TEXT,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);
"""

INCOME_CATS = ["salary", "freelance", "business", "other_income"]
EXPENSE_CATS = [
    "food", "transport", "housing", "utilities",
    "health", "shopping", "communication", "entertainment", "other_expense"
]


def _now() -> str:
    return datetime.utcnow().isoformat()


def month_range() -> tuple[str, str]:
    now = datetime.now()
    start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    if now.month == 12:
        end = now.replace(year=now.year + 1, month=1, day=1)
    else:
        end = now.replace(month=now.month + 1, day=1)
    return start.strftime("%Y-%m-%d"), end.strftime("%Y-%m-%d")


async def get_db() -> aiosqlite.Connection:
    Path(config.DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    db = await aiosqlite.connect(config.DB_PATH)
    db.row_factory = aiosqlite.Row
    await db.executescript(SCHEMA)
    await db.commit()
    return db


async def ensure_user(user_id: int, username: str | None, full_name: str | None) -> dict:
    db = await get_db()
    try:
        cur = await db.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
        row = await cur.fetchone()
        if row:
            return dict(row)
        await db.execute(
            "INSERT INTO users (user_id, username, full_name, lang, created_at) VALUES (?,?,?,?,?)",
            (user_id, username or "", full_name or "", "uz", _now()),
        )
        # Default wallets
        await db.execute(
            "INSERT INTO wallets (user_id, name, type, balance, created_at) VALUES (?,?,?,?,?)",
            (user_id, "Naqd pul", "cash", 0, _now()),
        )
        await db.execute(
            "INSERT INTO wallets (user_id, name, type, balance, created_at) VALUES (?,?,?,?,?)",
            (user_id, "Bank kartasi", "card", 0, _now()),
        )
        await db.commit()
        cur = await db.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
        row = await cur.fetchone()
        return dict(row)
    finally:
        await db.close()


async def get_lang(user_id: int) -> str:
    db = await get_db()
    try:
        cur = await db.execute("SELECT lang FROM users WHERE user_id = ?", (user_id,))
        row = await cur.fetchone()
        return row["lang"] if row else "uz"
    finally:
        await db.close()


async def set_lang(user_id: int, lang: str) -> None:
    db = await get_db()
    try:
        await db.execute("UPDATE users SET lang = ? WHERE user_id = ?", (lang, user_id))
        await db.commit()
    finally:
        await db.close()


async def get_wallets(user_id: int) -> list[dict]:
    db = await get_db()
    try:
        cur = await db.execute(
            "SELECT * FROM wallets WHERE user_id = ? ORDER BY id", (user_id,)
        )
        rows = await cur.fetchall()
        return [dict(r) for r in rows]
    finally:
        await db.close()


async def create_wallet(user_id: int, name: str, wtype: str = "cash") -> int:
    db = await get_db()
    try:
        cur = await db.execute(
            "INSERT INTO wallets (user_id, name, type, balance, created_at) VALUES (?,?,?,?,?)",
            (user_id, name, wtype, 0, _now()),
        )
        await db.commit()
        return cur.lastrowid
    finally:
        await db.close()


async def total_balance(user_id: int) -> int:
    wallets = await get_wallets(user_id)
    return sum(w["balance"] or 0 for w in wallets)


async def add_transaction(
    user_id: int,
    tx_type: str,
    amount: int,
    category: str,
    wallet_id: int,
    note: str = "",
    date: str | None = None,
) -> int:
    db = await get_db()
    try:
        d = date or datetime.now().strftime("%Y-%m-%d")
        cur = await db.execute(
            """INSERT INTO transactions
               (user_id, type, amount, category, wallet_id, note, date, created_at)
               VALUES (?,?,?,?,?,?,?,?)""",
            (user_id, tx_type, amount, category, wallet_id, note, d, _now()),
        )
        delta = amount if tx_type == "income" else -amount
        await db.execute(
            "UPDATE wallets SET balance = balance + ? WHERE id = ? AND user_id = ?",
            (delta, wallet_id, user_id),
        )
        await db.commit()
        return cur.lastrowid
    finally:
        await db.close()


async def month_totals(user_id: int) -> dict[str, int]:
    start, end = month_range()
    db = await get_db()
    try:
        cur = await db.execute(
            """SELECT type, SUM(amount) as total FROM transactions
               WHERE user_id = ? AND date >= ? AND date < ?
               GROUP BY type""",
            (user_id, start, end),
        )
        rows = await cur.fetchall()
        income = expense = 0
        for r in rows:
            if r["type"] == "income":
                income = r["total"] or 0
            elif r["type"] == "expense":
                expense = r["total"] or 0
        return {"income": income, "expense": expense, "net": income - expense}
    finally:
        await db.close()


async def recent_transactions(user_id: int, limit: int = 8) -> list[dict]:
    db = await get_db()
    try:
        cur = await db.execute(
            """SELECT * FROM transactions WHERE user_id = ?
               ORDER BY date DESC, id DESC LIMIT ?""",
            (user_id, limit),
        )
        return [dict(r) for r in await cur.fetchall()]
    finally:
        await db.close()


async def expense_by_category(user_id: int) -> list[dict]:
    start, end = month_range()
    db = await get_db()
    try:
        cur = await db.execute(
            """SELECT category, SUM(amount) as total FROM transactions
               WHERE user_id = ? AND type = 'expense' AND date >= ? AND date < ?
               GROUP BY category ORDER BY total DESC""",
            (user_id, start, end),
        )
        return [dict(r) for r in await cur.fetchall()]
    finally:
        await db.close()


async def create_budget(user_id: int, category: str, limit_amount: int) -> None:
    db = await get_db()
    try:
        await db.execute(
            """INSERT INTO budgets (user_id, category, limit_amount, created_at)
               VALUES (?,?,?,?)
               ON CONFLICT(user_id, category) DO UPDATE SET limit_amount = excluded.limit_amount""",
            (user_id, category, limit_amount, _now()),
        )
        await db.commit()
    finally:
        await db.close()


async def get_budgets(user_id: int) -> list[dict]:
    db = await get_db()
    try:
        cur = await db.execute("SELECT * FROM budgets WHERE user_id = ?", (user_id,))
        budgets = [dict(r) for r in await cur.fetchall()]
        start, end = month_range()
        for b in budgets:
            cur2 = await db.execute(
                """SELECT COALESCE(SUM(amount),0) as spent FROM transactions
                   WHERE user_id = ? AND type = 'expense' AND category = ?
                   AND date >= ? AND date < ?""",
                (user_id, b["category"], start, end),
            )
            row = await cur2.fetchone()
            spent = row["spent"] or 0
            b["spent"] = spent
            b["remaining"] = max(0, b["limit_amount"] - spent)
            b["percent"] = min(100, int(spent / b["limit_amount"] * 100)) if b["limit_amount"] else 0
        return budgets
    finally:
        await db.close()


async def create_saving(user_id: int, name: str, target: int) -> int:
    db = await get_db()
    try:
        cur = await db.execute(
            "INSERT INTO savings (user_id, name, target_amount, current_amount, created_at) VALUES (?,?,?,?,?)",
            (user_id, name, target, 0, _now()),
        )
        await db.commit()
        return cur.lastrowid
    finally:
        await db.close()


async def get_savings(user_id: int) -> list[dict]:
    db = await get_db()
    try:
        cur = await db.execute(
            "SELECT * FROM savings WHERE user_id = ? ORDER BY id DESC", (user_id,)
        )
        items = [dict(r) for r in await cur.fetchall()]
        for s in items:
            t = s["target_amount"] or 1
            s["percent"] = min(100, int((s["current_amount"] or 0) / t * 100))
        return items
    finally:
        await db.close()


async def add_to_saving(user_id: int, saving_id: int, amount: int) -> bool:
    db = await get_db()
    try:
        cur = await db.execute(
            "SELECT * FROM savings WHERE id = ? AND user_id = ?", (saving_id, user_id)
        )
        row = await cur.fetchone()
        if not row:
            return False
        await db.execute(
            "UPDATE savings SET current_amount = current_amount + ? WHERE id = ?",
            (amount, saving_id),
        )
        await db.commit()
        return True
    finally:
        await db.close()


async def create_debt(
    user_id: int, person: str, amount: int, debt_type: str, note: str = ""
) -> int:
    db = await get_db()
    try:
        cur = await db.execute(
            """INSERT INTO debts
               (user_id, person_name, amount, paid_amount, debt_type, note, created_at)
               VALUES (?,?,?,?,?,?,?)""",
            (user_id, person, amount, 0, debt_type, note, _now()),
        )
        await db.commit()
        return cur.lastrowid
    finally:
        await db.close()


async def get_debts(user_id: int) -> list[dict]:
    db = await get_db()
    try:
        cur = await db.execute(
            "SELECT * FROM debts WHERE user_id = ? ORDER BY id DESC", (user_id,)
        )
        items = [dict(r) for r in await cur.fetchall()]
        for d in items:
            d["remaining"] = max(0, (d["amount"] or 0) - (d["paid_amount"] or 0))
        return items
    finally:
        await db.close()


async def export_user_data(user_id: int) -> dict[str, Any]:
    db = await get_db()
    try:
        result: dict[str, Any] = {"user_id": user_id, "exported_at": _now()}
        for table in ("wallets", "transactions", "budgets", "savings", "debts"):
            cur = await db.execute(f"SELECT * FROM {table} WHERE user_id = ?", (user_id,))
            result[table] = [dict(r) for r in await cur.fetchall()]
        return result
    finally:
        await db.close()
