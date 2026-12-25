"""Köpüğün ek nöbetçileri: zamanlanmış görevler, fidye yazılımı tuzağı, USB ve ev ağı."""
from __future__ import annotations

import ctypes
import hashlib
import ipaddress
import os
import re
import socket
import struct
import threading
import time
import winreg
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from ctypes import wintypes
from pathlib import Path

import psutil

import analysis
import pause
from common import HIGH, LOW, MEDIUM, Alert, reg_get

HKCU, HKLM = winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE


# --------------------------------------------------------------------------
# Zamanlanmış görevler
# --------------------------------------------------------------------------

def normalize(text: str) -> str:
    """Sürüm numarası, GUID ve SID gibi her güncellemede değişen parçaları siler."""
    text = re.sub(r"\{?[0-9a-fA-F]{8}(-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}\}?", "#", text)
    text = re.sub(r"S-1-[\d-]+", "#", text)
    return re.sub(r"\d+(\.\d+)*", "#", text).lower()


def task_actions(xml: str) -> list[str]:
    root = ET.fromstring(re.sub(r"^\s*<\?xml[^>]*\?>", "", xml))
    out = []
    for el in root.iter():
        tag = el.tag.split("}")[-1]
        if tag == "Exec":
            v = {c.tag.split("}")[-1]: (c.text or "").strip() for c in el}
            cmd = v.get("Command", "")
            if " " in cmd and not cmd.startswith('"'):
                cmd = f'"{cmd}"'
            out.append(f"{cmd} {v.get('Arguments', '')}".strip())
        elif tag == "ComHandler":
            cid = next((c.text for c in el if c.tag.endswith("ClassId")), "?")
            out.append(f"COM:{cid}")
    return out


def task_meta(xml: str) -> dict[str, str]:
    root = ET.fromstring(re.sub(r"^\s*<\?xml[^>]*\?>", "", xml))
    out, trig = {}, []
    names = {"LogonTrigger": "oturum açılınca", "BootTrigger": "bilgisayar açılınca", "TimeTrigger": "belirli saatte",
             "CalendarTrigger": "düzenli aralıklarla", "RegistrationTrigger": "kaydedilir kaydedilmez",
             "IdleTrigger": "bilgisayar boştayken", "EventTrigger": "bir olay olunca",
             "SessionStateChangeTrigger": "kilit açılınca/kapanınca"}
    for el in root.iter():
        tag = el.tag.split("}")[-1]
        if tag in names:
            trig.append(names[tag])
        elif tag in ("Author", "RunLevel", "UserId") and el.text:
            out.setdefault(tag, el.text.strip())
    out["Triggers"] = ", ".join(dict.fromkeys(trig)) or "elle veya başka bir program tarafından"
    return out


