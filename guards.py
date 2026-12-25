"""More watchers: scheduled tasks, ransomware trap, USB and home network."""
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
import i18n
import pause
from common import HIGH, LOW, MEDIUM, Alert, reg_get
from i18n import t

HKCU, HKLM = winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE


# --------------------------------------------------------------------------
# Scheduled tasks
# --------------------------------------------------------------------------

def normalize(text: str) -> str:
    """Removes parts that change with every update, such as version numbers, GUIDs and SIDs."""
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
    names = {"LogonTrigger": t("at sign-in"), "BootTrigger": t("at startup"), "TimeTrigger": t("at a set time"),
             "CalendarTrigger": t("on a schedule"), "RegistrationTrigger": t("as soon as it is registered"),
             "IdleTrigger": t("when the PC is idle"), "EventTrigger": t("when an event occurs"),
             "SessionStateChangeTrigger": t("on lock/unlock")}
    for el in root.iter():
        tag = el.tag.split("}")[-1]
        if tag in names:
            trig.append(names[tag])
        elif tag in ("Author", "RunLevel", "UserId") and el.text:
            out.setdefault(tag, el.text.strip())
    out["Triggers"] = ", ".join(dict.fromkeys(trig)) or t("manually or by another program")
    return out


class TaskWatcher:
    """Reports scheduled tasks that are new or whose command changed."""
    name = "Scheduled tasks"
    setting = "watch_scheduled_tasks"
    every = 60

    def __init__(self, app):
        self.app = app
        self.next = 0.0
        self.known: dict | None = app.state.data.get("known_tasks")

    def read(self) -> dict[str, str]:
        import pythoncom
        import win32com.client
        # COM stays open on this thread: closing it before the objects are released can crash.
        pythoncom.CoInitializeEx(pythoncom.COINIT_MULTITHREADED)
        svc = win32com.client.Dispatch("Schedule.Service")
        svc.Connect()
        tasks: dict[str, str] = {}
        folders = [svc.GetFolder("\\")]
        while folders:
            folder = folders.pop()
            try:
                folders += list(folder.GetFolders(0))
                for task in folder.GetTasks(1):  # 1 = include hidden tasks
                    try:
                        tasks[task.Path] = task.Xml
                    except Exception:
                        continue  # no permission to read this task
            except Exception:
                continue  # no permission to read this folder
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
        facts = [t("Task: {0}", path)] + [t("Command: {0}", a[:400]) for a in actions[:5]]
        for i in infos[:3]:
            facts += analysis.file_facts(i)
        facts.append(t("Runs: {0}", meta['Triggers']))
        if meta.get("RunLevel") == "HighestAvailable":
            facts.append(t("Rights: administrator"))
        if meta.get("Author"):
            facts.append(t("Author (as claimed by the task): {0}", meta['Author'][:120]))
        # Windows' own updates add many tasks; only log them.
        sysroot = os.environ.get("SystemRoot", r"C:\Windows").lower() + "\\system32\\"
        windows_own = path.lower().startswith("\\microsoft\\windows\\") and bool(cmds) and all(
            i.signed and i.signer.startswith("Microsoft") and i.path.lower().startswith(sysroot)
            and i.name.lower() not in analysis.SCRIPT_HOSTS for i in infos)
        if infos:
            worst = next((i for i in infos if i.name.lower() in analysis.SCRIPT_HOSTS or not i.signed), infos[0])
            comment = analysis.file_comment(worst)
        else:
            comment = t("The task runs a Windows component (COM) instead of a program; I can't see from here what it does.")
        ident = "+".join(i.identity or "?" for i in infos)
        return Alert(LOW if windows_own else MEDIUM,
                     t("New scheduled task") if is_new else t("Scheduled task changed"),
                     path.rsplit("\\", 1)[-1], facts=facts, comment=comment,
                     trust_key=f"task:{normalize(path)}|{normalize(' ; '.join(actions))}|{ident}"
                     if infos and "?" not in ident else None,
                     trust_label=t("Task: {0}", path))


# --------------------------------------------------------------------------
# Ransomware trap
# --------------------------------------------------------------------------

