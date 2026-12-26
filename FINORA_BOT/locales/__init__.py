from locales.uz import TEXTS as UZ
from locales.ru import TEXTS as RU

LANGS = {"uz": UZ, "ru": RU}


def t(lang: str, key: str, **kwargs) -> str:
    texts = LANGS.get(lang) or UZ
    value = texts.get(key) or UZ.get(key) or key
    if kwargs:
        try:
            return value.format(**kwargs)
        except (KeyError, ValueError):
            return value
    return value
