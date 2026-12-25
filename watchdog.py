"""Watchdog - a guard dog that naps in the tray.

When something suspicious happens it barks, shows a notification and logs the event.
It only warns; it never blocks or changes anything by itself.
"""
from __future__ import annotations

import ctypes
import json
import math
import os
import queue
import random
import struct
import subprocess
import sys
import threading
import time
import traceback
import wave
import winreg
import winsound
import xml.etree.ElementTree as ET
from collections import deque
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import psutil
import pystray
import pywintypes
import win32api
import win32event
import win32evtlog
import win32security
import winerror
from PIL import Image

import analysis
import art
import audio
import card
import disk
import guards
import i18n
import pause
import phone
import programs
import settings
from common import CREATE_NO_WINDOW, HIGH, LOW, MEDIUM, Alert, sev_name
from i18n import t

FROZEN = getattr(sys, "frozen", False)  # installed as Watchdog.exe?
if FROZEN:
    APP_DIR = Path(sys.executable).resolve().parent
    ASSET_DIR = Path(getattr(sys, "_MEIPASS", APP_DIR)) / "assets"
    DATA_DIR = Path(os.environ.get("LOCALAPPDATA", str(APP_DIR))) / "Watchdog"
    CONFIG_FILE = DATA_DIR / "config.json"
else:
    APP_DIR = Path(__file__).resolve().parent
    ASSET_DIR = APP_DIR / "assets"
    DATA_DIR = APP_DIR / "data"
    CONFIG_FILE = APP_DIR / "config.json"
if os.environ.get("WATCHDOG_DATA_DIR"):  # keeps tests away from the real settings and log
    DATA_DIR = Path(os.environ["WATCHDOG_DATA_DIR"])
    CONFIG_FILE = DATA_DIR / "config.json"
EVENT_LOG = DATA_DIR / "events.log"
ERROR_LOG = DATA_DIR / "errors.log"
STATE_FILE = DATA_DIR / "state.json"
HEARTBEAT = DATA_DIR / "heartbeat"


DEFAULT_CONFIG = {
    "poll_seconds": 5,
    "bark": True,
    "bark_min_interval_seconds": 15,
    "alert_cooldown_minutes": 10,
    "local_failed_logon_threshold": 5,
    "open_window_on_high_alert": True,
    "dog_name": "Köpük",
    "breed": art.DEFAULT_BREED,
    "language": "auto",
    "animate": True,
    "force_sound": True,
    "force_sound_min_volume": 0.4,
    "night_mode": True,
    "night_start": 23,
    "night_end": 8,
    "weekly_report": True,
    "watch_scheduled_tasks": True,
    "watch_usb": True,
    "ransomware_trap": True,
    "watch_files": True,
    "file_change_threshold": 40,
    "watch_programs": True,
    "watch_defender_exclusions": True,
    "watch_disk_writes": True,
    "heavy_write_gb": 5,
    "watch_disk_health": True,
    "disk_low_percent": 10,
    "ignore_listener_processes": [],
    "ignore_remote_ips": [],
    "sensitive_ports": {
        "21": "FTP", "22": "SSH", "23": "Telnet", "139": "NetBIOS",
        "445": "SMB", "3389": "Uzak Masaüstü (RDP)", "5900": "VNC",
        "5985": "WinRM", "5986": "WinRM",
    },
}


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------

def log_error(where: str) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with ERROR_LOG.open("a", encoding="utf-8") as f:
        f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} [{where}]\n{traceback.format_exc()}\n")


def load_config() -> dict:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not CONFIG_FILE.exists():
        CONFIG_FILE.write_text(json.dumps({k: v for k, v in DEFAULT_CONFIG.items() if k != "dog_name"}, indent=2, ensure_ascii=False), encoding="utf-8")
    cfg = dict(DEFAULT_CONFIG)
    try:
        cfg.update(json.loads(CONFIG_FILE.read_text(encoding="utf-8")))
    except Exception:
        log_error("config")
        try:  # keep the broken file, so saving settings doesn't lose what the user wrote
            CONFIG_FILE.with_suffix(".bozuk.json").write_bytes(CONFIG_FILE.read_bytes())
        except OSError:
            pass
    # Bad hand-written values shouldn't stop the dog: invalid ones fall back to the default.
    for key in settings.FIELDS:
        try:
            clean, errors = settings.validate({key: settings.to_form(key, cfg[key])})
        except (TypeError, ValueError):
            clean, errors = {}, ["?"]
        cfg[key] = DEFAULT_CONFIG[key] if errors else clean[key]
    i18n.set_language(cfg["language"])
    i18n.set_pet(art.kind(cfg["breed"]))
    if not dog_is_named():
        cfg["dog_name"] = default_name(cfg["breed"])
    return cfg


def default_name(breed: str) -> str:
    return {"tr": {"dog": "Köpük", "cat": "Pamuk"}, "en": {"dog": "Buddy", "cat": "Socks"}}[i18n.language()][art.kind(breed)]


def dog_is_named() -> bool:
    try:
        return "dog_name" in json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return True  # if the file is broken, continue with the default instead of asking for a name


def save_config(cfg: dict) -> None:
    tmp = CONFIG_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(CONFIG_FILE)


class State:
    """Persistent state: learned programs, startup entries, last event numbers."""

    def __init__(self) -> None:
        self.lock = threading.RLock()
        self.data = {"last_records": {}, "known_listeners": [], "known_autoruns": {}}
        try:
            if STATE_FILE.exists():
                self.data.update(json.loads(STATE_FILE.read_text(encoding="utf-8")))
        except Exception:
            log_error("state-load")
        self.first_run = not STATE_FILE.exists()

    def save(self) -> None:
        with self.lock:
            DATA_DIR.mkdir(exist_ok=True)
            tmp = STATE_FILE.with_suffix(".tmp")
            tmp.write_text(json.dumps(self.data, indent=2, ensure_ascii=False), encoding="utf-8")
            tmp.replace(STATE_FILE)

    def set(self, key: str, value) -> None:
        with self.lock:
            self.data[key] = value
            self.save()


# Plain "what should I do" advice for each kind of alert (matched by the start of the title).
ADVICE = [
    ("Test alarmı", "Her şey çalışıyor. Yapman gereken bir şey yok."),
    ("Uzak masaüstü oturumu açıldı", "Bunu sen yapmadıysan ciddi: hemen Wi-Fi'ı kapat, şifreni değiştir "
     "ve Ayarlar > Sistem > Uzak Masaüstü'nden RDP'yi kapat."),
    ("Uzaktan giriş denemesi", "Biri ağ üzerinden şifreni deniyor. Tek seferlikse önemsiz olabilir. "
     "Tekrarlanıyorsa hangi ağda olduğuna bak (kafe, otel gibi ortak ağlar risklidir)."),
    ("Art arda yanlış şifre", "Şifreyi sen yanlış girdiysen sorun yok. Girmediysen biri bilgisayarının "
     "başında şifre deniyor olabilir."),
    ("Ağ üzerinden oturum açıldı", "Biri ağdan bilgisayarındaki paylaşımlara bağlandı. Tanıdığın bir cihaz "
     "(diğer bilgisayarın, NAS) değilse şifreni değiştir ve dosya paylaşımını kapat."),
    ("Yeni kullanıcı hesabı", "Bu hesabı sen açmadıysan çok ciddi. Ayarlar > Hesaplar > Diğer kullanıcılar'a "
     "bak ve hemen yardım al."),
    ("Bir hesap yerel gruba", "Sen yapmadıysan ciddi: biri kendine yönetici yetkisi veriyor olabilir."),
    ("Kullanıcı hesabı silindi", "Sen silmediysen Ayarlar > Hesaplar'dan kontrol et."),
    ("Hesap kilitlendi", "Çok fazla yanlış şifre girildi. Sen değilsen biri şifre deniyor olabilir."),
    ("Güvenlik günlüğü silindi", "Sen silmediysen çok ciddi: saldırganlar izlerini silmek için bunu yapar."),
    ("Sistem günlüğü silindi", "Sen silmediysen çok ciddi: saldırganlar izlerini silmek için bunu yapar."),
    ("Yeni Windows servisi", "Az önce bir program kurduysan veya güncellediysen normaldir. Adını tanımıyorsan "
     "internette arat ya da bana sor."),
    ("Defender gerçek zamanlı koruma", "Sen kapatmadıysan ciddi: Windows Güvenliği > Virüs ve tehdit "
     "koruması'ndan tekrar aç."),
    ("Defender casus", "Sen kapatmadıysan Windows Güvenliği'nden tekrar aç."),
    ("Defender virüs taraması", "Sen kapatmadıysan Windows Güvenliği'nden tekrar aç."),
    ("Defender ayarlarını değiştirme", "Bir program Defender'ı kapatmaya çalıştı ve engellendi. "
     "Son zamanlarda ne kurduğuna bak."),
    ("Defender", "Defender genelde tehdidi kendisi temizler. Ayrıntı için Windows Güvenliği > Virüs ve tehdit "
     "koruması > Koruma geçmişi'ne bak."),
    ("Saldırı yüzeyi", "Defender şüpheli bir hareketi engelledi. Genelde ek bir şey yapman gerekmez."),
    ("Windows Güvenlik Duvarı kapalı", "Windows Güvenliği > Güvenlik duvarı ve ağ koruması'ndan tekrar aç."),
    ("Uzak Masaüstü (RDP) açık", "Kullanmıyorsan Ayarlar > Sistem > Uzak Masaüstü'nden kapat."),
    ("Dışarıdan bağlantı", "Bu bağlantıyı tanımıyorsan Wi-Fi'ı kapat ve yardım al."),
    ("Yeni bir program dışarıya", "Oyunlar, Spotify, geliştirme araçları gibi programlar bunu yapar. "
     "Programı tanıyorsan sorun yok."),
    ("Açılış", "Yeni kurduğun bir programsa normaldir. Tanımıyorsan Görev Yöneticisi > Başlangıç "
     "uygulamaları'ndan kapat."),
    ("Yeni zamanlanmış görev", "Az önce bir program kurduysan veya güncellediysen normaldir. Tanımıyorsan Görev "
     "Zamanlayıcı'yı açıp görevi devre dışı bırak ve araştır."),
    ("Zamanlanmış görev değiştirildi", "Bir program güncellendiyse normaldir. Yeni komutu tanımıyorsan araştır."),
    ("Fidye yazılımı tuzağı", "Klasöre sen dokunmadıysan acele et: Wi-Fi'ı kapat, takılı harici diskleri çıkar, "
     "belgelerinin açılıp açılmadığına bak. Açılmıyorlarsa bilgisayarı kapat ve yardım al."),
    ("USB takıldı", "Kendin taktıysan \"Bunu tanıyorum\"a bas, bir daha havlamam. Takmadıysan aygıtı çıkar."),
    ("Ev ağına yeni cihaz", "Evdekilere yeni bir cihaz bağlayıp bağlamadıklarını sor."),
    ("Yeni program kuruldu", "Tanıyorsan yapman gereken bir şey yok. Tanımıyorsan Ayarlar > Uygulamalar'dan kaldır."),
    ("Defender'a istisna eklendi", "Sen eklemediysen ciddi: Windows Güvenliği > Virüs ve tehdit koruması > Ayarları yönet > "
                                   "Dışlamalar'dan kaldır, sonra tam tarama yap."),
    ("Köpek yeniden başlatıldı", "Bir kez olduysa önemli değil. Sık oluyorsa errors.log dosyasına bakmak gerekir."),
    ("Belgelerin bozuluyor olabilir", "Acele et: Wi-Fi'ı kapat, harici diskleri çıkar, birkaç belgeni açmayı dene. "
     "Açılmıyorlarsa bilgisayarı kapat ve yardım al."),
    ("Kısa sürede çok belge değişti", "O sırada dosya taşıyor, siliyor veya eşitliyorsan sorun yok. Değilse yukarıdaki "
     "klasörlerde birkaç dosyayı açıp sağlam olduklarına bak."),
    ("Bir program diske çok yazıyor", "Programı tanıyorsan ve bir şey indiriyor ya da işliyorsa sorun yok."),
    ("Disk hızla doldu", "Ayarlar > Sistem > Depolama'dan yeri neyin kapladığına bak."),
    ("Disk dolmak üzere", "Ayarlar > Sistem > Depolama'dan gereksiz dosyaları temizle."),
    ("Disk arızası belirtisi", "Önemli dosyalarını hemen yedekle, sonra diski kontrol ettir."),
    ("Haftalık özet", "Aşağıda DİKKAT yazan bir satır yoksa yapman gereken bir şey yok."),
    ("", "Tanımadığın bir şeyse bana sor."),
]

