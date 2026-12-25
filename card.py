"""Security report card: checks the PC's basic protection and scores it out of 100. Changes nothing."""
from __future__ import annotations

import json
import winreg
from dataclasses import dataclass
from datetime import datetime

import analysis
import programs
from i18n import t

HKLM = winreg.HKEY_LOCAL_MACHINE
FW = r"SYSTEM\CurrentControlSet\Services\SharedAccess\Parameters\FirewallPolicy"
SCRIPT = """
$ErrorActionPreference='SilentlyContinue'
$m=Get-MpComputerStatus
$u=$null; try{$u=(New-Object -ComObject Microsoft.Update.AutoUpdate).Results.LastInstallationSuccessDate.ToString('o')}catch{}
$on={param($c) @(Get-CimInstance -Namespace root/SecurityCenter2 -ClassName $c | Where-Object {(($_.productState -shr 12) -band 15) -eq 1} | ForEach-Object {$_.displayName})}
$b=(New-Object -ComObject Shell.Application).NameSpace($env:SystemDrive).Self.ExtendedProperty('System.Volume.BitLockerProtection')
@{rt=$m.RealTimeProtectionEnabled;age=$m.AntivirusSignatureAge;upd=$u;av=@(& $on 'AntiVirusProduct');fwp=@(& $on 'FirewallProduct');bl=$b}|ConvertTo-Json -Compress
"""


@dataclass
class Item:
    ok: bool | None  # None: couldn't be checked, not counted in the score
    weight: int
    text: str
    fix: str = ""
    link: str = ""


def _reg(path: str, name: str):
    try:
        with winreg.OpenKey(HKLM, path, 0, winreg.KEY_READ | winreg.KEY_WOW64_64KEY) as k:
            return winreg.QueryValueEx(k, name)[0]
    except OSError:
        return None


def collect(disk_health: str = "unknown") -> dict:
    try:
        d = json.loads(analysis.run_powershell(SCRIPT, timeout=60))
    except Exception:
        d = {}
    d["days"] = None
    try:
        d["days"] = (datetime.now().astimezone() - datetime.fromisoformat(d["upd"]).astimezone()).days
    except (KeyError, TypeError, ValueError):
        pass
    d["firewall"] = [_reg(rf"{FW}\{p}", "EnableFirewall") for p in ("DomainProfile", "StandardProfile", "PublicProfile")]
    d["rdp_deny"] = _reg(r"SYSTEM\CurrentControlSet\Control\Terminal Server", "fDenyTSConnections")
    d["uac"] = _reg(r"SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System", "EnableLUA")
    d["autologon"] = str(_reg(r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon", "AutoAdminLogon") or "0")
    d["secureboot"] = _reg(r"SYSTEM\CurrentControlSet\Control\SecureBoot\State", "UEFISecureBootEnabled")
    d["exclusions"] = programs.defender_exclusions()
    d["health"] = disk_health
    return d


def grade(d: dict) -> tuple[int | None, list[Item]]:
    """(score, items); items that couldn't be checked neither raise nor lower the score."""
    items = []

    def add(ok, weight, good, bad, fix="", link=""):
        items.append(Item(ok, weight, bad if ok is False else good if ok else t("Couldn't check: {0}", good), fix if ok is False else "", link))
    others = [x for x in d.get("av") or [] if x and "defender" not in x.lower()]
    av = True if d.get("rt") or others else d.get("rt")
    add(av, 25, t("Virus protection: {0}", ", ".join(others) or "Microsoft Defender"), t("Virus protection is off"),
        t("This matters most. Turn on real-time protection in Windows Security."), "windowsdefender://threat/")
    if not others:
        age = d.get("age")
        add(None if age is None or not av else age <= 7, 10, t("Virus definitions are up to date"), t("Virus definitions are {0} "
                                                                                                      "days old", age),
            t("Run Windows Update; it refreshes the definitions."), "ms-settings:windowsupdate")
    fw = d.get("firewall") or []
    fw_ok = True if d.get("fwp") else None if not fw or None in fw else 0 not in fw
    add(fw_ok, 15, t("Firewall is on"), t("Firewall is off for at least one network type"),
        t("Turn it on for all networks in Windows Security."), "windowsdefender://network/")
    days = d.get("days")
    add(None if days is None else days <= 45, 15, t("Windows updates are being installed"), t("No Windows updates installed "
                                                                                              "for {0} days", days),
        t("Check for updates and install what's waiting."), "ms-settings:windowsupdate")
    uac = d.get("uac")
    add(None if uac is None else uac == 1, 10, t("Programs must ask to become administrator (UAC)"), t("The administrator "
                                                                                                       "prompt (UAC) is off"),
        t("While it's off, any program can become administrator without asking. Move the slider back to the default."), "UserAccountControlSettings.exe")
    bl = d.get("bl")
    add({1: True, 2: False, 3: True, 5: True}.get(bl), 10, t("The Windows drive is encrypted"), t("The Windows drive isn't encrypted"),
        t("If the PC is stolen, your files can be read. If you turn it on, be sure to keep the recovery key somewhere else."),
        "ms-settings:deviceencryption")
    deny = d.get("rdp_deny")
    add(None if deny is None else deny != 0, 5, t("Remote Desktop is off"), t("Remote Desktop is on"),
        t("Turn it off if you don't use it; if you do, you can ignore this."), "ms-settings:remotedesktop")
    add(d.get("autologon") != "1" if d.get("autologon") else None, 5, t("Windows asks you to sign in"),
        t("Windows signs in without a password"), t("Anyone who turns on the PC gets into your account. Use netplwiz to require a "
                                                    "password."))
    sb = d.get("secureboot")
    add(None if sb is None else sb == 1, 5, t("Secure Boot is on"), t("Secure Boot is off"),
        t("It's turned on in the PC's BIOS/UEFI settings. If you're not sure, ask someone who knows."))
    health = d.get("health")
    add({"healthy": True, "problem": False}.get(health), 5, t("Drives are healthy"), t("Windows reports an unhealthy drive"),
        t("Back up your important files now."))
    if not others:
        ex = d.get("exclusions")
        risky = [k.split("|", 1)[1] for k in ex or [] if programs.risky_exclusion(k)]
        good = t("Defender has {0} exclusion(s), none of them very broad", len(ex)) if ex else t("Defender has no exclusions")
        add(None if ex is None else not risky, 5, good if ex is not None else t("Defender exclusions"),
            t("Defender has a very broad exclusion: {0}", ", ".join(risky[:3])),
            t("Malicious files can sit there unnoticed. If you didn't add it, remove it."), "windowsdefender://threatsettings/")
    known = [i for i in items if i.ok is not None]
    if sum(i.weight for i in known) < 40:  # a score based on this little information would be misleading
        return None, items
    return round(100 * sum(i.weight for i in known if i.ok) / sum(i.weight for i in known)), items


def verdict(score: int | None) -> str:
    if score is None:
        return t("I couldn't get enough information, so I'm not giving a score.")
    if score >= 90:
        return t("Your basic protection is in great shape.")
    if score >= 70:
        return t("Good, with a few gaps.")
    return t("There are important gaps. Start with the red lines.")


def color(score: int | None) -> str:
    return "#888888" if score is None else "#1e8e3e" if score >= 90 else "#e8a317" if score >= 70 else "#d93025"