# By language: (folder name, files)
TRAPS = {
    "tr": ("_Bekçi köpeği tuzağı - SİLMEYİN", {
        "OKU BENİ.txt": "Bu klasördeki dosyalar bekçi köpeğinin (Sleeping Watchdog) tuzağıdır.\r\n\r\n"
                        "Fidye yazılımları belgeleri şifreler. Bu dosyalardan biri değişir veya silinirse köpek havlar.\r\n"
                        "İçlerinde önemli bir şey yok. Lütfen değiştirmeyin ve silmeyin.\r\n"
                        "Kapatmak için: simgeye sağ tık > Ayarlar > Nöbetçiler > Fidye yazılımı tuzağı.\r\n",
        "A_butce.csv": "Ay;Tutar\r\nOcak;1200\r\nŞubat;1350\r\nMart;1100\r\n" * 20,
        "M_fotograf_listesi.txt": "deniz.jpg\r\ndogum_gunu.jpg\r\ntatil.jpg\r\n" * 40,
        "Z_notlar.txt": "Alınacaklar: süt, ekmek, köpek maması\r\n" * 40}),
    "en": ("_Watchdog trap - DO NOT DELETE", {
        "READ ME.txt": "The files in this folder are decoys set by Sleeping Watchdog.\r\n\r\n"
                       "Ransomware encrypts documents. If one of these files changes or disappears, the dog barks.\r\n"
                       "There is nothing important in them. Please don't change or delete them.\r\n"
                       "To turn this off: right-click the icon > Settings > Watchers > Ransomware trap.\r\n",
        "A_budget.csv": "Month;Amount\r\nJanuary;1200\r\nFebruary;1350\r\nMarch;1100\r\n" * 20,
        "M_photo_list.txt": "beach.jpg\r\nbirthday.jpg\r\nholiday.jpg\r\n" * 40,
        "Z_notes.txt": "Shopping: milk, bread, dog food\r\n" * 40}),
}
TRAP_DIRS = tuple(d for d, _ in TRAPS.values())
TRAP_DIR = TRAP_DIRS[0]
TRAP_TEXTS = {name: text for _, files in TRAPS.values() for name, text in files.items()}