class TaskWatcher:
    """Yeni eklenen veya komutu değişen zamanlanmış görevleri bildirir."""
    name = "Zamanlanmış görevler"
    setting = "watch_scheduled_tasks"
    every = 60

    def __init__(self, app):
        self.app = app
        self.next = 0.0
        self.known: dict | None = app.state.data.get("known_tasks")

    def read(self) -> dict[str, str]:
        import pythoncom
        import win32com.client
        # COM bu iş parçacığında açık kalır: nesneler bırakılmadan kapatmak çökmeye yol açabilir.
        pythoncom.CoInitializeEx(pythoncom.COINIT_MULTITHREADED)
        svc = win32com.client.Dispatch("Schedule.Service")
        svc.Connect()
        tasks: dict[str, str] = {}
        folders = [svc.GetFolder("\\")]
        while folders:
            folder = folders.pop()
            try:
                folders += list(folder.GetFolders(0))
                for t in folder.GetTasks(1):  # 1 = gizli görevler de
                    try:
                        tasks[t.Path] = t.Xml
                    except Exception:
                        continue  # bu görevi okuma iznimiz yok
            except Exception:
                continue  # bu klasörü okuma iznimiz yok
        return tasks

    def poll(self) -> None:
        if time.monotonic() < self.next:
            return
        self.next = time.monotonic() + self.every
        self.check(self.read())

    def check(self, tasks: dict[str, str]) -> None:
        learning = self.known is None
        known = {} if learning else self.known
        changed = learning
        for path, xml in tasks.items():
            try:
                actions = task_actions(xml)
            except ET.ParseError:
                continue
            key, sig = normalize(path), normalize(" ; ".join(actions))
            seen = known.setdefault(key, [])
            if sig in seen:
                continue
            is_new = not seen
            seen.append(sig)
            changed = True
            if not learning:
                self.app.raise_alert(self.describe(path, actions, task_meta(xml), is_new))
        self.known = known
        if changed:
            self.app.state.set("known_tasks", known)

    def describe(self, path: str, actions: list[str], meta: dict, is_new: bool) -> Alert:
        cmds = [a for a in actions if not a.startswith("COM:")]
        infos = [analysis.inspect(analysis.exe_from_command(c)) for c in cmds]
        facts = [f"Görev: {path}"] + [f"Komut: {a[:400]}" for a in actions[:5]]
        for i in infos[:3]:
            facts += analysis.file_facts(i)
        facts.append(f"Ne zaman çalışır: {meta['Triggers']}")
        if meta.get("RunLevel") == "HighestAvailable":
            facts.append("Yetki: yönetici")
        if meta.get("Author"):
            facts.append(f"Yazar (görevin kendi beyanı): {meta['Author'][:120]}")
        # Windows'un kendi güncellemeleri çok görev ekler; sadece günlüğe yaz.
        sysroot = os.environ.get("SystemRoot", r"C:\Windows").lower() + "\\system32\\"
        windows_own = path.lower().startswith("\\microsoft\\windows\\") and bool(cmds) and all(
            i.signed and i.signer.startswith("Microsoft") and i.path.lower().startswith(sysroot)
            and i.name.lower() not in analysis.SCRIPT_HOSTS for i in infos)
        if infos:
            worst = next((i for i in infos if i.name.lower() in analysis.SCRIPT_HOSTS or not i.signed), infos[0])
            comment = analysis.file_comment(worst)
        else:
            comment = "Görev bir program yerine bir Windows bileşeni (COM) çalıştırıyor; ne yaptığını buradan göremiyorum."
        ident = "+".join(i.identity or "?" for i in infos)
        return Alert(LOW if windows_own else MEDIUM,
                     "Yeni zamanlanmış görev" if is_new else "Zamanlanmış görev değiştirildi",
                     path.rsplit("\\", 1)[-1], facts=facts, comment=comment,
                     trust_key=f"task:{normalize(path)}|{normalize(' ; '.join(actions))}|{ident}"
                     if infos and "?" not in ident else None,
                     trust_label=f"Görev: {path}")


# --------------------------------------------------------------------------
# Fidye yazılımı tuzağı
# --------------------------------------------------------------------------

TRAP_DIR = "_Köpük tuzağı - SİLMEYİN"
TRAP_NOTE = ("Bu klasördeki dosyalar Köpük (Watchdog) için tuzaktır.\r\n\r\n"
             "Fidye yazılımları belgeleri şifreler. Bu dosyalardan biri değişir veya silinirse Köpük havlar.\r\n"
             "İçlerinde önemli bir şey yok. Lütfen değiştirmeyin ve silmeyin.\r\n"
             "Kapatmak için: simgeye sağ tık > Ayarlar > Nöbetçiler > Fidye yazılımı tuzağı.\r\n")
TRAP_FILES = {"OKU BENİ.txt": TRAP_NOTE, "A_butce.csv": "Ay;Tutar\r\nOcak;1200\r\nŞubat;1350\r\nMart;1100\r\n" * 20,
              "M_fotograf_listesi.txt": "deniz.jpg\r\ndogum_gunu.jpg\r\ntatil.jpg\r\n" * 40,
              "Z_notlar.txt": "Alınacaklar: süt, ekmek, köpek maması\r\n" * 40}