# Closing comment for alerts whose source can't be inspected.
COMMENTS = [
    ("Uzak masaüstü oturumu açıldı", "Biri şifreni bilerek giriş yaptı. Bu sen değilsen şifren ele geçmiş demektir."),
    ("Uzaktan giriş denemesi", "Giriş başarısız oldu, yani içeri giremediler. Adres 192.168 veya 10 ile başlıyorsa "
     "kaynak büyük olasılıkla kendi ağındaki bir cihazdır."),
    ("Ağ üzerinden oturum açıldı", "Doğru şifreyle girilmiş. Evdeki başka bir bilgisayar veya NAS bunu sık yapar."),
    ("Yeni kullanıcı hesabı", "Bazı programlar kurulurken kendi hesabını açar. Az önce bir şey kurmadıysan şüphelidir."),
    ("Bir hesap yerel gruba", "Bazı kurulumlar bunu yapar (Köpük de günlükleri okuyabilmek için 'Event Log Readers' "
     "grubunu kullanır). Yönetici grubuna ekleme ise çok daha ciddidir."),
    ("Kullanıcı hesabı silindi", "Tek başına tehlikeli değil; önemli olan bunu senin bilerek yapmış olman."),
    ("Hesap kilitlendi", "Windows art arda yanlış şifre yüzünden hesabı koruma amacıyla kilitledi."),
    ("Güvenlik günlüğü silindi", "Bu kendiliğinden olmaz; birinin veya bir temizlik programının yapması gerekir."),
    ("Sistem günlüğü silindi", "Bu kendiliğinden olmaz; birinin veya bir temizlik programının yapması gerekir."),
    ("Defender gerçek zamanlı koruma", "Başka bir antivirüs kurduysan Defender kendini kapatır; bu normaldir. "
     "Kurmadıysan bilgisayarın şu an korumasız olabilir."),
    ("Defender ayarlarını değiştirme", "Koruma işini yaptı. Yine de bunu neyin denediğini bulmak gerekir."),
    ("Defender tehdide müdahale etti", "Defender harekete geçti. Koruma geçmişinde sonucun başarılı olduğuna bak."),
    ("Defender", "Windows bu olayı kaydetti; ayrıntısı ve son durumu Koruma geçmişi'nde görünür."),
    ("Saldırı yüzeyi", "İşlem engellendi, yani büyük olasılıkla zarar vermedi."),
    ("Windows Güvenlik Duvarı kapalı", "Windows kimin kapattığını buraya bildirmiyor. Bazı antivirüsler kendi duvarını "
     "kullanmak için bunu kapatır."),
    ("Uzak Masaüstü (RDP) açık", "Açık olması saldırı olduğu anlamına gelmez, ama kullanmıyorsan gereksiz bir kapıdır."),
]
PORT_OPENED_ADVICE = "Bilgisayar dışarıdan bağlantı kabul etmeye başladı. Sen açmadıysan araştır."


def advice_for(title: str) -> str:
    title = i18n.source(title)
    if title.endswith("portu açıldı"):
        return t(PORT_OPENED_ADVICE)
    return next(t(text) for prefix, text in ADVICE if title.startswith(prefix))


def comment_for(title: str) -> str:
    title = i18n.source(title)
    return next((t(text) for prefix, text in COMMENTS if title.startswith(prefix)), "")


def is_admin() -> bool:
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def own_ips() -> set[str]:
    ips = {"127.0.0.1", "::1", "0.0.0.0", "::", "-", ""}
    for addrs in psutil.net_if_addrs().values():
        for a in addrs:
            ips.add(a.address.split("%")[0])
    return ips


def is_loopback(ip: str) -> bool:
    return ip.startswith("127.") or ip in ("::1", "::ffff:127.0.0.1")


def proc_name(pid: int | None) -> str:
    if not pid:
        return "System"
    try:
        return psutil.Process(pid).name()
    except Exception:
        return t("bilinmeyen")


def proc_facts(pid: int | None) -> tuple[list[str], str, "analysis.FileInfo | None"]:
    """Summary of a running program: (technical lines, comment, file info)."""
    if not pid or pid == 4:
        return [t("Program: Windows çekirdeği (System)")], t("Bunu Windows'un kendisi yönetiyor."), None
    try:
        p = psutil.Process(pid)
        exe = p.exe()
        parents = " ← ".join(x.name() for x in p.parents()[:4])
    except Exception:
        return [f"PID: {pid}", t("Programın ayrıntılarını okuyamadım.")], \
            t("Program kapanmış veya erişime kapalı, bu yüzden güvenli olup olmadığını söyleyemem."), None
    info = analysis.inspect(exe)
    facts = [f"PID: {pid}"] + analysis.file_facts(info)
    if parents:
        facts.append(t("Başlatan: {0}", parents))
    return facts, analysis.file_comment(info), info


def sid_to_name(sid: str) -> str:
    try:
        name, domain, _ = win32security.LookupAccountSid(None, win32security.ConvertStringSidToSid(sid))
        return f"{domain}\\{name}"
    except Exception:
        return sid


# --------------------------------------------------------------------------
# Images and sound
# --------------------------------------------------------------------------

SOUNDS = {"dog": ("bark.wav", "bark_soft.wav"), "cat": ("meow.wav", "meow_soft.wav")}  # (normal, soft)


def make_soft(kind: str) -> None:
    """Writes the first bark or meow of the sound, softened, to a separate file."""
    import array
    loud, soft = SOUNDS[kind]
    with wave.open(str(ASSET_DIR / loud), "rb") as r:
        par = r.getparams()
        n = int(par.framerate * (0.62 if kind == "dog" else 1.0))
        a = array.array("h", r.readframes(n))
    fade = int(par.framerate * 0.08) * par.nchannels
    for i in range(len(a)):
        a[i] = int(a[i] * 0.4 * min(1.0, (len(a) - i) / fade))
    with wave.open(str(ASSET_DIR / soft), "wb") as w:
        w.setparams(par)
        w.writeframes(a.tobytes())


class DogIcon(pystray.Icon):
    """Keeps icon handles so the animation doesn't write a temporary file for every frame."""
    _handles: dict[int, int] = {}

    def _release_icon(self):
        self._icon_handle = None

    def _assert_icon_handle(self):
        if self._icon_handle:
            return
        key = id(self.icon)
        if key not in self._handles:
            super()._assert_icon_handle()
            self._handles[key] = self._icon_handle
        self._icon_handle = self._handles[key]


def make_bark(path: Path) -> None:
    """Synthesizes a simple "woof woof". You can replace assets/bark.wav with any sound you like."""
    sr = 22050
    rnd = random.Random(7)

    def woof(dur: float, f_peak: float, f_end: float) -> list[float]:
        n = int(sr * dur)
        out, phase, noise = [], 0.0, 0.0
        for i in range(n):
            t = i / n
            f = f_peak * (0.75 + 1.25 * t) if t < 0.2 else f_peak + (f_end - f_peak) * (t - 0.2) / 0.8
            phase += 2 * math.pi * f / sr
            env = min(1.0, i / (0.006 * sr)) * (1 - t) ** 1.6
            tone = (math.sin(phase) + 0.7 * math.sin(2 * phase)
                    + 0.4 * math.sin(3 * phase) + 0.25 * math.sin(5 * phase))
            noise = 0.6 * noise + 0.4 * rnd.uniform(-1, 1)
            out.append((math.tanh(2.2 * tone) + 0.8 * noise) * env)
        return out

    gap = lambda d: [0.0] * int(sr * d)
    sig = woof(0.17, 480, 260) + gap(0.10) + woof(0.21, 520, 240) + gap(0.12)
    peak = max(abs(x) for x in sig) or 1
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(b"".join(struct.pack("<h", int(x / peak * 0.9 * 32767)) for x in sig))


def promote_tray_icon(state: "State") -> bool:
    """Windows 11 hides new icons; pins the dog to the taskbar once."""
    if state.data.get("tray_promoted"):
        return True
    root = r"Control Panel\NotifyIconSettings"
    try:
        with winreg.OpenKey(HKCU, root) as k:
            i = 0
            while True:
                try:
                    sub = winreg.EnumKey(k, i)
                except OSError:
                    break
                i += 1
                with winreg.OpenKey(k, sub, 0, winreg.KEY_READ | winreg.KEY_SET_VALUE) as sk:
                    try:
                        tip = winreg.QueryValueEx(sk, "InitialTooltip")[0]
                    except OSError:
                        continue
                    if str(tip).startswith(("Watchdog", "Köpük")) or str(tip).endswith(("— her şey sakin", "— all quiet")):
                        winreg.SetValueEx(sk, "IsPromoted", 0, winreg.REG_DWORD, 1)
                        state.data["tray_promoted"] = True
                        state.save()
                        return True
    except OSError:
        pass
    return False


def ensure_assets() -> None:
    if FROZEN:  # in the installed version the assets come inside the package
        return
    ASSET_DIR.mkdir(exist_ok=True)
    if not (ASSET_DIR / "bark.wav").exists():
        make_bark(ASSET_DIR / "bark.wav")
    for kind, (_, soft) in SOUNDS.items():
        if not (ASSET_DIR / soft).exists():
            make_soft(kind)


# --------------------------------------------------------------------------
# Windows event log watcher
# --------------------------------------------------------------------------

NS = {"e": "http://schemas.microsoft.com/win/2004/08/events/event"}


def parse_event(h) -> dict:
    root = ET.fromstring(win32evtlog.EvtRender(h, win32evtlog.EvtRenderEventXml))
    sysn = root.find("e:System", NS)
    prov = sysn.find("e:Provider", NS)
    data = {}
    for sect in ("e:EventData", "e:UserData"):
        node = root.find(sect, NS)
        if node is None:
            continue
        for i, el in enumerate(node.iter()):
            if el is node:
                continue
            name = el.get("Name") or el.tag.split("}")[-1]
            if el.text and el.text.strip():
                data[name] = el.text.strip()
    return {
        "id": int(sysn.find("e:EventID", NS).text),
        "record": int(sysn.find("e:EventRecordID", NS).text),
        "provider": prov.get("Name") if prov is not None else "",
        "time": sysn.find("e:TimeCreated", NS).get("SystemTime", ""),
        "data": data,
    }


