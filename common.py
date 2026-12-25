"""Watchdog modüllerinin ortak parçaları."""
from __future__ import annotations

import winreg
from dataclasses import dataclass, field
from datetime import datetime

from i18n import t

HIGH, MEDIUM, LOW = 3, 2, 1
SEV_NAME = {HIGH: "YÜKSEK", MEDIUM: "ORTA", LOW: "BİLGİ"}


def sev_name(severity: int) -> str:
    return t(SEV_NAME[severity])


CREATE_NO_WINDOW = 0x08000000


@dataclass
class Alert:
    severity: int
    title: str
    detail: str = ""
    key: str | None = None  # aynı anahtar cooldown süresince tekrar uyarmaz
    when: datetime = field(default_factory=datetime.now)
    seen: bool = False
    facts: list[str] = field(default_factory=list)  # teknik ayrıntı satırları
    advice: str | None = None  # doluysa ADVICE listesindeki genel açıklamanın yerine geçer
    comment: str = ""  # en sonda gösterilen sade yorum
    trust_key: str | None = None  # doluysa pencerede "Bunu tanıyorum" düğmesi çıkar
    trust_label: str = ""
    suspects: list[tuple] = field(default_factory=list)  # (pid, başlama zamanı, ad): "Duraklat" düğmesi çıkar
    quiet: bool = False  # pencerede görünür ama havlatmaz (haftalık özet gibi)


def reg_get(hive, path: str, name: str):
    try:
        with winreg.OpenKey(hive, path, 0, winreg.KEY_READ | winreg.KEY_WOW64_64KEY) as k:
            return winreg.QueryValueEx(k, name)[0]
    except OSError:
        return None