def documents_dir() -> Path | None:
    v = reg_get(HKCU, r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders", "Personal")
    p = Path(os.path.expandvars(v)) if v else Path.home() / "Documents"
    return p if p.is_dir() else None


def top_writers(seconds: float = 1.0) -> tuple[str, list[tuple]]:
    """Şu an en çok yazan üç program: (gösterilecek metin, duraklatılabilecek adaylar)"""
    def snap():
        out = {}
        for p in psutil.process_iter(["name", "create_time"]):
            try:
                out[(p.pid, p.info["create_time"], p.info["name"])] = p.io_counters().write_bytes
            except (psutil.Error, OSError):
                pass
        return out
    a = snap()
    time.sleep(seconds)
    b = snap()
    d = sorted(((n - a.get(k, 0), k) for k, n in b.items() if k[0] != os.getpid()), reverse=True)[:3]
    d = [(delta, k) for delta, k in d if delta > 100_000]
    text = ", ".join(f"{k[2]} (PID {k[0]}, {delta / 1e6:.1f} MB/sn)" for delta, k in d)
    return text or "belirgin bir program yok", [k for _, k in d if pause.can_pause(k[0])]


class RansomTrap:
    """Belgeler klasörüne tuzak dosyaları koyar; içerikleri değişirse alarm verir."""
    name = "Fidye yazılımı tuzağı"

    def __init__(self, app, parent: Path | None = None):
        self.app = app
        self.parent = parent
        self.stats: dict[str, tuple] = {}

    @staticmethod
    def _hash(p: Path) -> str:
        return hashlib.sha256(p.read_bytes()).hexdigest()

    def arm(self) -> None:
        parent = self.parent or documents_dir()
        if parent is None:
            return
        d = parent / TRAP_DIR
        d.mkdir(exist_ok=True)
        files = {}
        for name, text in TRAP_FILES.items():
            p = d / name
            try:
                with p.open("xb") as f:  # var olan dosyanın üstüne asla yazma
                    f.write(text.encode("utf-8-sig"))
            except FileExistsError:
                pass
            files[name] = self._hash(p)
        self.stats = {}
        self.app.state.set("trap", {"dir": str(d), "files": files})

    def disarm(self, trap: dict) -> None:
        """Tuzağı kaldırır; yalnızca içeriği hâlâ bizim yazdığımız gibi olan dosyaları siler."""
        self.app.state.set("trap", None)
        d = Path(trap["dir"])
        for name, digest in trap["files"].items():
            text = TRAP_FILES.get(name, "")
            try:
                if self._hash(d / name) == digest and (
                        name == "OKU BENİ.txt" or (d / name).read_bytes() == text.encode("utf-8-sig")):
                    (d / name).unlink()
            except OSError:
                pass
        try:
            d.rmdir()  # içinde başka dosya varsa silinmez
        except OSError:
            pass

    def poll(self) -> None:
        trap = self.app.state.data.get("trap")
        if not self.app.cfg["ransomware_trap"]:
            if trap:
                self.disarm(trap)
            return
        if trap is None:
            if not self.app.trap_alarm:  # alarmdan sonra uyarı görülene kadar yeniden kurma
                self.arm()
            return
        d = Path(trap["dir"])
        if not d.parent.is_dir():  # Belgeler klasörü taşınmış veya bağlı değil
            return
        bad = []
        for name, digest in trap["files"].items():
            p = d / name
            try:
                st = p.stat()
                sig = (st.st_mtime_ns, st.st_size)
                if self.stats.get(name) == sig:
                    continue
                if self._hash(p) != digest:
                    bad.append(f"{name}: içeriği değişti")
                else:
                    self.stats[name] = sig
            except FileNotFoundError:
                bad.append(f"{name}: silindi veya adı değişti")
            except OSError:
                continue  # başka bir program o an okuyor olabilir (yedekleme, antivirüs)
        if not bad:
            return
        writers, suspects = top_writers()
        facts = [f"Klasör: {d}"] + bad
        try:
            extra = [x.name for x in d.iterdir() if x.name not in trap["files"]][:5]
            if extra:
                facts.append("Klasördeki yeni dosyalar: " + ", ".join(extra))
        except OSError:
            pass
        facts.append("Şu an diske en çok yazanlar (suçlu oldukları anlamına gelmez): "
                     + writers)
        self.app.trap_alarm = True
        self.app.state.set("trap", None)
        self.app.raise_alert(Alert(
            HIGH, "Fidye yazılımı tuzağına dokunuldu!", f"{len(bad)} tuzak dosyası değişti veya silindi.", facts=facts,
            suspects=suspects,
            comment="Bu dosyalara normalde kimse dokunmaz. Sen veya evden biri klasörü sildiyse ya da taşıdıysa sorun "
                    "yok. Değilse bir program şu anda belgelerini şifreliyor olabilir."))


# --------------------------------------------------------------------------
# USB
# --------------------------------------------------------------------------

CLASS_KEYBOARD = "{4d36e96b-e325-11ce-bfc1-08002be10318}"
CLASS_NET = "{4d36e972-e325-11ce-bfc1-08002be10318}"
CLASS_WPD = "{eec5ad98-8080-425f-922a-dabf3de3f69a}"


def present_devices() -> list[str]:
    """Şu an takılı aygıtların kimlikleri (cfgmgr32; hızlıdır)."""
    cm = ctypes.windll.cfgmgr32
    out: list[str] = []
    for enum in ("USB", "USBSTOR", "HID", "SCSI"):
        for _ in range(3):  # liste iki çağrı arasında büyürse yeniden dene
            n = wintypes.ULONG()
            flags = 0x1 | 0x100  # ENUMERATOR | PRESENT
            if cm.CM_Get_Device_ID_List_SizeW(ctypes.byref(n), enum, flags):
                break
            buf = ctypes.create_unicode_buffer(n.value)
            rc = cm.CM_Get_Device_ID_ListW(enum, buf, n.value, flags)
            if rc == 0:
                out += [x for x in buf[:].split("\0") if x]
                break
    return out


def usb_device(dev_id: str) -> tuple[str, str, str] | None:
    """(tanıma anahtarı, tür, ad) — ilgilenmediğimiz aygıtlar için None."""
    up = dev_id.upper()
    root = "SYSTEM\\CurrentControlSet\\Enum\\" + dev_id
    cls = str(reg_get(HKLM, root, "ClassGUID") or "").lower()
    name = reg_get(HKLM, root, "FriendlyName") or reg_get(HKLM, root, "DeviceDesc") or dev_id
    name = str(name).split(";")[-1]
    vid = re.search(r"VID_[0-9A-F]{4}&PID_[0-9A-F]{4}", up)
    if up.startswith("USBSTOR\\") or (up.startswith("USB\\") and str(
            reg_get(HKLM, root, "Service") or "").lower() == "uaspstor"):
        return f"usb-disk:{up}", "USB bellek veya disk", name
    if up.startswith("HID\\VID_") and cls == CLASS_KEYBOARD and vid:
        return f"usb-klavye:{vid.group()}", "USB klavye", name
    if up.startswith("USB\\") and cls == CLASS_NET:
        return f"usb-ag:{up}", "USB ağ bağdaştırıcısı", name
    if up.startswith("USB\\") and cls == CLASS_WPD:
        return f"usb-tasinabilir:{up}", "Telefon, kamera veya taşınabilir aygıt", name
    return None


USB_COMMENTS = {
    "USB klavye": "Yeni bir klavye taktıysan normal. Klavye takmadıysan ciddiye al: bazı zararlı USB aygıtları kendini "
                  "klavye gibi tanıtıp senin yerine komut yazar. Oyun fareleri ve kablosuz alıcılar da klavye görünebilir.",
    "USB bellek veya disk": "Kendin taktıysan sorun yok. Bulduğun veya tanımadığın bir belleği açma.",
    "USB ağ bağdaştırıcısı": "İnternet trafiğin bu aygıttan geçebilir. Kendin takmadıysan çıkar.",
}


class UsbWatcher:
    name = "USB aygıtları"
    setting = "watch_usb"
    GONE_AFTER = 3  # uykudan dönüşte bir an kaybolan aygıtlar yeniden uyarmasın

    def __init__(self, app, reader=None):
        self.app = app
        self.reader = reader or self._read
        self.present: dict[str, int] = {}
        self.first = True

    @staticmethod
    def _read() -> dict[str, tuple[str, str]]:
        out = {}
        for i in present_devices():
            d = usb_device(i)
            if d:
                out[d[0]] = (d[1], d[2])
        return out

    def poll(self) -> None:
        now = self.reader()
        seen = self.app.state.data.get("usb_seen")
        learning = seen is None
        seen = set(seen or [])
        for key, (kind, name) in now.items():
            fresh = key not in self.present
            self.present[key] = 0
            if learning:
                self.app.trust(key, f"{kind}: {name}", save=False)
            elif fresh and (not self.first or key not in seen):
                self.app.raise_alert(Alert(
                    MEDIUM, f"USB takıldı: {kind}", name,
                    facts=[f"Aygıt: {name}", f"Tür: {kind}", f"Kimlik: {key.split(':', 1)[1]}",
                           "Daha önce " + ("takılmıştı" if key in seen else "hiç takılmamıştı")],
                    comment=USB_COMMENTS.get(kind, "Kendin taktıysan sorun yok."),
                    trust_key=key, trust_label=f"{kind}: {name}"))
        for key in [k for k in self.present if k not in now]:
            self.present[key] += 1
            if self.present[key] >= self.GONE_AFTER:
                del self.present[key]
        if learning or not set(now) <= seen:
            self.app.state.set("usb_seen", sorted(seen | set(now)))
        self.first = False


# --------------------------------------------------------------------------
# Ev ağı
# --------------------------------------------------------------------------

def _ip_dword(ip: str) -> int:
    return struct.unpack("<I", socket.inet_aton(ip))[0]


def send_arp(ip: str) -> str | None:
    """Yerel ağdaki bir adresin MAC adresini sorar (yalnızca kendi ağında çalışır)."""
    mac = (ctypes.c_ubyte * 8)()
    n = wintypes.ULONG(8)
    if ctypes.windll.iphlpapi.SendARP(wintypes.DWORD(_ip_dword(ip)), wintypes.DWORD(0), mac, ctypes.byref(n)) or n.value != 6:
        return None
    m = "-".join(f"{b:02X}" for b in mac[:6])
    return None if m in ("00-00-00-00-00-00", "FF-FF-FF-FF-FF-FF") else m


def current_network() -> tuple[str, ipaddress.IPv4Network, str] | None:
    """(ağ geçidi adresi, ağ, kendi adresimiz)"""
    row = (wintypes.DWORD * 14)()
    if ctypes.windll.iphlpapi.GetBestRoute(wintypes.DWORD(_ip_dword("1.1.1.1")), wintypes.DWORD(0), row):
        return None
    gw = socket.inet_ntoa(struct.pack("<I", row[3]))
    for addrs in psutil.net_if_addrs().values():
        for a in addrs:
            if a.family == socket.AF_INET and a.netmask:
                net = ipaddress.ip_network(f"{a.address}/{a.netmask}", strict=False)
                if ipaddress.ip_address(gw) in net and a.address != gw and net.prefixlen < 31:
                    return gw, net, a.address
    return None


class LanWatcher:
    """Kullanıcının 'evim' dediği ağa yeni katılan cihazları bildirir. Diğer ağlarda hiçbir şey sormaz."""
    name = "Ev ağı"
    every = 300
    LEARN_SECONDS = 86400

    def __init__(self, app):
        self.app = app
        self.next = 0.0
        self.busy = threading.Lock()

    def current_gateway(self) -> str | None:
        n = current_network()
        return send_arp(n[0]) if n else None

    def is_home(self) -> bool:
        return bool(self.app.state.data.get("home_net"))

    def set_home(self) -> bool:
        gw = self.current_gateway()
        if not gw:
            return False
        self.app.state.set("home_net", {"gateway": gw, "since": time.time(), "devices": {}})
        self.next = 0.0
        return True

    def clear_home(self) -> None:
        self.app.state.set("home_net", None)

    def poll(self) -> None:
        if not self.is_home() or time.monotonic() < self.next or self.busy.locked():
            return
        self.next = time.monotonic() + self.every
        threading.Thread(target=self._scan, daemon=True).start()

    def _scan(self) -> None:
        with self.busy:
            try:
                net = current_network()
                home = self.app.state.data.get("home_net")
                if not net or not home or send_arp(net[0]) != home["gateway"]:
                    return
                gw, network, me = net
                if network.prefixlen < 24:  # büyük ağlarda sadece kendi mahallemiz
                    network = ipaddress.ip_network(f"{me}/24", strict=False)
                hosts = [str(h) for h in network.hosts() if str(h) != me]
                with ThreadPoolExecutor(32) as ex:
                    found = {m: ip for ip, m in zip(hosts, ex.map(send_arp, hosts)) if m}
                self.compare(found)
            except Exception:
                self.app.log_error("LanWatcher")

    def compare(self, found: dict[str, str]) -> None:
        home = self.app.state.data.get("home_net")
        if not home:
            return
        learning = time.time() - home["since"] < self.LEARN_SECONDS
        devices, changed = dict(home["devices"]), False
        for mac, ip in found.items():
            if mac in devices:
                continue
            try:
                host = socket.gethostbyaddr(ip)[0]
            except OSError:
                host = ""
            devices[mac] = host or ip
            changed = True
            private = bool(int(mac[:2], 16) & 2)
            self.app.raise_alert(Alert(
                LOW if learning else MEDIUM, "Ev ağına yeni cihaz katıldı", f"{host or 'Adı bilinmiyor'} ({ip})",
                facts=[f"Cihaz adı: {host or 'bildirmedi'}", f"IP: {ip}", f"MAC: {mac}"
                       + (" (rastgele üretilmiş gizlilik adresi)" if private else "")],
                comment=("Büyük olasılıkla bir telefon veya tablet: bunlar gizlilik için adres değiştirir, bu yüzden "
                         "tanıdığın bir cihaz da yeni görünebilir. " if private else "")
                + "Az önce evde yeni bir cihaz bağlandıysa odur. Kimsenin haberi yoksa Wi-Fi şifreni değiştir."))
        if changed and self.app.state.data.get("home_net"):
            self.app.state.set("home_net", {**home, "devices": devices})