class EventLogWatcher:
    def __init__(self, app: "Watchdog", channel: str, handlers: dict):
        self.app = app
        self.channel = channel
        self.handlers = handlers
        self.name = {"Security": "Güvenlik günlüğü", "System": "Sistem günlüğü"}.get(channel, "Defender günlüğü")
        self.retry = 0
        self.open()

    def open(self) -> None:
        self.enabled = True
        self.missing = False
        self.error = ""
        app, channel = self.app, self.channel
        try:
            latest = self._latest()
            stored = app.state.data["last_records"].get(channel)
            if stored is None:
                self.last = latest
            elif latest < stored:  # the log was cleared
                self.last = 0
            else:
                self.last = stored
        except pywintypes.error as e:
            self.enabled = False
            self.error = e.strerror
            self.missing = e.winerror == 15007  # this PC has no such log
            self.last = 0

    def _latest(self) -> int:
        h = win32evtlog.EvtQuery(self.channel,
                                 win32evtlog.EvtQueryChannelPath | win32evtlog.EvtQueryReverseDirection, "*")
        evs = win32evtlog.EvtNext(h, 1)
        return parse_event(evs[0])["record"] if evs else 0

    def poll(self) -> None:
        if not self.enabled:
            self.retry += 1
            if self.retry % 12 == 0:
                self.open()
            if not self.enabled:
                if self.missing:
                    return
                raise OSError(t("{0} okunamıyor: {1}", self.channel, self.error))
        ids = " or ".join(f"EventID={i}" for i in self.handlers)
        q = f"*[System[({ids}) and EventRecordID>{self.last}]]"
        h = win32evtlog.EvtQuery(self.channel,
                                 win32evtlog.EvtQueryChannelPath | win32evtlog.EvtQueryForwardDirection, q)
        changed = False
        while True:
            try:
                evs = win32evtlog.EvtNext(h, 50)
            except pywintypes.error as e:
                if e.winerror == winerror.ERROR_NO_MORE_ITEMS:
                    break
                raise
            if not evs:
                break
            for raw in evs:
                ev = parse_event(raw)
                self.last = max(self.last, ev["record"])
                changed = True
                try:
                    alert = self.handlers[ev["id"]](ev)
                    if alert:
                        self.app.raise_alert(alert)
                except Exception:
                    log_error(f"handler {self.channel} {ev['id']}")
        if changed:
            with self.app.state.lock:
                self.app.state.data["last_records"][self.channel] = self.last
                self.app.state.save()


# --- Event interpreters ---------------------------------------------------

LOCAL_LOGON_TYPES = {"2", "7", "11"}  # at the keyboard, lock screen, cached
LOGON_TYPE_NAMES = {"2": "yerel", "3": "ağ", "7": "kilit açma", "8": "ağ (düz metin)",
                    "10": "uzak masaüstü", "11": "önbellekli"}


FAIL_REASONS = {
    "0xc000006a": "şifre yanlış", "0xc0000064": "böyle bir kullanıcı yok",
    "0xc0000234": "hesap kilitli", "0xc0000072": "hesap devre dışı",
    "0xc0000071": "şifrenin süresi dolmuş", "0xc0000224": "şifre değiştirilmeli",
    "0xc000006f": "izin verilen saatlerin dışında", "0xc0000193": "hesabın süresi dolmuş",
}
BROWSERS = {"msedge.exe": "Microsoft Edge", "chrome.exe": "Google Chrome", "brave.exe": "Brave",
            "msedgewebview2.exe": "Edge WebView2 (başka programların içindeki tarayıcı)"}
WINDOWS_LOGON = {"svchost.exe": "Windows oturum açma ekranı/servisi", "logonui.exe": "Windows kilit ekranı",
                 "winlogon.exe": "Windows oturum açma", "consent.exe": "Yönetici izni (UAC) penceresi"}


def event_time(ev: dict) -> float:
    try:
        return datetime.fromisoformat(ev["time"]).timestamp()
    except (KeyError, ValueError):
        return time.time()


def _in_dir(path: str, *env_names: str) -> bool:
    roots = [os.environ[n].lower().rstrip("\\") + "\\" for n in env_names if os.environ.get(n)]
    return any(path.lower().startswith(r) for r in roots)


@dataclass
class FailedLogon:
    """Source of a single failed local login (4625)."""
    when: float
    user: str
    path: str  # full path of the program that tried ("" = not reported by Windows)
    pid: int
    logon_type: str
    reason_code: str
    via: str  # LogonProcessName
    parents: str = ""  # the programs that started it; empty if the process has closed
    headless: bool = False

    @classmethod
    def from_event(cls, ev: dict) -> "FailedLogon":
        d = ev["data"]
        try:
            pid = int(d.get("ProcessId", "0"), 0)
        except ValueError:
            pid = 0
        path = d.get("ProcessName", "-")
        code = d.get("SubStatus", "0x0").lower()
        if code == "0x0":
            code = d.get("Status", "?").lower()
        f = cls(event_time(ev), d.get("TargetUserName", "?"), "" if path == "-" else path, pid,
                d.get("LogonType", "?"), code, d.get("LogonProcessName", ""))
        f._look_up_live()
        return f

    def _look_up_live(self) -> None:
        """Finds what started the process, if it is still running."""
        if not self.pid or not self.path:
            return
        try:
            p = psutil.Process(self.pid)
            # the PID may have been reused: name and start time must match
            if p.name().lower() != self.exe or p.create_time() > self.when + 1:
                return
            self.parents = " ← ".join(x.name() for x in p.parents()[:4])
            self.headless = any(a.startswith("--headless") for a in p.cmdline())
        except (psutil.Error, OSError):
            pass

    @property
    def exe(self) -> str:
        return self.path.rsplit("\\", 1)[-1].lower()

    @property
    def label(self) -> str:
        if not self.path:
            return t("program bildirilmedi")
        nice = BROWSERS.get(self.exe) or (WINDOWS_LOGON.get(self.exe) if self.kind == "windows" else None)
        return f"{t(nice)} ({self.exe})" if nice else self.exe

    @property
    def kind(self) -> str:
        # Program names are trusted only in folders that need administrator rights to write to.
        if self.exe in BROWSERS and self.logon_type == "2" and self.via.lower() == "advapi" \
                and self.reason_code == "0xc000006a" \
                and _in_dir(self.path, "ProgramFiles", "ProgramFiles(x86)", "ProgramW6432"):
            return "browser"
        if self.exe in WINDOWS_LOGON and _in_dir(self.path, "SystemRoot"):
            return "windows"
        return "program" if self.path else "unknown"


def describe_fails(fails: list[FailedLogon]) -> tuple[list[str], str | None, str]:
    """Summarizes failed logins as (technical lines, what to do, comment)."""
    facts = []
    groups: dict[str, list[FailedLogon]] = {}
    for f in fails:
        groups.setdefault(f.path.lower(), []).append(f)
    for g in sorted(groups.values(), key=len, reverse=True):
        last = g[-1]
        facts.append(t("Kaynak: {0} — {1} deneme", last.label, len(g)))
        if last.path:
            facts += analysis.file_facts(analysis.inspect(last.path)) if last.kind == "program" \
                else [t("Dosya: {0}", last.path)]
        pids = list(dict.fromkeys(f.pid for f in g if f.pid))
        if pids:
            more = t(" (ve {0} tane daha)", len(pids) - 5) if len(pids) > 5 else ""
            facts.append(f"PID: {', '.join(map(str, pids[-5:]))}{more}")
        live = next((f for f in reversed(g) if f.parents), None)
        if live:
            facts.append(t("Başlatan: {0}", live.parents))
        elif last.path:
            facts.append(t("Başlatan: bulunamadı (program çoktan kapanmış)"))
        if any(f.headless for f in g):
            facts.append(t("Çalışma şekli: görünmez pencere (headless)"))
        reasons = dict.fromkeys(t(FAIL_REASONS.get(f.reason_code, f.reason_code)) for f in g)
        types = dict.fromkeys(t(LOGON_TYPE_NAMES.get(f.logon_type, f.logon_type)) for f in g)
        facts.append(t("Sebep: {0} · Giriş türü: {1}", ', '.join(reasons), ', '.join(types)))
    facts.append(t("Saatler: ") + ", ".join(f"{datetime.fromtimestamp(f.when):%H:%M:%S}" for f in fails[-5:]))

    kinds = {f.kind for f in fails}
    last = fails[-1]
    if kinds == {"browser"}:
        name = t(BROWSERS[last.exe])
        auto = t(" Tarayıcı görünmez pencereyle açılmış; bunu genelde bir betik veya otomasyon aracı yapar.") \
            if any(f.headless for f in fails) else ""
        return facts, (t("Acil bir şey yok. Bu sırada bir betik, test ya da yapay zekâ aracı tarayıcı açıyorsa "
                         "sebebi odur. Böyle bir şey çalıştırmadıysan tarayıcıyı neyin açtığını araştır.")), (
            t("Büyük olasılıkla zararsız. Denemeleri klavyedeki biri değil, {0} yaptı. Bu tarayıcılar yeni bir "
              "profille açılırken Windows şifren boş mu diye bakar; şifren olduğu için Windows bunu 'yanlış şifre' "
              "diye kaydeder.{1}", name, auto))
    if kinds == {"windows"}:
        return facts, None, (
            t("Denemeler Windows'un kendi giriş veya izin ekranından geldi; yani şifreyi büyük olasılıkla "
              "bilgisayarın başındaki biri yazdı. Yukarıdaki saatlerde sen değilsen dikkate al."))
    if kinds == {"unknown"}:
        return facts, t("Kayıtlı ağ sürücülerini ve Kimlik Bilgileri Yöneticisi'ndeki eski şifreleri kontrol et."), (
            t("Windows hangi programın denediğini bildirmedi. Deneme bu bilgisayarın içinden geldi; eski bir "
              "şifreyi hatırlayan bir ağ sürücüsü veya program olabilir, ama kesin değil."))
    if kinds == {"program"}:
        names = ", ".join(dict.fromkeys(f.exe for f in fails))
        return facts, t("Bu programı tanımıyorsan ciddiye al: dosya yolunu kontrol et ve Defender ile tarat."), (
            t("Şifreyi bir program denedi: {0}. Eski bir şifreyi kullanan normal bir program da olabilir, şifreni "
              "tahmin etmeye çalışan zararlı bir program da.", names))
    return facts, None, (t("Denemeler birden fazla kaynaktan geldi, bu yüzden hepsine birden zararsız denemez. "
                           "Yukarıdaki kaynaklara tek tek bak."))


