import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
ADMIN_IDS = [
    int(x.strip())
    for x in os.getenv("ADMIN_IDS", "").split(",")
    if x.strip().isdigit()
]

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "finora.db")

# Default currency
CURRENCY = "so'm"
CURRENCY_RU = "сум"