def documents_dir() -> Path | None:
    v = reg_get(HKCU, r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders", "Personal")
    p = Path(os.path.expandvars(v)) if v else Path.home() / "Documents"
    return p if p.is_dir() else None


def top_writers(seconds: float = 1.0) -> tuple[str, list[tuple]]:
    """The three programs writing most right now: (text to show, candidates that can be paused)"""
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
    text = ", ".join(t("{0} (PID {1}, {2:.1f} MB/s)", k[2], k[0], delta / 1e6) for delta, k in d)
    return text or t("no obvious program"), [k for _, k in d if pause.can_pause(k[0])]


def folder_access_blocks() -> bool:
    """Is Defender's Controlled folder access on? It stops programs it doesn't know from writing to Documents."""
    for root in (r"SOFTWARE\Policies\Microsoft\Windows Defender", r"SOFTWARE\Microsoft\Windows Defender"):
        v = reg_get(HKLM, root + r"\Windows Defender Exploit Guard\Controlled Folder Access", "EnableControlledFolderAccess")
        if v is not None:  # a policy overrides the user's setting
            return str(v) == "1"
    return False


class TrapBlocked(Exception):
    """Windows doesn't let us write the decoy files."""


class RansomTrap:
    """Puts decoy files in Documents and raises the alarm if their content changes."""
    name = "Ransomware trap"

    def __init__(self, app, parent: Path | None = None):
        self.app = app
        self.parent = parent
        self.stats: dict[str, tuple] = {}
        self.retry = 0.0  # while blocked: when to try again

    @staticmethod
    def _hash(p: Path) -> str:
        return hashlib.sha256(p.read_bytes()).hexdigest()

    def arm(self) -> None:
        parent = self.parent or documents_dir()
        if parent is None:
            return
        folder, contents = TRAPS[i18n.language()]
        d = parent / folder
        d.mkdir(exist_ok=True)
        files = {}
        for name, text in contents.items():
            p = d / name
            try:
                with p.open("xb") as f:  # never overwrite an existing file
                    f.write(text.encode("utf-8-sig"))
            except FileExistsError:
                pass
            files[name] = self._hash(p)
        self.stats = {}
        self.app.state.set("trap", {"dir": str(d), "files": files})

    def try_arm(self) -> None:
        if time.monotonic() >= self.retry:
            try:
                self.arm()
                self.retry = 0.0
                if self.app.state.data.get("trap_blocked"):
                    self.app.state.set("trap_blocked", False)
                return
            except OSError:
                if not folder_access_blocks():
                    raise
            self.retry = time.monotonic() + 600  # every attempt makes Windows log and show a block
            if not self.app.state.data.get("trap_blocked"):  # explain it once, not at every start
                self.app.state.set("trap_blocked", True)
                self.app.raise_alert(Alert(
                    LOW, t("Windows is blocking the ransomware trap"),
                    t("Controlled folder access doesn't let {0} put decoy files in Documents.", self.app.dog),
                    facts=[t("Program to allow: {0}", psutil.Process().exe())], quiet=True,
                    advice=t("To use the trap, open Windows Security > Virus & threat protection > Manage ransomware protection > "
                             "Allow an app through Controlled folder access, and add the program above. If you don't want the "
                             "trap, turn it off in Settings > Watchers."),
                    comment=t("This isn't an attack. Controlled folder access is Windows' own ransomware protection and it keeps "
                              "working; only my decoy files are missing. I'll try again every 10 minutes.")))
        raise TrapBlocked(t("blocked by Controlled folder access"))

    def disarm(self, trap: dict) -> None:
        """Removes the trap; deletes only files that still have exactly the content we wrote."""
        self.app.state.set("trap", None)
        d = Path(trap["dir"])
        for name, digest in trap["files"].items():
            text = TRAP_TEXTS.get(name, "")
            try:
                if self._hash(d / name) == digest and (d / name).read_bytes() == text.encode("utf-8-sig"):
                    (d / name).unlink()
            except OSError:
                pass
        try:
            d.rmdir()  # not deleted if it contains other files
        except OSError:
            pass

    def poll(self) -> None:
        trap = self.app.state.data.get("trap")
        if not self.app.cfg["ransomware_trap"]:
            if trap:
                self.disarm(trap)
            self.retry = 0.0
            return
        if trap is None:
            if not self.app.trap_alarm:  # after an alarm, don't set it again until the alert has been seen
                self.try_arm()
            return
        d = Path(trap["dir"])
        if not d.parent.is_dir():  # the Documents folder was moved or isn't connected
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
                    bad.append(t("{0}: content changed", name))
                else:
                    self.stats[name] = sig
            except FileNotFoundError:
                bad.append(t("{0}: deleted or renamed", name))
            except OSError:
                continue  # another program may be reading it right now (backup, antivirus)
        if not bad:
            return
        writers, suspects = top_writers()
        facts = [t("Folder: {0}", d)] + bad
        try:
            extra = [x.name for x in d.iterdir() if x.name not in trap["files"]][:5]
            if extra:
                facts.append(t("New files in the folder: ") + ", ".join(extra))
        except OSError:
            pass
        facts.append(t("Writing most to disk right now (doesn't mean they're guilty): ")
                     + writers)
        self.app.trap_alarm = True
        self.app.state.set("trap", None)
        self.app.raise_alert(Alert(
            HIGH, t("Something touched the ransomware trap!"), t("{0} decoy file(s) changed or deleted.", len(bad)), facts=facts,
            suspects=suspects,
            comment=t("Nobody normally touches these files. If you or someone at home deleted or moved the folder, all is "
                      "well. If not, a program may be encrypting your documents right now.")))


# --------------------------------------------------------------------------
# USB
# --------------------------------------------------------------------------

CLASS_KEYBOARD = "{4d36e96b-e325-11ce-bfc1-08002be10318}"
CLASS_NET = "{4d36e972-e325-11ce-bfc1-08002be10318}"
CLASS_WPD = "{eec5ad98-8080-425f-922a-dabf3de3f69a}"


def present_devices() -> list[str]:
    """IDs of the devices plugged in right now (cfgmgr32; fast)."""
    cm = ctypes.windll.cfgmgr32
    out: list[str] = []
    for enum in ("USB", "USBSTOR", "HID", "SCSI"):
        for _ in range(3):  # retry if the list grows between the two calls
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
    """(trust key, type, name), or None for devices we don't care about."""
    # The usb-... prefixes are saved in state.json as trust keys, so they keep their original names.
    up = dev_id.upper()
    root = "SYSTEM\\CurrentControlSet\\Enum\\" + dev_id
    cls = str(reg_get(HKLM, root, "ClassGUID") or "").lower()
    name = reg_get(HKLM, root, "FriendlyName") or reg_get(HKLM, root, "DeviceDesc") or dev_id
    name = str(name).split(";")[-1]
    vid = re.search(r"VID_[0-9A-F]{4}&PID_[0-9A-F]{4}", up)
    if up.startswith("USBSTOR\\") or (up.startswith("USB\\") and str(
            reg_get(HKLM, root, "Service") or "").lower() == "uaspstor"):
        return f"usb-disk:{up}", "USB stick or drive", name
    if up.startswith("HID\\VID_") and cls == CLASS_KEYBOARD and vid:
        return f"usb-klavye:{vid.group()}", "USB keyboard", name
    if up.startswith("USB\\") and cls == CLASS_NET:
        return f"usb-ag:{up}", "USB network adapter", name
    if up.startswith("USB\\") and cls == CLASS_WPD:
        return f"usb-tasinabilir:{up}", "Phone, camera or portable device", name
    return None


USB_COMMENTS = {
    "USB keyboard": "Normal if you plugged in a new keyboard. If you didn't, take it seriously: some malicious USB devices pose "
                    "as a keyboard and type commands for you. Gaming mice and wireless receivers can also show up as keyboards.",
    "USB stick or drive": "All is well if you plugged it in. Never open a stick you found or don't recognize.",
    "USB network adapter": "Your internet traffic may pass through this device. If you didn't plug it in, remove it.",
}


class UsbWatcher:
    name = "USB devices"
    setting = "watch_usb"
    GONE_AFTER = 3  # devices that vanish briefly on wake-up shouldn't alert again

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
                self.app.trust(key, f"{t(kind)}: {name}", save=False)
            elif fresh and (not self.first or key not in seen):
                self.app.raise_alert(Alert(
                    MEDIUM, t("USB plugged in: {0}", t(kind)), name,
                    facts=[t("Device: {0}", name), t("Type: {0}", t(kind)), t("ID: {0}", key.split(':', 1)[1]),
                           t("Seen before: ") + (t("yes") if key in seen else t("never"))],
                    comment=t(USB_COMMENTS.get(kind, t("All is well if you plugged it in."))),
                    trust_key=key, trust_label=f"{t(kind)}: {name}"))
        for key in [k for k in self.present if k not in now]:
            self.present[key] += 1
            if self.present[key] >= self.GONE_AFTER:
                del self.present[key]
        if learning or not set(now) <= seen:
            self.app.state.set("usb_seen", sorted(seen | set(now)))
        self.first = False


# --------------------------------------------------------------------------
# Home network
# --------------------------------------------------------------------------

def _ip_dword(ip: str) -> int:
    return struct.unpack("<I", socket.inet_aton(ip))[0]


def send_arp(ip: str) -> str | None:
    """Asks for the MAC address of a local address (works only on your own network)."""
    mac = (ctypes.c_ubyte * 8)()
    n = wintypes.ULONG(8)
    if ctypes.windll.iphlpapi.SendARP(wintypes.DWORD(_ip_dword(ip)), wintypes.DWORD(0), mac, ctypes.byref(n)) or n.value != 6:
        return None
    m = "-".join(f"{b:02X}" for b in mac[:6])
    return None if m in ("00-00-00-00-00-00", "FF-FF-FF-FF-FF-FF") else m


def current_network() -> tuple[str, ipaddress.IPv4Network, str] | None:
    """(gateway address, network, our own address)"""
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
    """Reports new devices on the network the user marked as home. Sends nothing on other networks."""
    name = "Home network"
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
                if network.prefixlen < 24:  # on large networks, only our own neighbourhood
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
                LOW if learning else MEDIUM, t("New device on your home network"), f"{host or t("Unknown name")} ({ip})",
                facts=[t("Device name: {0}", host or t("not reported")), f"IP: {ip}", f"MAC: {mac}"
                       + (t(" (randomized privacy address)") if private else "")],
                comment=(t("Most likely a phone or tablet: they change addresses for privacy, so a device you know "
                           "can look new. ") if private else "")
                + t("If someone at home just connected a new device, that's it. If nobody knows about it, change your Wi-Fi "
                    "password.")))
        if changed and self.app.state.data.get("home_net"):
            self.app.state.set("home_net", {**home, "devices": devices})