class SecurityRules:
    def __init__(self, app: "Watchdog"):
        self.app = app
        self.local_fails: deque[FailedLogon] = deque()
        self.quiet_fails: deque[FailedLogon] = deque()  # browsers and trusted programs, counted separately

    def handlers(self) -> dict:
        return {4625: self.failed_logon, 4624: self.logon, 4720: self.user_created,
                4726: self.user_deleted, 4732: self.group_add, 4740: self.locked_out,
                1102: self.log_cleared}

    def _remote_ip(self, ip: str) -> bool:
        return ip not in self.app.own_ips and not is_loopback(ip) \
            and ip not in self.app.cfg["ignore_remote_ips"]

    def failed_logon(self, ev):
        d = ev["data"]
        ip, user, lt = d.get("IpAddress", "-"), d.get("TargetUserName", "?"), d.get("LogonType", "?")
        if lt in LOCAL_LOGON_TYPES or not self._remote_ip(ip):
            fail = FailedLogon.from_event(ev)
            # These attempts are only logged; thanks to a separate counter and key, they
            # neither trigger nor delay the alert for real password attempts.
            trust_key = None
            if fail.kind == "program":
                ident = analysis.inspect(fail.path).identity
                trust_key = f"logon:{ident}" if ident else None
            quiet = fail.kind == "browser" or self.app.is_trusted(trust_key)
            recent = self.quiet_fails if quiet else self.local_fails
            recent.append(fail)
            while fail.when - recent[0].when > 600:
                recent.popleft()
            if len(recent) >= self.app.cfg["local_failed_logon_threshold"]:
                fails = list(recent)
                facts, advice, comment = describe_fails(fails)
                sources = ", ".join(dict.fromkeys(f.label for f in fails))
                if len({f.path.lower() for f in fails}) > 1:
                    trust_key = None  # one button can't trust several sources
                return Alert(LOW if quiet else HIGH, t("Art arda yanlış şifre girişi"),
                             t("Son 10 dakikada {0} başarısız giriş (kullanıcı: {1}). Kaynak: {2}.", len(fails), user, sources),
                             key="quiet-logon" if quiet else "local-bruteforce",
                             trust_key=trust_key, trust_label=t("Yanlış şifre denemesi: {0}", fail.exe), facts=facts, advice=advice, comment=comment)
            return None
        return Alert(HIGH, t("Uzaktan giriş denemesi başarısız"),
                     t("{0} adresi '{1}' hesabıyla girmeyi denedi ({2}).", ip, user, t(LOGON_TYPE_NAMES.get(lt, lt))),
                     key=f"fail-{ip}")

    def logon(self, ev):
        d = ev["data"]
        lt, ip, user = d.get("LogonType"), d.get("IpAddress", "-"), d.get("TargetUserName", "?")
        if user.endswith("$"):
            return None
        if lt == "10":
            return Alert(HIGH, t("Uzak masaüstü oturumu açıldı!"),
                         t("'{0}' hesabıyla {1} adresinden RDP bağlantısı.", user, ip), key=f"rdp-{ip}-{user}")
        if lt in ("3", "8") and self._remote_ip(ip):
            return Alert(MEDIUM, t("Ağ üzerinden oturum açıldı"),
                         t("'{0}' hesabıyla {1} adresinden ({2}) giriş.", user, ip, t(LOGON_TYPE_NAMES.get(lt, lt))),
                         key=f"netlogon-{ip}-{user}", trust_key=f"netlogon:{ip}|{user.lower()}",
                         trust_label=t("Ağdan giriş: {0}, {1}", user, ip),
                         facts=[t("Bilgisayar adı: {0}", d.get('WorkstationName', t("bildirmedi"))), t("Adres: {0}", ip),
                                t("Hesap: {0}", user)])
        return None

    def user_created(self, ev):
        d = ev["data"]
        return Alert(HIGH, t("Yeni kullanıcı hesabı oluşturuldu"),
                     t("Hesap: {0} — oluşturan: {1}", d.get('TargetUserName'), d.get('SubjectUserName')), facts=self._actor(d))

    def user_deleted(self, ev):
        d = ev["data"]
        return Alert(MEDIUM, t("Kullanıcı hesabı silindi"),
                     t("Hesap: {0} — silen: {1}", d.get('TargetUserName'), d.get('SubjectUserName')), facts=self._actor(d))

    @staticmethod
    def _actor(d) -> list[str]:
        who = d.get("SubjectUserName", t("bildirilmedi"))
        note = t(" (Windows'un kendisi veya bir servis)") if who.endswith("$") else ""
        return [t("İşlemi yapan: {0}\\{1}{2}", d.get('SubjectDomainName', '?'), who, note)]

    def group_add(self, ev):
        d = ev["data"]
        member = d.get("MemberName", "-")
        if member in ("-", ""):
            member = sid_to_name(d.get("MemberSid", "?"))
        group = d.get("TargetUserName", "?")
        sev = HIGH if group.lower() in ("administrators", "yöneticiler", "remote desktop users",
                                        "uzak masaüstü kullanıcıları") else MEDIUM
        return Alert(sev, t("Bir hesap yerel gruba eklendi"), t("{0} → '{1}' grubu", member, group), facts=self._actor(d))

    def locked_out(self, ev):
        return Alert(MEDIUM, t("Hesap kilitlendi"),
                     t("'{0}' çok fazla yanlış şifre yüzünden kilitlendi.", ev['data'].get('TargetUserName')))

    def log_cleared(self, ev):
        return Alert(HIGH, t("Güvenlik günlüğü silindi!"),
                     t("Silen: {0}. Saldırganlar izlerini böyle siler.", ev['data'].get('SubjectUserName', '?')))


def system_handlers(state: "State") -> dict:
    import re
    known = state.data.setdefault("known_services", [])

    def new_service(ev):
        d = ev["data"]
        name = d.get("ServiceName", "?")
        key = re.sub(r"[\d.]+", "", name).strip().lower()  # ignore version numbers
        detail = f"{name}: {d.get('ImagePath', '?')}"
        info = analysis.inspect(analysis.exe_from_command(d.get("ImagePath", "")))
        facts = analysis.file_facts(info) + [t("Çalıştığı hesap: {0}", d.get('AccountName', t("bildirilmedi"))),
                                             t("Başlama şekli: {0}", d.get('StartType', '?'))]
        comment = analysis.file_comment(info)
        if key in known:  # update of a service seen before
            return Alert(LOW, t("Servis yeniden kuruldu (güncelleme)"), detail, facts=facts, comment=comment)
        known.append(key)
        state.save()
        return Alert(MEDIUM, t("Yeni Windows servisi kuruldu"), detail, facts=facts, comment=comment)

    def cleared(ev):
        if "Eventlog" in ev["provider"]:
            return Alert(HIGH, t("Sistem günlüğü silindi!"), t("Olay günlüklerinin silinmesi şüphelidir."))
        return None

    return {7045: new_service, 104: cleared}


def defender_handlers() -> dict:
    def threat(title, sev):
        def h(ev):
            d = ev["data"]
            name = d.get("Threat Name") or d.get("ThreatName") or "?"
            path = d.get("Path") or d.get("Process Name") or ""
            labels = {"Severity Name": t("Önem"), "Category Name": t("Tür"), "Process Name": t("Program"), "Path": t("Yer"),
                      "Detection User": t("Kullanıcı"), "Action Name": t("Yapılan işlem"), "Error Description": t("Sonuç")}
            facts = [t("Tehdit: {0}", name)] + [f"{v}: {d[k][:300]}" for k, v in labels.items() if d.get(k)]
            if not path.lower().startswith("cmdline:"):
                return Alert(sev, t(title), f"{name} {path[:300]}".strip(), facts=facts)
            # A command line can be thousands of characters long and contain private data; keep it out of the title and the phone.
            comment = (t("Defender bir dosya değil, çalıştırılmak istenen bir komutu şüpheli buldu. Bunu tehdidin "
                         "adına değil, komutu neyin çalıştırdığına bakarak değerlendir."))
            if "__CLAUDE_CC_" in path or "\\.claude\\" in path or "/.claude/" in path:
                comment += (t(" Komutta Claude Code izi var: o sırada Claude ile çalışıyorsan yanlış alarm "
                              "olabilir. Çalışmıyorsan ciddiye al."))
            return Alert(sev, t(title), t("{0} — bir komut satırında", name), facts=facts, comment=comment)
        return h

    def simple(title, sev, detail=""):
        return lambda ev: Alert(sev, t(title), t(detail))

    return {
        1006: threat("Defender zararlı yazılım buldu", HIGH),
        1015: threat("Defender şüpheli davranış tespit etti", HIGH),
        1116: threat("Defender tehdit tespit etti", HIGH),
        1117: threat("Defender tehdide müdahale etti", MEDIUM),
        1121: threat("Saldırı yüzeyi kuralı bir işlemi engelledi", MEDIUM),
        5001: simple("Defender gerçek zamanlı koruma KAPATILDI", HIGH),
        5010: simple("Defender casus yazılım taraması kapatıldı", HIGH),
        5012: simple("Defender virüs taraması kapatıldı", HIGH),
        5013: simple("Defender ayarlarını değiştirme girişimi engellendi", HIGH,
                     "Tamper Protection bir değişikliği engelledi."),
    }


# --------------------------------------------------------------------------
# Network watcher
# --------------------------------------------------------------------------

def _private_ip(ip: str) -> bool:
    import ipaddress
    try:
        return ipaddress.ip_address(ip.split("%")[0]).is_private
    except ValueError:
        return False


class NetworkWatcher:
    name = "Ağ bağlantıları"

    def __init__(self, app: "Watchdog"):
        self.app = app
        self.known = set(app.state.data["known_listeners"])
        self.learning = app.state.first_run or not self.known
        self.sensitive_baseline: set[int] | None = None

    def poll(self) -> None:
        ports = {int(k): v for k, v in self.app.cfg["sensitive_ports"].items()}
        ignore = {p.lower() for p in self.app.cfg["ignore_listener_processes"]}
        conns = psutil.net_connections(kind="inet")
        sensitive_now: set[int] = set()
        new_known = False

        for c in conns:
            if not c.laddr:
                continue
            lip, lport = c.laddr.ip, c.laddr.port
            if c.status == psutil.CONN_LISTEN and not is_loopback(lip):
                if lport in ports:
                    sensitive_now.add(lport)
                name = proc_name(c.pid)
                if name.lower() not in self.known and name.lower() not in ignore:
                    self.known.add(name.lower())
                    new_known = True
                    if not self.learning:
                        facts, comment, _ = proc_facts(c.pid)
                        self.app.raise_alert(Alert(
                            MEDIUM, t("Yeni bir program dışarıya port açtı"),
                            t("{0} (PID {1}) {2} numaralı portu dinlemeye başladı.", name, c.pid, lport),
                            facts=facts, comment=comment))
            elif c.status == psutil.CONN_ESTABLISHED and c.raddr and lport in ports:
                rip = c.raddr.ip
                if rip not in self.app.own_ips and not is_loopback(rip) \
                        and rip not in self.app.cfg["ignore_remote_ips"]:
                    key = f"inbound-{rip}-{lport}"
                    if self.app.cooling(key):
                        continue
                    facts, comment, _ = proc_facts(c.pid)
                    local = t(" Adres kendi ağından.") if _private_ip(rip) else t(" Adres internetten geliyor; bu daha ciddi.")
                    self.app.raise_alert(Alert(
                        HIGH, t("Dışarıdan bağlantı: {0}", t(ports[lport])),
                        t("{0} adresi bilgisayarının {1} portuna bağlandı ({2}).", rip, lport, proc_name(c.pid)),
                        key=key, facts=[t("Bağlanan: {0}:{1}", rip, c.raddr.port)] + facts, comment=comment + local,
                        trust_key=f"inbound:{rip}|{lport}", trust_label=t("{0} bağlantısı: {1}", t(ports[lport]), rip)))

        if self.sensitive_baseline is None:
            self.sensitive_baseline = sensitive_now
        else:
            for p in sensitive_now - self.sensitive_baseline:
                pid = next((c.pid for c in conns if c.status == psutil.CONN_LISTEN and c.laddr.port == p
                            and not is_loopback(c.laddr.ip)), None)
                facts, comment, _ = proc_facts(pid)
                if p == 139:
                    comment += t(" Windows, yeni bir ağa bağlanınca bu portu kendiliğinden açar.")
                self.app.raise_alert(Alert(HIGH, t("{0} portu açıldı", t(ports[p])),
                                           t("Bilgisayar artık {0} portundan bağlantı kabul ediyor.", p),
                                           facts=facts, comment=comment))
            self.sensitive_baseline = sensitive_now

        if new_known or self.learning:
            self.learning = False
            self.app.state.data["known_listeners"] = sorted(self.known)
            self.app.state.save()


# --------------------------------------------------------------------------
# Registry and startup program watcher
# --------------------------------------------------------------------------

