# FINORA Bot — Smart Money Assistant

Telegram bot (Python + **aiogram 3** + SQLite).

Shaxsiy moliya: daromad, xarajat, hamyon, budjet, jamg‘arma, qarz.

## Imkoniyatlar

- 💰 Balans va oylik statistika
- ➕ / ➖ Daromad va xarajat qo‘shish
- 👛 Hamyonlar
- 📋 Budjetlar (kategoriya limiti)
- 🎯 Jamg‘arma maqsadlari
- 🤝 Qarzlar (berdim / oldim)
- 🇺🇿 / 🇷🇺 O‘zbek va Rus tillari
- 📤 JSON eksport

## O‘rnatish

```bash
cd FINORA_BOT
python -m venv venv

# Windows
venv\Scripts\activate
# Linux / macOS
source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
```

`.env` ichida:

```
BOT_TOKEN=123456:ABC-your-token-from-BotFather
ADMIN_IDS=your_telegram_id
```

## Ishga tushirish

```bash
python bot.py
```

## Buyruqlar

| Buyruq | Tavsif |
|--------|--------|
| `/start` | Bosh menyu |
| `/balance` | Balans |
| `/income` | Daromad |
| `/expense` | Xarajat |
| `/stats` | Statistika |
| `/wallets` | Hamyonlar |
| `/newwallet` | Yangi hamyon |
| `/budgets` | Budjetlar |
| `/newbudget` | Yangi budjet |
| `/savings` | Jamg‘armalar |
| `/newsaving` | Yangi maqsad |
| `/debts` | Qarzlar |
| `/newdebt` | Yangi qarz |
| `/lang` | Til |
| `/help` | Yordam |

## Token olish

1. Telegramda [@BotFather](https://t.me/BotFather) oching
2. `/newbot` — nom va username bering
3. Berilgan tokenni `.env` ga yozing

## Eslatma

Ma’lumotlar lokal `data/finora.db` SQLite faylida saqlanadi.
Har bir foydalanuvchi o‘z ma’lumotlariga ega (user_id bo‘yicha).
