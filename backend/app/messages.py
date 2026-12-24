
"""Localised text for audit flags and letters, taken from locales/*.json."""

import json
from functools import lru_cache
from pathlib import Path

LOCALES_DIR = Path(__file__).resolve().parents[2] / "locales"
LANGUAGES = ("en", "hi", "te")

@lru_cache
def load_locale(lang):
    if lang not in LANGUAGES:
        raise ValueError(f"Unsupported language: {lang}")

    path = LOCALES_DIR / f"{lang}.json"
    return json.loads(path.read_text(encoding="utf-8"))

def template_key(flag):
    if flag["check"] != "C3":
        return flag["check"]

    return (
        "C3_balance"
        if flag["params"].get("type") == "balance"
        else "C3_total"
    )

def localise(flags, lang):
    """Replace each flag's message and calculation with reviewed templates."""
    locale = load_locale(lang)

    for flag in flags:
        key = template_key(flag)
        flag["message"] = locale["explain"][key].format(**flag["params"])
        flag["calculation"] = [
            locale["calc"][key].format(**flag["params"])
        ]

    return flags