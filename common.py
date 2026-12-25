"""Shared parts of the Watchdog modules."""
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
    key: str | None = None  # the same key doesn't alert again during the cooldown
    when: datetime = field(default_factory=datetime.now)
    seen: bool = False
    facts: list[str] = field(default_factory=list)  # technical detail lines
    advice: str | None = None  # if set, replaces the general advice from the ADVICE list
    comment: str = ""  # plain-language comment shown at the end
    trust_key: str | None = None  # if set, the window shows an "I know this one" button
    trust_label: str = ""
    suspects: list[tuple] = field(default_factory=list)  # (pid, start time, name): shows a "Pause" button
    quiet: bool = False  # shown in the window without barking (e.g. the weekly report)


def reg_get(hive, path: str, name: str):
    try:
        with winreg.OpenKey(hive, path, 0, winreg.KEY_READ | winreg.KEY_WOW64_64KEY) as k:
            return winreg.QueryValueEx(k, name)[0]
    except OSError:
        return None
