"""
FINORA Telegram Bot — Smart Money Assistant
aiogram 3.x + SQLite
"""
from __future__ import annotations

import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

import config
from handlers import start, balance, transactions, stats, wallets, budgets, savings, debts, settings

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger("finora")


async def main() -> None:
    if not config.BOT_TOKEN:
        logger.error("BOT_TOKEN topilmadi! .env faylida BOT_TOKEN=... yozing.")
        sys.exit(1)

    bot = Bot(
        token=config.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=MemoryStorage())

    dp.include_router(start.router)
    dp.include_router(balance.router)
    dp.include_router(transactions.router)
    dp.include_router(stats.router)
    dp.include_router(wallets.router)
    dp.include_router(budgets.router)
    dp.include_router(savings.router)
    dp.include_router(debts.router)
    dp.include_router(settings.router)

    logger.info("FINORA bot ishga tushmoqda...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
