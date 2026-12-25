"""Language support. Source strings are Turkish; lang_en.py holds the English ones.

To add a language: copy lang_en.py, translate the values, and register it in CATALOGS and LANGUAGES.
"""
from __future__ import annotations

import ctypes
import os
import sys

from lang_cat import CAT
from lang_en import EN

LANGUAGES = {"auto": "Otomatik / Automatic", "tr": "Türkçe", "en": "English"}
CATALOGS: dict[str, dict[str, str]] = {"tr": {}, "en": EN}
_current = "tr"
_pet = "dog"


class Msg(str):
    """Translated text that remembers its source string, so rules can match titles in any language."""
    key: str


def t(key: str, *args) -> Msg:
    text = CATALOGS[_current].get(key, key)
    if _pet == "cat":
        text = CAT[_current].get(key, text)
    msg = Msg(text.format(*args) if args else text)
    msg.key = getattr(key, "key", key)
    return msg


def source(text: str) -> str:
    return getattr(text, "key", text)


def detect() -> str:
    """The installer's choice if there is one; otherwise Turkish if Windows is displayed in Turkish or uses
    Turkish regional formats, else English."""
    try:
        with open(os.path.join(os.path.dirname(sys.executable), "install.ini"), encoding="utf-8-sig", errors="replace") as f:
            chosen = f.read()
        if "language=" in chosen:
            return "tr" if "language=turkish" in chosen else "en"
    except OSError:
        pass
    k = ctypes.windll.kernel32
    return "tr" if 0x1F in (k.GetUserDefaultUILanguage() & 0x3FF, k.GetUserDefaultLCID() & 0x3FF) else "en"


def set_language(code: str) -> None:
    global _current
    _current = code if code in CATALOGS else detect()


def language() -> str:
    return _current


def set_pet(kind: str) -> None:
    """"dog" or "cat": some sentences differ (bark or meow)."""
    global _pet
    _pet = kind