HKCU, HKLM = winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE
AUTORUN_KEYS = [
    (HKCU, r"Software\Microsoft\Windows\CurrentVersion\Run", "HKCU"),
    (HKCU, r"Software\Microsoft\Windows\CurrentVersion\RunOnce", "HKCU"),
    (HKLM, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run", "HKLM"),
    (HKLM, r"SOFTWARE\Microsoft\Windows\CurrentVersion\RunOnce", "HKLM"),
    (HKLM, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Run", "HKLM"),
]
STARTUP_DIRS = [
    Path(os.environ.get("APPDATA", "")) / r"Microsoft\Windows\Start Menu\Programs\Startup",
    Path(os.environ.get("PROGRAMDATA", "")) / r"Microsoft\Windows\Start Menu\Programs\Startup",
]
FW_PROFILES = {"DomainProfile": "Etki alanı", "StandardProfile": "Özel", "PublicProfile": "Ortak"}


def reg_values(hive, path) -> dict[str, str]:
    try:
        k = winreg.OpenKey(hive, path, 0, winreg.KEY_READ | winreg.KEY_WOW64_64KEY)
    except OSError:
        return {}
    out, i = {}, 0
    with k:
        while True:
            try:
                name, val, _ = winreg.EnumValue(k, i)
            except OSError:
                break
            out[name] = str(val)
            i += 1
    return out


def reg_dword(hive, path, name):
    try:
        with winreg.OpenKey(hive, path, 0, winreg.KEY_READ | winreg.KEY_WOW64_64KEY) as k:
            return winreg.QueryValueEx(k, name)[0]
    except OSError:
        return None


class SystemConfigWatcher:
    name = "Sistem ayarları"

    def __init__(self, app: "Watchdog"):
        self.app = app
        self.fw: dict[str, int | None] = {}
        self.rdp_deny = None
        self.first = True

    @staticmethod
    def autorun_alert(title: str, k: str, v: str) -> Alert:
        name = k.split("\\")[-1]
        info = analysis.inspect(v if os.path.isfile(v) else analysis.exe_from_command(v))
        if info.name.lower().endswith(".lnk"):
            comment = t("Bu bir kısayol; hangi programı açtığını görmek için sağ tıklayıp Özellikler'e bak.")
        else:
            comment = analysis.file_comment(info)
        ident = info.identity
        return Alert(MEDIUM, title, f"{name}: {v}", facts=[t("Yer: {0}", k.replace("Başlangıç klasörü", t("Başlangıç klasörü")))] + analysis.file_facts(info), comment=comment,
                     trust_key=f"autorun:{guards.normalize(k)}|{guards.normalize(v)}|{ident}" if ident else None,
                     trust_label=t("Açılış programı: {0}", name))

    def current_autoruns(self) -> dict[str, str]:
        cur = {}
        for hive, path, hname in AUTORUN_KEYS:
            for name, val in reg_values(hive, path).items():
                cur[f"{hname}\\{path}\\{name}"] = val
        for d in STARTUP_DIRS:
            try:
                for f in d.iterdir():
                    if f.name.lower() != "desktop.ini":
                        cur[f"Başlangıç klasörü\\{f.name}"] = str(f)
            except OSError:
                pass
        return cur

    def poll(self) -> None:
        # Firewall
        for prof, label in FW_PROFILES.items():
            v = reg_dword(HKLM, rf"SYSTEM\CurrentControlSet\Services\SharedAccess\Parameters\FirewallPolicy\{prof}",
                          "EnableFirewall")
            old = self.fw.get(prof)
            if v == 0 and (old == 1 or (self.first and old is None)):
                self.app.raise_alert(Alert(HIGH if not self.first else MEDIUM,
                                           t("Windows Güvenlik Duvarı kapalı ({0} ağ)", t(label)),
                                           t("Güvenlik duvarı bu ağ profili için devre dışı.")))
            self.fw[prof] = v

        # Remote Desktop
        deny = reg_dword(HKLM, r"SYSTEM\CurrentControlSet\Control\Terminal Server", "fDenyTSConnections")
        if deny == 0 and (self.rdp_deny == 1 or self.first):
            self.app.raise_alert(Alert(HIGH if not self.first else MEDIUM,
                                       t("Uzak Masaüstü (RDP) açık"),
                                       t("Bu bilgisayara uzaktan bağlanılabilir. Kullanmıyorsan kapatman önerilir.")))
        self.rdp_deny = deny

        # Startup programs
        known: dict = self.app.state.data["known_autoruns"]
        cur = self.current_autoruns()
        learning = self.app.state.first_run and self.first
        for k, v in cur.items():
            if k not in known:
                if not learning:
                    self.app.raise_alert(self.autorun_alert(t("Açılışa yeni program eklendi"), k, v))
            elif known[k] != v and not learning:
                self.app.raise_alert(self.autorun_alert(t("Açılış programı değiştirildi"), k, v))
        if cur != known:
            self.app.state.data["known_autoruns"] = cur
            self.app.state.save()
        self.first = False


# --------------------------------------------------------------------------
# Application
# --------------------------------------------------------------------------

SEV_COLOR = {HIGH: "#d93025", MEDIUM: "#e8a317", LOW: "#888888"}


class AlertWindow:
    """The alert window that opens when you click the dog (runs on its own Tk thread)."""

    def __init__(self, app: "Watchdog"):
        self.app = app
        self.cmds: queue.Queue[str] = queue.Queue()
        threading.Thread(target=self._run, daemon=True).start()

    @property
    def dog(self) -> str:
        return self.app.dog

    def show(self) -> None:
        self.cmds.put("show")

    def refresh(self) -> None:
        self.cmds.put("refresh")

    def close(self) -> None:
        self.cmds.put("quit")

    def _run(self) -> None:
        import tkinter as tk
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass
        self.tk = tk
        root = self.root = tk.Tk()
        root.withdraw()
        self.settings = None
        root.title(t("{0} — Uyarılar", self.dog))
        root.geometry(f"{int(root.winfo_fpixels('6.8i'))}x{int(root.winfo_fpixels('6i'))}")
        root.minsize(420, 300)
        try:
            self._icon = self.pet_photo(root, self.app.cfg["breed"], 64)
            root.iconphoto(True, self._icon)
        except Exception:
            pass
        root.protocol("WM_DELETE_WINDOW", self._ok)

        self.header = tk.Label(root, font=("Segoe UI", 13, "bold"), anchor="w", padx=14, pady=10)
        self.header.pack(fill="x")

        body = tk.Frame(root)
        sb = tk.Scrollbar(body)
        sb.pack(side="right", fill="y")
        box = self.text = tk.Text(body, wrap="word", font=("Segoe UI", 10), relief="flat", padx=10, pady=6,
                                yscrollcommand=sb.set, cursor="arrow", bg="#fafafa")
        box.pack(side="left", fill="both", expand=True)
        sb.config(command=box.yview)
        box.tag_configure("time", foreground="#777777", font=("Segoe UI", 9))
        box.tag_configure("title", font=("Segoe UI", 11, "bold"), spacing1=2)
        box.tag_configure("detail", lmargin1=18, lmargin2=18, spacing1=2)
        box.tag_configure("advice", lmargin1=18, lmargin2=18, spacing1=4, spacing3=4,
                        foreground="#1a5fb4")
        box.tag_configure("fact", lmargin1=18, lmargin2=30, foreground="#555555", font=("Segoe UI", 9))
        box.tag_configure("comment", lmargin1=18, lmargin2=18, spacing1=2, spacing3=4,
                        font=("Segoe UI", 10, "bold"))
        box.tag_configure("old", foreground="#999999")
        box.tag_configure("sep", font=("Segoe UI", 4))
        box.tag_configure("empty", font=("Segoe UI", 11), foreground="#555555", justify="center", spacing1=60)
        for sev, col in SEV_COLOR.items():
            box.tag_configure(f"sev{sev}", foreground=col, font=("Segoe UI", 10, "bold"))

        bar = tk.Frame(root, pady=10)
        bar.pack(side="bottom", fill="x", padx=10)
        body.pack(fill="both", expand=True, padx=10)
        self.ok_button = tk.Button(bar, text=t("  Tamam, gördüm — {0} uyusun  ", self.dog), font=("Segoe UI", 10, "bold"),
                                   command=self._ok)
        self.ok_button.pack(side="right")
        self.settings_button = tk.Button(bar, text=t("Ayarlar"), command=self._settings_window)
        self.settings_button.pack(side="left", padx=(0, 6))
        self.log_button = tk.Button(bar, text=t("Günlük dosyasını aç"), command=self.app.open_log)
        self.log_button.pack(side="left", padx=(0, 6))
        self.card_button = tk.Button(bar, text=t("Güvenlik karnesi"), command=self._card_window)
        self.card_button.pack(side="left")

        root.after(200, self._pump)
        root.mainloop()

    def _pump(self) -> None:
        try:
            while True:
                c = self.cmds.get_nowait()
                if c == "show":
                    self._fill()
                    r = self.root
                    r.deiconify()
                    r.lift()
                    r.attributes("-topmost", True)
                    r.after(400, lambda: r.attributes("-topmost", False))
                    r.focus_force()
                elif c == "refresh" and self.root.state() != "withdrawn":
                    self._fill()
                elif c == "trusted":
                    self._trusted_window()
                elif c == "settings":
                    self._settings_window()
                elif c == "card":
                    self._card_window()
                elif c == "welcome":
                    self._welcome_window()
                elif c == "renamed":
                    self.root.title(t("{0} — Uyarılar", self.dog))
                    self.log_button.config(text=t("Günlük dosyasını aç"))
                    self.settings_button.config(text=t("Ayarlar"))
                    self.card_button.config(text=t("Güvenlik karnesi"))
                    self._icon = self.pet_photo(self.root, self.app.cfg["breed"], 64)
                    self.root.iconphoto(True, self._icon)
                    self.ok_button.config(text=t("  Tamam, gördüm — {0} uyusun  ", self.dog))
                    self._fill()
                elif c == "phone":
                    self._phone_window()
                elif c == "quit":
                    self.root.destroy()
                    return
        except queue.Empty:
            pass
        self.root.after(200, self._pump)

    def _fill(self) -> None:
        box = self.text
        items = list(self.app.history)[::-1]
        unseen = sum(1 for a in items if not a.seen)
        if unseen:
            self.header.config(text=t("{0}: {1} yeni uyarı var, aşağıda", self.dog, unseen),
                               fg="white", bg=SEV_COLOR[HIGH])
        else:
            self.header.config(text=t("Her şey sakin. {0} uyuyor.", self.dog), fg="#222222", bg="#e6f0e6")
        box.config(state="normal")
        box.delete("1.0", "end")
        if not items:
            box.insert("end", t("Henüz hiç uyarı yok.\n{0} mışıl mışıl uyuyor.", self.dog), "empty")
        for item in self.app.paused_groups():
            names = ", ".join(dict.fromkeys(x[2] for x in item))
            box.insert("end", t("⏸ Duraklatıldı: {0} (PID {1})   ", names, item[0][0]), ("title",))
            box.window_create("end", window=self.tk.Button(
                box, text=t("Devam ettir"), font=("Segoe UI", 9), cursor="hand2",
                command=lambda i=item: self._act(self.app.resume_process, i)))
            box.insert("end", "\n\n")
        for a in items:
            extra = () if not a.seen else ("old",)
            box.insert("end", f"● {sev_name(a.severity)}  ", (f"sev{a.severity}",))
            box.insert("end", t("{0:%d.%m.%Y %H:%M:%S}", a.when) + ("" if a.seen else t("   (yeni)")) + "\n", ("time",))
            box.insert("end", a.title + "\n", ("title",) + extra)
            if a.detail:
                box.insert("end", a.detail + "\n", ("detail",) + extra)
            for line in a.facts:
                box.insert("end", line + "\n", ("fact",) + extra)
            box.insert("end", t("Ne yapmalıyım? ") + (a.advice or advice_for(a.title)) + "\n", ("advice",) + extra)
            if a.comment:
                box.insert("end", t("Yorum: ") + a.comment + "\n", ("comment",) + extra)
            paused = {(x[0], x[1]) for g in self.app.paused_groups() for x in g}
            for pid, created, name in a.suspects:
                if (pid, created) in paused or not psutil.pid_exists(pid):
                    continue
                box.insert("end", "   ")
                box.window_create("end", window=self.tk.Button(
                    box, text=t("Duraklat: {0} (PID {1})", name, pid), font=("Segoe UI", 9), cursor="hand2",
                    command=lambda p=pid, c=created: self._act(self.app.pause_process, p, c)))
                box.insert("end", "\n")
            if a.trust_key:
                if self.app.is_trusted(a.trust_key):
                    box.insert("end", t("✓ Tanıdık: bunun için artık havlamam.\n"), ("fact",))
                else:
                    box.insert("end", "   ")
                    box.window_create("end", window=self.tk.Button(
                        box, text=t("Bunu tanıyorum"), font=("Segoe UI", 9), cursor="hand2",
                        command=lambda a=a: (self.app.trust(a.trust_key, a.trust_label), self._fill())))
                    box.insert("end", "\n")
            box.insert("end", "\n", ("sep",))
        box.config(state="disabled")
        box.yview_moveto(0)

    def _act(self, action, *args) -> None:
        try:
            action(*args)
        except pause.PauseError as e:
            self._fill()
            self.header.config(text=str(e), fg="white", bg=SEV_COLOR[HIGH])
            return
        self._fill()

    def _dialog(self, title: str):
        w = self.tk.Toplevel(self.root)
        w.title(f"{self.dog} — {title}")
        w.attributes("-topmost", True)
        w.after(400, lambda: w.attributes("-topmost", False))
        return w

    def pet_photo(self, master, breed: str, size: int):
        from PIL import ImageTk
        return ImageTk.PhotoImage(art.small(art.head("#2F6FDE", breed=breed), size), master=master)

    def _welcome_window(self) -> None:
        """First run: choose language, pet, breed and name."""
        tk, w = self.tk, self._dialog(t("Hoş geldin"))
        from tkinter import ttk
        w.resizable(False, False)
        choice = {"language": i18n.language(), "breed": self.app.cfg["breed"], "name": ""}
        body = None

        def names(kind: str) -> dict[str, str]:
            return {b: t(v["name"]).split(" — ", 1)[1] for b, v in art.BREEDS.items() if art.kind(b) == kind}

        def finish(name: str) -> None:
            name = name.strip() or default_name(choice["breed"])
            clean, errors = settings.validate({"dog_name": name})
            if errors:
                w.msg.config(text=errors[0])
                return
            try:
                self.app.adopt(clean["dog_name"], choice["breed"], choice["language"])
            except OSError as e:
                w.msg.config(text=t("Kaydedemedim: {0}", e.strerror))
                return
            w.destroy()

        def change(key: str, value: str) -> None:
            choice["name"] = w.entry.get()
            choice[key] = value
            i18n.set_language(choice["language"])
            i18n.set_pet(art.kind(choice["breed"]))
            draw()

        def draw() -> None:
            nonlocal body
            if body:
                body.destroy()
            kind, font = art.kind(choice["breed"]), ("Segoe UI", 10)
            w.title(t("Yeni köpeğin geldi!"))
            body = tk.Frame(w)
            body.pack(padx=30, pady=(10, 16))
            row = tk.Frame(body)
            row.pack(anchor="e")
            for code in ("en", "tr"):
                tk.Button(row, text=i18n.LANGUAGES[code], font=("Segoe UI", 9), relief="sunken" if code == choice["language"] else "raised",
                          command=lambda c=code: change("language", c)).pack(side="left", padx=2)
            w.photo = self.pet_photo(w, choice["breed"], 128)
            tk.Label(body, image=w.photo).pack(pady=(4, 6))
            tk.Label(body, text=t("Merhaba! Bilgisayarının yeni bekçi köpeğiyim."), font=("Segoe UI", 13, "bold")).pack()
            tk.Label(body, text=t("Görev çubuğunda uyurum, şüpheli bir şey olursa havlarım.\nBana ne isim verirsin? Kendi "
                                  "köpeğinin adı da olur."), font=font).pack(pady=8)
            row = tk.Frame(body)
            row.pack(pady=(0, 8))
            for k, label in (("dog", t("🐶 Köpek")), ("cat", t("🐱 Kedi"))):
                tk.Button(row, text=label, font=("Segoe UI", 11), width=9, relief="sunken" if k == kind else "raised",
                          command=lambda k=k: change("breed", next(iter(names(k))))).pack(side="left", padx=3)
            breeds = names(kind)
            w.breed = ttk.Combobox(row, values=list(breeds.values()), state="readonly", width=24, font=font)
            w.breed.set(breeds[choice["breed"]])
            w.breed.bind("<<ComboboxSelected>>", lambda _: change("breed", list(breeds)[w.breed.current()]))
            w.breed.pack(side="left", padx=(10, 0))
            w.entry = tk.Entry(body, font=("Segoe UI", 14), justify="center", width=20)
            w.entry.insert(0, choice["name"])
            w.entry.pack(pady=4)
            w.entry.bind("<Return>", lambda _: finish(w.entry.get()))
            w.msg = tk.Label(body, font=("Segoe UI", 9), fg="#d93025")
            w.msg.pack()
            tk.Button(body, text=t("  Nöbete başla  "), font=("Segoe UI", 11, "bold"),
                      command=lambda: finish(w.entry.get())).pack()
            w.entry.focus_set()
        draw()
        self.welcome, w.change, w.finish = w, change, finish
        w.protocol("WM_DELETE_WINDOW", lambda: finish(""))  # closing it without a name keeps the default
        w.after(500, w.focus_force)

    def _card_window(self) -> None:
        """Security report card; the data is collected in the background."""
        tk, w = self.tk, self._dialog(t("Güvenlik karnesi"))
        w.resizable(False, False)
        body = tk.Frame(w, padx=20, pady=14)
        body.pack()
        wait = tk.Label(body, text=t("Korumalara bakıyorum…"), font=("Segoe UI", 11), padx=80, pady=40)
        wait.pack()
        result: queue.Queue = queue.Queue()

        def work() -> None:
            try:
                result.put(card.grade(card.collect(self.app.state.data.get("disk_health", "bilinmiyor"))))
            except Exception:
                log_error("card")
                result.put((None, []))
        threading.Thread(target=work, daemon=True).start()

        def ready() -> None:
            if not w.winfo_exists():
                return
            try:
                score, items = result.get_nowait()
            except queue.Empty:
                w.after(200, ready)
                return
            wait.destroy()
            self.draw_card(body, score, items)
        w.after(200, ready)

    def draw_card(self, body, score, items) -> None:
        tk = self.tk
        top = tk.Frame(body)
        top.pack(fill="x")
        c = tk.Canvas(top, width=120, height=120, highlightthickness=0)
        c.pack(side="left")
        c.create_oval(5, 5, 115, 115, fill=card.color(score), width=0)
        c.create_text(60, 54, text="?" if score is None else score, fill="white", font=("Segoe UI", 28, "bold"))
        c.create_text(60, 87, text="/ 100", fill="white", font=("Segoe UI", 10))
        tk.Label(top, text=card.verdict(score), font=("Segoe UI", 13, "bold"), wraplength=400, justify="left",
                 padx=16).pack(side="left")
        for i in sorted(items, key=lambda i: (i.ok is not False, i.ok is None, -i.weight)):
            row = tk.Frame(body)
            row.pack(fill="x", pady=(8, 0))
            mark, col = ("✗", "#d93025") if i.ok is False else ("✓", "#1e8e3e") if i.ok else ("–", "#888888")
            tk.Label(row, text=mark, fg=col, font=("Segoe UI", 12, "bold"), width=2).pack(side="left", anchor="n")
            if i.link and i.ok is False:
                tk.Button(row, text=t("Ayarı aç"), font=("Segoe UI", 9), cursor="hand2",
                          command=lambda u=i.link: self._open_setting(u)).pack(side="right", anchor="n", padx=(12, 0))
            text = tk.Frame(row)
            text.pack(side="left", fill="x")
            tk.Label(text, text=i.text, font=("Segoe UI", 10, "bold" if i.ok is False else "normal"), wraplength=440,
                     justify="left").pack(anchor="w")
            if i.fix:
                tk.Label(text, text=i.fix, font=("Segoe UI", 9), fg="#555555", wraplength=440, justify="left").pack(anchor="w")
        tk.Label(body, text=t("Yalnızca bakar, hiçbir ayarı değiştirmem. Yüksek puan saldırı olmayacağı anlamına gelmez."),
                 font=("Segoe UI", 9), fg="#777777", wraplength=540, justify="left").pack(anchor="w", pady=(14, 0))

    @staticmethod
    def _open_setting(link: str) -> None:
        try:
            os.startfile(link)
        except OSError:
            log_error("open-setting")

    def _settings_window(self) -> None:
        if self.settings and self.settings.win.winfo_exists():
            self.settings.win.lift()
            self.settings.win.focus_force()
        else:
            self.settings = settings.SettingsWindow(self)

    def _trusted_window(self) -> None:
        tk, w = self.tk, self._dialog(t("Tanıdıklar"))
        tk.Label(w, text=t("Bunlar için havlamam, sadece günlüğe yazarım."), font=("Segoe UI", 10), padx=12,
                 pady=8).pack(anchor="w")
        box = tk.Listbox(w, font=("Segoe UI", 10), width=80, height=14)
        box.pack(fill="both", expand=True, padx=12)
        keys: list[str] = []

        def fill():
            box.delete(0, "end")
            keys[:] = list(self.app.state.data.get("trusted", {}))
            for k in keys:
                box.insert("end", self.app.state.data["trusted"][k])

        def remove():
            for i in reversed(box.curselection()):
                self.app.untrust(keys[i])
            fill()
            self._fill()
        fill()
        tk.Button(w, text=t("Seçileni listeden çıkar (yeniden havla)"), command=remove).pack(pady=10)

    def _phone_window(self) -> None:
        tk, w, ph = self.tk, self._dialog(t("Telefona bildirim")), self.app.phone
        out: queue.Queue = queue.Queue()
        msg = tk.Label(w, font=("Segoe UI", 10), justify="left", wraplength=560, padx=14, pady=10)
        msg.pack(anchor="w")
        if ph.on:
            msg.config(text=t("Açık. YÜKSEK uyarılar Telegram ile şu kişiye gidiyor: {0}", ph.cfg['who']))
            tk.Button(w, text=t("Bağlantıyı kes"), command=lambda: (ph.disconnect(), self.app.icon.update_menu(),
                                                                 w.destroy())).pack(pady=10)
            return
        msg.config(text=(
            t("Bu bilgisayardaki YÜKSEK uyarılar Telegram ile telefonuna gelir.\n\n1. Telegram'da @BotFather'a "
              "/newbot yaz ve bir bot oluştur.\n2. Verdiği bot anahtarını aşağıya yapıştır ve Bağlan'a "
              "bas.\n\nGönderilenler: bilgisayarın adı, uyarının başlığı, kısa açıklaması ve yorumu. Bunların içinde "
              "kullanıcı adı, program adı veya IP adresi olabilir ve Telegram'ın sunucularından geçer.\nBu "
              "bilgisayarı başkası kullanıyorsa ona haber ver. Ayarın açık olduğu sağ tık menüsünde görünür.")))
        entry = tk.Entry(w, width=60, show="•", font=("Segoe UI", 10))
        entry.pack(padx=14, pady=4)
        closed = threading.Event()
        w.protocol("WM_DELETE_WINDOW", lambda: (closed.set(), w.destroy()))

        def work(token):
            try:
                who = ph.pair(token, lambda bot, code: out.put(
                    ("code", t("Telegram'da @{0} botunu aç, Başlat'a bas ve şu kodu gönder:\n\n{1}\n\nBekliyorum…", bot, code))),
                    closed.is_set)
                out.put(("done", t("Bağlandı: {0}. Deneme mesajı gönderildi.", who)))
            except phone.PhoneError as e:
                out.put(("error", str(e)))
            except Exception:
                log_error("telegram-pair")
                out.put(("error", t("Beklenmeyen bir hata oldu; errors.log dosyasına yazdım.")))

        def start():
            btn.config(state="disabled")
            threading.Thread(target=work, args=(entry.get(),), daemon=True).start()

        def pump():
            if closed.is_set():
                return
            try:
                kind, text = out.get_nowait()
                msg.config(text=text)
                if kind == "error":
                    btn.config(state="normal")
                elif kind == "done":
                    entry.destroy()
                    btn.destroy()
                    self.app.icon.update_menu()
            except queue.Empty:
                pass
            w.after(200, pump)
        btn = tk.Button(w, text=t("Bağlan"), font=("Segoe UI", 10, "bold"), command=start)
        btn.pack(pady=10)
        pump()

    def _ok(self) -> None:
        self.app.acknowledge()
        self.root.withdraw()


class Watchdog:
    def __init__(self) -> None:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        ensure_assets()
        self.cfg = load_config()
        self.state = State()
        self.own_ips = own_ips()
        self.alerts: queue.Queue[Alert] = queue.Queue()
        self.cooldowns: dict[str, float] = {}
        self.unseen = 0
        self.history: deque[Alert] = deque(maxlen=200)
        self.muted_until = 0.0
        self.last_bark = 0.0
        self.stop = threading.Event()
        for key in ("night_mode", "force_sound"):  # 1.1.0 kept these two in state.json
            if key in self.state.data:
                self.cfg[key] = bool(self.state.data.pop(key))
                save_config(self.cfg)
                self.state.save()
        self.log_error = log_error
        self.trap_alarm = False
        self.problems: dict[str, str] = {}  # watchers that aren't working
        self.load_pet()
        self.admin = is_admin()

        sec = SecurityRules(self)
        self.watchers = [
            EventLogWatcher(self, "Security", sec.handlers()),
            EventLogWatcher(self, "System", {**system_handlers(self.state), **disk.disk_event_handlers()}),
            EventLogWatcher(self, "Microsoft-Windows-Windows Defender/Operational", defender_handlers()),
            NetworkWatcher(self),
            SystemConfigWatcher(self),
            guards.RansomTrap(self),
        ]
        self.watchers += [guards.TaskWatcher(self), guards.UsbWatcher(self), disk.FileWatcher(self),
                          disk.WriteWatcher(self), disk.DiskWatcher(self)]
        self.watchers += [programs.ProgramWatcher(self), programs.ExclusionWatcher(self)]
        self.lan = guards.LanWatcher(self)
        self.watchers.append(self.lan)
        self.phone = phone.Phone(DATA_DIR / "telegram.json", os.environ.get("COMPUTERNAME", "bilgisayar"),
                                 lambda: self.dog, log_error)
        if self.state.data.get("last_report") is None:
            self.state.set("last_report", time.time())

        self.icon = DogIcon("Watchdog", self.img_sleep, t("{0} — her şey sakin", self.dog), self.build_menu())

    # --- settings ---
    @property
    def dog(self) -> str:
        return self.cfg["dog_name"]

    _pets: dict[str, dict] = {}  # icons are kept: DogIcon matches handles by image identity

    def load_pet(self) -> None:
        breed = self.cfg["breed"]
        i18n.set_pet(art.kind(breed))
        if breed not in self._pets:
            self._pets[breed] = art.icons(breed)
        pet = self._pets[breed]
        self.img_frames, self.img_alert, self.img_sick = pet["frames"], pet["alert"], pet["sick"]
        self.img_sleep = self.img_frames[-1]

    def apply_settings(self, new: dict) -> None:
        """Saves the settings, applies them right away and logs what changed."""
        changed = {k: v for k, v in new.items() if self.cfg.get(k) != v}
        if not changed:
            return
        save_config({**self.cfg, **changed})  # if saving fails, the running settings stay unchanged too
        self.cfg.update(changed)
        if "language" in changed:
            i18n.set_language(changed["language"])
        if "breed" in changed:
            self.load_pet()
        self.write_log(Alert(LOW, t("Ayarlar değiştirildi"), ", ".join(
            f"{t(settings.FIELDS[k][2])}: {settings.to_form(k, v)}".replace("True", t("açık")).replace("False", t("kapalı"))
            for k, v in changed.items())))
        self.refresh_icon()
        self.icon.update_menu()
        if {"dog_name", "language", "breed"} & set(changed):
            self.window.cmds.put("renamed")

    def adopt(self, name: str, breed: str, language: str) -> None:
        """Saves the first-run choices."""
        new = {"dog_name": name, "breed": breed, "language": language}
        save_config({**self.cfg, **new})
        self.cfg.update(new)
        i18n.set_language(language)
        self.load_pet()
        self.refresh_icon()
        self.icon.update_menu()
        self.window.cmds.put("renamed")
        self.notify(t("Merhaba, ben {0}!", name), t("Nöbetteyim. Şüpheli bir şey olursa havlarım."))

    # --- pausing (only when the user presses the button) ---
    def paused_groups(self) -> list[list]:
        """Paused programs that are still frozen; remembered even if the dog restarts."""
        def alive(x):
            try:
                return abs(psutil.Process(x[0]).create_time() - x[1]) < 1
            except psutil.Error:
                return False
        groups = self.state.data.get("paused", [])
        left = [g2 for g in groups if (g2 := [x for x in g if alive(x)])]
        if left != groups:
            self.state.set("paused", left)
        return left

    def pause_process(self, pid: int, created: float) -> None:
        done = pause.pause(pid, created)
        self.state.set("paused", self.paused_groups() + [done])
        self.write_log(Alert(LOW, t("Program duraklatıldı"), ", ".join(f"{n} (PID {p})" for p, _, n in done)))

    def resume_process(self, group: list) -> None:
        left = pause.resume(group)
        others = [g for g in self.paused_groups() if g[0][:2] != list(group[0][:2])]
        self.state.set("paused", others + ([left] if left else []))
        self.write_log(Alert(LOW, t("Program devam ettirildi"), ", ".join(f"{x[2]} (PID {x[0]})" for x in group)))
        if left:
            raise pause.PauseError(t("Bazı parçaları devam ettiremedim: ") + ", ".join(x[2] for x in left))

    # --- known things ---
    def is_trusted(self, key: str | None) -> bool:
        return key is not None and key in self.state.data.get("trusted", {})

    def trust(self, key: str, label: str, save: bool = True) -> None:
        with self.state.lock:
            self.state.data["trusted"] = {**self.state.data.get("trusted", {}), key: label}
            if save:
                self.state.save()

    def untrust(self, key: str) -> None:
        self.state.set("trusted", {k: v for k, v in self.state.data.get("trusted", {}).items() if k != key})

    # --- appearance ---
    def refresh_icon(self) -> None:
        if self.unseen:
            img, title = self.img_alert, t("{0} — {1} uyarı! Görmek için tıkla", self.dog, self.unseen)
        elif self.problems:
            img, title = self.img_sick, t("{0} iyi değil: {1} izlenemiyor", self.dog, ', '.join(map(t, self.problems)))
        else:
            img, title = self.img_sleep, t("{0} — her şey sakin", self.dog)
        self.icon.icon = img
        self.icon.title = title[:127]

    def animator(self) -> None:
        i = 0
        while not self.stop.wait(1.5):
            if self.cfg["animate"] and not self.unseen and not self.problems:
                i = (i + 1) % len(self.img_frames)
                try:
                    self.icon.icon = self.img_frames[i]
                except Exception:
                    pass  # Explorer may be restarting

    def force_sound(self) -> bool:
        return self.cfg["force_sound"]

    def is_night(self) -> bool:
        if not self.cfg["night_mode"]:
            return False
        h, a, b = datetime.now().hour, self.cfg["night_start"], self.cfg["night_end"]
        return a <= h < b if a <= b else h >= a or h < b

    # --- alert flow ---
    def cooling(self, key: str) -> bool:
        return time.time() - self.cooldowns.get(key, 0) < self.cfg["alert_cooldown_minutes"] * 60

    def raise_alert(self, alert: Alert) -> None:
        if self.is_trusted(alert.trust_key):
            alert.severity = LOW
        if not alert.comment:
            alert.comment = comment_for(alert.title)
        if alert.key:
            if self.cooling(alert.key):
                return
            self.cooldowns[alert.key] = time.time()
        self.alerts.put(alert)

    def dispatcher(self) -> None:
        while not self.stop.is_set():
            try:
                first = self.alerts.get(timeout=1)
            except queue.Empty:
                continue
            time.sleep(0.5)  # collect alerts that arrive together
            batch = [first]
            while not self.alerts.empty():
                batch.append(self.alerts.get_nowait())
            try:
                self.handle(batch)
            except Exception:
                log_error("dispatcher")

    def handle(self, batch: list[Alert]) -> None:
        for a in batch:
            self.write_log(a)
            if a.quiet:
                self.history.append(a)
                self.notify(a.title, t("{0}\nAyrıntı için {1} simgesine tıkla.", a.detail, self.dog))
                self.window.refresh()
        important = [a for a in batch if a.severity >= MEDIUM and not a.quiet]
        if not important:
            return
        for a in important:
            if a.severity == HIGH:
                self.phone.send_alert(a)
        self.history.extend(important)
        self.unseen += len(important)
        self.refresh_icon()
        if len(important) == 1:
            a = important[0]
            self.notify(a.title, t("{0}\nAyrıntı için {1} simgesine tıkla.", a.detail, self.dog))
        else:
            top = max(important, key=lambda a: a.severity)
            self.notify(t("{0} yeni uyarı", len(important)), t("{0}\nHepsini görmek için {1} simgesine tıkla.", top.title, self.dog))
        self.bark(max(a.severity for a in important))
        self.window.refresh()
        if self.cfg.get("open_window_on_high_alert", True) and any(a.severity == HIGH for a in important):
            self.window.show()

    def write_log(self, a: Alert) -> None:
        with EVENT_LOG.open("a", encoding="utf-8") as f:
            f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} [{sev_name(a.severity)}] {a.title} — {a.detail}\n")
            for line in a.facts + ([t("Yorum: {0}", a.comment)] if a.comment else []):
                f.write(f"    {line}\n")
        if not a.quiet:
            week = time.time() - 8 * 86400
            self.state.set("events", [e for e in self.state.data.get("events", []) if e[0] > week][-999:]
                           + [[time.time(), a.severity, a.title]])

    def notify(self, title: str, msg: str) -> None:
        try:
            self.icon.notify(msg[:250] or " ", (("🐈 " if art.kind(self.cfg["breed"]) == "cat" else "🐕 ") + title)[:63])
        except Exception:
            log_error("notify")

    def bark(self, severity: int) -> None:
        now = time.time()
        if not self.cfg["bark"] or now < self.muted_until:
            return
        if now - self.last_bark < self.cfg["bark_min_interval_seconds"]:
            return
        night = self.is_night()
        if night and severity < HIGH:
            return
        self.last_bark = now
        try:
            loud = severity == HIGH and not night
            normal, soft = SOUNDS[art.kind(self.cfg["breed"])]
            if loud and self.force_sound():
                audio.play_loud(str(ASSET_DIR / normal), float(self.cfg["force_sound_min_volume"]), log_error)
                return
            winsound.PlaySound(str(ASSET_DIR / (normal if loud else soft)), winsound.SND_FILENAME | winsound.SND_ASYNC)
        except Exception:
            log_error("bark")

    # --- watch loop ---
    def monitor(self) -> None:
        if not self.admin:
            self.notify(t("Yönetici yetkisi yok"),
                        t("Güvenlik günlüğü izlenemiyor. Tam koruma için install.ps1 ile kur."))
        self.write_log(Alert(LOW, t("Watchdog başladı"), t("yönetici={0}", self.admin)))
        if "--restarted" in sys.argv:
            self.raise_alert(Alert(MEDIUM, t("Köpek yeniden başlatıldı"), t("{0} beklenmedik şekilde durmuştu; şimdi yine "
                                                                             "nöbette.", self.dog),
                                   comment=t("Büyük olasılıkla bir program hatası. Ama bazı zararlı programlar da "
                                             "güvenlik araçlarını kapatmaya çalışır; aynı saatlerde başka uyarı "
                                             "varsa dikkat et.")))
        tick = 0
        fails: dict[str, int] = {}
        while not self.stop.is_set():
            if tick % 12 == 0:
                self.own_ips = own_ips()
            if tick < 60 and tick % 3 == 1:  # try a few times until Explorer creates the entry
                try:
                    promote_tray_icon(self.state)
                except Exception:
                    log_error("promote")
            for w in self.watchers:
                if not self.cfg.get(getattr(w, "setting", None), True):  # turned off in settings
                    if self.problems.pop(w.name, None) is not None:
                        self.refresh_icon()
                    continue
                try:
                    w.poll()
                    fails[w.name] = 0
                    if self.problems.pop(w.name, None) is not None:
                        self.write_log(Alert(LOW, t("Nöbetçi düzeldi"), t(w.name)))
                        self.refresh_icon()
                except Exception as e:
                    n = fails[w.name] = fails.get(w.name, 0) + 1
                    if n % 500 == 1:  # don't let the same error fill the log
                        log_error(w.name)
                    if n == 3:
                        self.problems[w.name] = str(e)
                        self.write_log(Alert(LOW, t("Nöbetçi çalışmıyor"), f"{t(w.name)}: {e}"))
                        self.refresh_icon()
            try:
                HEARTBEAT.write_text(str(time.time()))
                if self.cfg["weekly_report"] and time.time() - self.state.data["last_report"] > 7 * 86400:
                    self.weekly_report()
            except Exception:
                log_error("monitor")
            tick += 1
            self.stop.wait(self.cfg["poll_seconds"])

    # --- weekly report ---
    def weekly_report(self, *_) -> None:
        self.state.set("last_report", time.time())
        threading.Thread(target=self._weekly_report, daemon=True).start()

    def _weekly_report(self) -> None:
        since = time.time() - 7 * 86400
        ev = [e for e in self.state.data.get("events", []) if e[0] > since]
        high, med = (sum(1 for e in ev if e[1] == s) for s in (HIGH, MEDIUM))
        facts = []
        counts: dict[str, int] = {}
        for _, sev, title in ev:
            if sev >= MEDIUM:
                counts[title] = counts.get(title, 0) + 1
        facts += [t("{0} kez: {1}", n, title) for title, n in sorted(counts.items(), key=lambda x: -x[1])[:8]]
        warn = []
        s = card.collect(self.state.data.get("disk_health", "bilinmiyor"))
        score, _items = card.grade(s)
        if score is not None:
            old = self.state.data.get("last_score")
            facts.append(t("Güvenlik karnesi: 100 üzerinden {0}", score)
                         + (t(" (önceki: {0})", old) if old not in (None, score) else ""))
            self.state.set("last_score", score)
        if s.get("rt") is None:
            facts.append(t("Defender: durumu okunamadı"))
        elif s["rt"]:
            facts.append(t("Defender: açık (tanımlar {0} günlük)", s.get('age')))
            if (s.get("age") or 0) > 7:
                warn.append(t("Defender'ın virüs tanımları eski."))
        else:
            warn.append(t("Defender'ın gerçek zamanlı koruması kapalı (başka antivirüs kullanıyorsan normal)."))
        off = [t(label) for prof, label in FW_PROFILES.items() if reg_dword(
            HKLM, rf"SYSTEM\CurrentControlSet\Services\SharedAccess\Parameters\FirewallPolicy\{prof}", "EnableFirewall") == 0]
        if off:
            warn.append(t("Güvenlik duvarı kapalı: {0} ağ.", ', '.join(off)))
        else:
            facts.append(t("Güvenlik duvarı: açık"))
        try:
            days = (datetime.now().astimezone() - datetime.fromisoformat(s["upd"]).astimezone()).days
            facts.append(t("Windows en son {0} gün önce güncelleme kurdu", days))
            if days > 45:
                warn.append(t("Windows uzun süredir güncelleme kurmamış."))
        except (KeyError, TypeError, ValueError):
            facts.append(t("Windows güncellemeleri: durumu okunamadı"))
        health = self.state.data.get("disk_health", "bilinmiyor")
        if health == "sorunlu":
            warn.append(t("Windows bir diskin sağlıklı olmadığını bildiriyor; yedek al."))
        else:
            facts.append(t("Disk sağlığı: {0}", t(health)))
        for drive, (free, total) in disk.fixed_drives().items():
            line = t("{0} sürücüsünde {1:.0f} GB boş (%{2:.0f})", drive, free / 1e9, free / total * 100)
            if free / total * 100 < self.cfg["disk_low_percent"]:
                warn.append(line + ".")
            else:
                facts.append(line)
        if self.problems:
            warn.append(t("{0} şunları izleyemiyor: {1}.", self.dog, ', '.join(map(t, self.problems))))
        facts += [t("DİKKAT: {0}", x) for x in warn]
        comment = (t("Yukarıda DİKKAT yazan konulara bakmanı öneririm.") if warn else
                   t("Bu hafta YÜKSEK uyarı var; hepsini tanıdığından emin ol.") if high else
                   t("Sakin bir hafta. Dikkat gerektiren bir şey görmedim."))
        self.raise_alert(Alert(LOW, t("Haftalık özet"), t("Son 7 günde {0} yüksek, {1} orta uyarı.", high, med),
                               facts=facts, comment=comment, quiet=True))

    def toggle_night(self, *_) -> None:
        self.apply_settings({"night_mode": not self.cfg["night_mode"]})

    def toggle_force_sound(self, *_) -> None:
        self.apply_settings({"force_sound": not self.cfg["force_sound"]})

    def toggle_home(self, *_) -> None:
        def work():
            if self.lan.is_home():
                self.lan.clear_home()
                self.notify(t("Ev ağı izlenmiyor"), t("Ağa katılan cihazlara artık bakmıyorum."))
            elif self.lan.set_home():
                self.notify(t("Bu ağ evin olarak kaydedildi"), t("İlk 24 saat cihazları tanıyacağım, sonra "
                                                               "yenilerini haber vereceğim."))
            else:
                self.notify(t("Ağ bulunamadı"), t("Önce evdeki Wi-Fi'a bağlan, sonra yeniden dene."))
            self.icon.update_menu()
        threading.Thread(target=work, daemon=True).start()

    # --- menu ---
    def build_menu(self) -> pystray.Menu:
        M = pystray.MenuItem
        return pystray.Menu(
            M(lambda _: t("Durum: {0}", t("ALARM — ") + str(self.unseen) + t(" uyarı") if self.unseen else t("uyuyor 💤")),
              None, enabled=False),
            M(lambda _: t("Uyarıları göster"), self.show_window, default=True),
            M(lambda _: t("{0} uyusun (uyarıları gördüm)", self.dog), self.acknowledge),
            M(lambda _: t("Günlük dosyasını aç"), self.open_log),
            M(lambda _: t("Haftalık özeti şimdi göster"), self.weekly_report),
            M(lambda _: t("Güvenlik karnesi"), lambda *_: self.window.cmds.put("card")),
            M(lambda _: t("Ayarlar…"), lambda *_: self.window.cmds.put("settings")),
            M(lambda _: t("Tanıdıklar…"), lambda *_: self.window.cmds.put("trusted")),
            pystray.Menu.SEPARATOR,
            M(lambda _: t("Bu ağ evim, yeni cihazları haber ver"), self.toggle_home, checked=lambda _: self.lan.is_home()),
            M(lambda _: t("Telefona bildirim: açık ({0})", self.phone.cfg['who']) if self.phone.on
              else t("Telefona bildirim: kapalı…"), lambda *_: self.window.cmds.put("phone")),
            M(lambda _: t("Gece sessiz modu ({0}:00–{1}:00)", self.cfg['night_start'], self.cfg['night_end']), self.toggle_night,
              checked=lambda _: self.cfg["night_mode"]),
            M(lambda _: t("YÜKSEK uyarıda ses kapalı olsa da havla"), self.toggle_force_sound,
              checked=lambda _: self.force_sound()),
            M(lambda _: t("Sesi aç") if time.time() < self.muted_until else t("1 saat sessize al"), self.toggle_mute),
            M(lambda _: t("Test alarmı"), self.test_alarm),
            pystray.Menu.SEPARATOR,
            M(lambda _: t("Çıkış"), self.quit),
        )

    def show_window(self, *_):
        self.window.show()

    def acknowledge(self, *_):
        for a in self.history:
            a.seen = True
        self.window.refresh()
        self.unseen = 0
        self.trap_alarm = False  # the trap is set again in the next round
        self.refresh_icon()

    def open_log(self, *_):
        EVENT_LOG.touch()
        subprocess.Popen(["notepad.exe", str(EVENT_LOG)])

    def toggle_mute(self, *_):
        self.muted_until = 0 if time.time() < self.muted_until else time.time() + 3600

    def test_alarm(self, *_):
        self.last_bark = 0
        self.raise_alert(Alert(HIGH, t("Test alarmı"), t("Hav hav! Ben {0}, nöbetteyim.", self.dog)))

    def quit(self, *_):
        self.window.close()
        self.stop.set()
        self.icon.stop()

    def run(self) -> None:
        self.window = AlertWindow(self)
        if not dog_is_named():
            self.window.cmds.put("welcome")

        def setup(icon):
            icon.visible = True
            threading.Thread(target=self.monitor, daemon=True).start()
            threading.Thread(target=self.dispatcher, daemon=True).start()
            threading.Thread(target=self.animator, daemon=True).start()
        self.icon.run(setup)


def selftest() -> None:
    """Checks that the packaged exe has all its parts (Watchdog.exe --selftest)."""
    out = []
    try:
        import tkinter
        out.append(f"tk {tkinter.TkVersion}")
        from pystray import _win32  # noqa: F401
        out.append("pystray ok")
        for n in (x for pair in SOUNDS.values() for x in pair):
            assert (ASSET_DIR / n).exists(), f"eksik: {n}"
        assert len([art.icons(b) for b in art.BREEDS]) == len(art.BREEDS)
        out.append("assets ok")
        win32evtlog.EvtQuery("System", win32evtlog.EvtQueryChannelPath | win32evtlog.EvtQueryReverseDirection, "*")
        out.append("evtlog ok")
        psutil.net_connections(kind="inet")
        out.append("psutil ok")
        assert disk.fixed_drives() and disk.WriteWatcher._read() and disk.user_folders(), "disk okunamadı"
        out.append("disk ok")
        assert guards.TaskWatcher(type("A", (), {"state": State()})()).read(), "görevler okunamadı"
        out.append("tasks ok")
        assert programs.installed_programs(), "programlar okunamadı"
        out.append("programs ok")
        out.append(f"card {card.grade(card.collect())[0]}")
        assert guards.present_devices(), "aygıtlar okunamadı"
        out.append("usb ok")
        assert analysis.inspect(os.path.expandvars(r"%SystemRoot%\explorer.exe")).signed, "imza okunamadı"
        out.append("signature ok")
        import ssl
        import win32crypt
        assert win32crypt.CryptProtectData(b"x", "t", None, None, None, 0) and ssl.create_default_context()
        out.append("crypt ok")
        out.append("OK")
    except Exception:
        out.append(traceback.format_exc())
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / "selftest.txt").write_text("\n".join(out), encoding="utf-8")


