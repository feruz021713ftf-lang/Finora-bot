"""Money and text formatters."""


def format_money(amount: int, currency: str = "so'm") -> str:
    amount = int(amount or 0)
    sign = "-" if amount < 0 else ""
    abs_val = abs(amount)
    formatted = f"{abs_val:,}".replace(",", " ")
    return f"{sign}{formatted} {currency}"


def parse_amount(text: str) -> int | None:
    if not text:
        return None
    cleaned = (
        text.strip()
        .lower()
        .replace("so'm", "")
        .replace("сум", "")
        .replace("uzs", "")
        .replace(" ", "")
        .replace(",", "")
        .replace("'", "")
    )
    # ming / тыс
    mult = 1
    if cleaned.endswith("ming") or cleaned.endswith("тыс"):
        cleaned = cleaned.replace("ming", "").replace("тыс", "")
        mult = 1000
    elif cleaned.endswith("mln") or cleaned.endswith("млн"):
        cleaned = cleaned.replace("mln", "").replace("млн", "")
        mult = 1_000_000
    try:
        val = int(float(cleaned) * mult)
        return val if val > 0 else None
    except ValueError:
        return None
