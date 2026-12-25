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


def collect(disk_health: str = "bilinmiyor") -> dict:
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
        items.append(Item(ok, weight, bad if ok is False else good if ok else t("Bakamadım: {0}", good), fix if ok is False else "", link))
    others = [x for x in d.get("av") or [] if x and "defender" not in x.lower()]
    av = True if d.get("rt") or others else d.get("rt")
    add(av, 25, t("Virüs koruması: {0}", ", ".join(others) or "Microsoft Defender"), t("Virüs koruması kapalı"),
        t("En önemli eksik bu. Windows Güvenliği'nden gerçek zamanlı korumayı aç."), "windowsdefender://threat/")
    if not others:
        age = d.get("age")
        add(None if age is None or not av else age <= 7, 10, t("Virüs tanımları güncel"), t("Virüs tanımları {0} günlük", age),
            t("Windows Update'i çalıştır; tanımlar onunla yenilenir."), "ms-settings:windowsupdate")
    fw = d.get("firewall") or []
    fw_ok = True if d.get("fwp") else None if not fw or None in fw else 0 not in fw
    add(fw_ok, 15, t("Güvenlik duvarı açık"), t("Güvenlik duvarı en az bir ağ türünde kapalı"),
        t("Windows Güvenliği'nden bütün ağlar için aç."), "windowsdefender://network/")
    days = d.get("days")
    add(None if days is None else days <= 45, 15, t("Windows güncellemeleri kuruluyor"), t("{0} gündür Windows güncellemesi kurulmamış", days),
        t("Güncellemeleri denetle ve bekleyenleri kur."), "ms-settings:windowsupdate")
    uac = d.get("uac")
    add(None if uac is None else uac == 1, 10, t("Programlar yönetici olmak için izin istiyor (UAC)"), t("Yönetici izni sorusu (UAC) kapalı"),
        t("Kapalıyken her program sana sormadan yönetici olabilir. Kaydırıcıyı varsayılana getir."), "UserAccountControlSettings.exe")
    bl = d.get("bl")
    add({1: True, 2: False, 3: True, 5: True}.get(bl), 10, t("Windows diski şifreli"), t("Windows diski şifreli değil"),
        t("Bilgisayar çalınırsa dosyaların okunabilir. Açarsan kurtarma anahtarını mutlaka başka bir yerde sakla."),
        "ms-settings:deviceencryption")
    deny = d.get("rdp_deny")
    add(None if deny is None else deny != 0, 5, t("Uzak Masaüstü kapalı"), t("Uzak Masaüstü açık"),
        t("Kullanmıyorsan kapat; kullanıyorsan bunu görmezden gelebilirsin."), "ms-settings:remotedesktop")
    add(d.get("autologon") != "1" if d.get("autologon") else None, 5, t("Windows açılırken şifre soruyor"),
        t("Windows şifre sormadan açılıyor"), t("Bilgisayarı açan herkes hesabına girer. netplwiz ile şifre sormasını sağla."))
    sb = d.get("secureboot")
    add(None if sb is None else sb == 1, 5, t("Güvenli Önyükleme açık"), t("Güvenli Önyükleme kapalı"),
        t("Bilgisayarın BIOS/UEFI ayarlarından açılır. Emin değilsen bilen birine sor."))
    health = d.get("health")
    add({"sağlıklı": True, "sorunlu": False}.get(health), 5, t("Diskler sağlıklı"), t("Windows bir diskin sağlıklı olmadığını bildiriyor"),
        t("Önemli dosyalarını hemen yedekle."))
    if not others:
        ex = d.get("exclusions")
        risky = [k.split("|", 1)[1] for k in ex or [] if programs.risky_exclusion(k)]
        good = t("Defender'da {0} istisna var, hiçbiri çok geniş değil", len(ex)) if ex else t("Defender'da istisna yok")
        add(None if ex is None else not risky, 5, good if ex is not None else t("Defender istisnaları"),
            t("Defender'da çok geniş istisna var: {0}", ", ".join(risky[:3])),
            t("Zararlı dosyalar burada fark edilmeden durabilir. Sen eklemediysen kaldır."), "windowsdefender://threatsettings/")
    known = [i for i in items if i.ok is not None]
    if sum(i.weight for i in known) < 40:  # a score based on this little information would be misleading
        return None, items
    return round(100 * sum(i.weight for i in known if i.ok) / sum(i.weight for i in known)), items


def verdict(score: int | None) -> str:
    if score is None:
        return t("Yeterince bilgi alamadım, bu yüzden puan vermiyorum.")
    if score >= 90:
        return t("Temel korumaların çok iyi durumda.")
    if score >= 70:
        return t("İyi durumda, ama birkaç eksik var.")
    return t("Önemli eksikler var. Listedeki kırmızı satırlardan başla.")


def color(score: int | None) -> str:
    return "#888888" if score is None else "#1e8e3e" if score >= 90 else "#e8a317" if score >= 70 else "#d93025"