def worker_command() -> list[str]:
    return [sys.executable, "--worker"] if FROZEN else [sys.executable, str(Path(__file__).resolve()), "--worker"]


def kill_tree(pid: int) -> None:
    try:
        p = psutil.Process(pid)
        for x in p.children(recursive=True) + [p]:
            try:
                x.kill()
            except psutil.Error:
                pass
    except psutil.Error:
        pass


def supervise(command=None, pause: float = 5, hang_ticks: int = 60) -> None:
    """Runs the dog as a child process and restarts it if it crashes or hangs. "Exit" (code 0) really exits."""
    command = command or worker_command()
    crashes: deque[float] = deque(maxlen=5)
    extra: list[str] = []
    while True:
        proc = subprocess.Popen(command + extra, creationflags=CREATE_NO_WINDOW)
        last, stale = None, 0
        while True:
            try:
                code = proc.wait(timeout=pause)
                break
            except subprocess.TimeoutExpired:
                # Counts rounds instead of time, so hours spent asleep don't look like a hang.
                beat = HEARTBEAT.stat().st_mtime_ns if HEARTBEAT.exists() else None
                stale = stale + 1 if beat == last else 0
                last = beat
                if stale >= hang_ticks:
                    kill_tree(proc.pid)
        if code == 0:
            return
        now = time.monotonic()
        often = len(crashes) == crashes.maxlen and now - crashes[0] < 600
        crashes.append(now)
        time.sleep(600 if often else pause)
        extra = ["--restarted"]


def main() -> None:
    if "--selftest" in sys.argv:
        selftest()
        return
    worker = "--worker" in sys.argv
    suffix = "Test" if os.environ.get("WATCHDOG_DATA_DIR") else ""
    mutex = win32event.CreateMutex(None, False, "Local\\WatchdogTrayDog" + ("Worker" if worker else "") + suffix)
    if win32api.GetLastError() == winerror.ERROR_ALREADY_EXISTS:
        return
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        if worker:
            Watchdog().run()
        else:
            supervise()
    except Exception:
        log_error("main")
        raise
    finally:
        win32api.CloseHandle(mutex)


if __name__ == "__main__":
    main()
