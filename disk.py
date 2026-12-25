"""Disk nöbetçileri: toplu dosya değişikliği, alışılmadık yazma, dolan disk ve arıza belirtileri."""
from __future__ import annotations

import json
import os
import threading
import time
from collections import Counter, deque
from pathlib import Path

import psutil
import win32con
import win32file

import analysis
import pause
from common import HIGH, LOW, MEDIUM, Alert, reg_get
from guards import HKCU, TRAP_DIRS, top_writers
from i18n import t

# --------------------------------------------------------------------------
# Belgelerde toplu değişiklik
# --------------------------------------------------------------------------

ZIP, OLE = (b"PK",), (b"\xd0\xcf\x11\xe0", b"PK")
# Uzantı -> dosyanın ilk baytları (None = denetlenemez, sadece sayılır)
DOC_TYPES: dict[str, tuple | None] = {
    ".docx": OLE, ".xlsx": OLE, ".pptx": OLE, ".doc": None, ".xls": None, ".ppt": OLE, ".odt": ZIP, ".ods": ZIP,
    ".pdf": (b"%PDF",), ".jpg": (b"\xff\xd8",), ".jpeg": (b"\xff\xd8",), ".png": (b"\x89PNG",), ".gif": (b"GIF8",),
    ".zip": ZIP, ".heic": None, ".mp4": None, ".mov": None, ".txt": None, ".csv": None, ".rtf": None, ".psd": (b"8BPS",),
}
CREATED, DELETED, MODIFIED, RENAMED_FROM, RENAMED_TO = 1, 2, 3, 4, 5
CLOUD_ONLY = 0x400000 | 0x1000  # içeriği bulutta olan dosya; açmak indirmeyi başlatır


def user_folders() -> list[Path]:
    out = []
    for name in ("Personal", "Desktop", "My Pictures"):
        v = reg_get(HKCU, r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders", name)
        p = Path(os.path.expandvars(v)) if v else None
        if p and p.is_dir() and not any(p == o or o in p.parents for o in out):
            out = [o for o in out if p not in o.parents] + [p]
    return out


def looks_broken(path: str, ext: str) -> bool:
    """Dosyanın ilk baytları türüne uymuyor mu? (şifrelenen dosyalarda böyle olur)"""
    magic = DOC_TYPES.get(ext)
    if not magic:
        return False
    try:
        st = os.stat(path)
        if st.st_size < 8 or getattr(st, "st_file_attributes", 0) & CLOUD_ONLY:
            return False
        with open(path, "rb") as f:
            head = f.read(8)
        return any(head) and not head.startswith(magic)  # tümü sıfır: henüz yazılıyor
    except OSError:
        return False


class FileWatcher:
    """Belgeler, Masaüstü ve Resimler'de kısa sürede çok sayıda belgenin değişmesini yakalar."""
    name = "Belge değişiklikleri"
    setting = "watch_files"
    WINDOW = 60

    def __init__(self, app, folders: list[Path] | None = None):
        self.app = app
        self.folders = folders
        self.events: deque[tuple[float, int, str]] = deque(maxlen=50_000)
        self.threads: dict[Path, threading.Thread] = {}
        self.overflow = 0.0
        self.changed: dict[str, tuple[float, str, str]] = {}  # eski yol -> (zaman, şimdiki yol, ne oldu)
        self.created: dict[str, float] = {}
        self.renaming = ""

    def _listen(self, folder: Path) -> None:
        h = win32file.CreateFile(
            str(folder), 0x0001, win32con.FILE_SHARE_READ | win32con.FILE_SHARE_WRITE | win32con.FILE_SHARE_DELETE,
            None, win32con.OPEN_EXISTING, win32con.FILE_FLAG_BACKUP_SEMANTICS, None)
        try:
            while True:
                changes = win32file.ReadDirectoryChangesW(
                    h, 65536, True, win32con.FILE_NOTIFY_CHANGE_FILE_NAME | win32con.FILE_NOTIFY_CHANGE_LAST_WRITE)
                now = time.time()
                if not changes:
                    self.overflow = now  # Windows'un arabelleği taştı: çok fazla değişiklik oldu
                for action, rel in changes:
                    self.events.append((now, action, str(folder / rel)))
        finally:
            h.Close()

    def _run(self, folder: Path) -> None:
        try:
            self._listen(folder)
        except Exception:
            self.app.log_error(f"FileWatcher {folder}")

    def start(self) -> None:
        for f in self.folders if self.folders is not None else user_folders():
            th = self.threads.get(f)
            if (th is None or not th.is_alive()) and f.is_dir():
                self.threads[f] = threading.Thread(target=self._run, args=(f,), daemon=True)
                self.threads[f].start()

    def _absorb(self) -> None:
        while self.events:
            when, action, path = self.events.popleft()
            if any(f"\\{d}\\" in path for d in TRAP_DIRS) or path.rsplit("\\", 1)[-1].startswith("~$"):
                continue
            ext = os.path.splitext(path)[1].lower()
            if action == RENAMED_FROM:
                self.renaming = path
            elif action == RENAMED_TO:
                old, self.renaming = self.renaming, ""
                if os.path.splitext(old)[1].lower() in DOC_TYPES and old not in self.created:
                    self.changed[old] = (when, path, "renamed")
                else:
                    self.created[path] = when  # programlar güvenli kayıt için geçici dosyayı yeniden adlandırır
            elif ext in DOC_TYPES:
                if action == CREATED:
                    self.created[path] = when
                elif action == DELETED:
                    if self.created.pop(path, None) is None:
                        self.changed[path] = (when, path, "deleted")
                elif action == MODIFIED and path not in self.created:
                    self.changed[path] = (when, path, "modified")
        old = time.time() - self.WINDOW
        self.changed = {k: v for k, v in self.changed.items() if v[0] > old}
        self.created = {k: v for k, v in self.created.items() if v > old}

    def poll(self) -> None:
        self.start()
        self._absorb()
        if len(self.changed) < 5:
            return
        kinds = Counter(v[2] for v in self.changed.values())
        strange = Counter(os.path.splitext(v[1])[1].lower() for v in self.changed.values()
                          if v[2] == "renamed" and os.path.splitext(v[1])[1].lower() not in DOC_TYPES)
        sample = [(k, v[1]) for k, v in list(self.changed.items())[-60:] if v[2] != "deleted"]
        broken = [now for old, now in sample if looks_broken(now, os.path.splitext(old)[1].lower())]
        n_strange = sum(strange.values())
        if len(broken) >= 5 or n_strange >= 10:
            sev, title, key = HIGH, t("Belgelerin bozuluyor olabilir!"), "files-broken"
        elif len(self.changed) >= self.app.cfg["file_change_threshold"]:
            sev, title, key = MEDIUM, t("Kısa sürede çok belge değişti"), "files-many"
        else:
            return
        if self.app.cooling(key):
            return
        names = {"modified": t("içeriği değişen"), "renamed": t("adı değişen"), "deleted": t("silinen veya taşınan")}
        where = Counter(os.path.dirname(k) for k in self.changed).most_common(3)
        facts = [", ".join(f"{n} {names[k]}" for k, n in kinds.most_common())]
        if broken:
            facts.append(t("İçeriği türüne uymayan: {0} dosya (örnek: {1})", len(broken), os.path.basename(broken[0])))
        if strange:
            facts.append(t("Yeni uzantılar: ") + ", ".join(f"{e or t("(yok)")} ({n})" for e, n in strange.most_common(3)))
        facts += [t("Klasör: {0} ({1})", d, n) for d, n in where]
        if time.time() - self.overflow < self.WINDOW:
            facts.append(t("Değişiklikler çok hızlı olduğu için hepsini sayamadım; gerçek sayı daha fazla olabilir"))
        writers, suspects = top_writers()
        facts.append(t("Şu an diske en çok yazanlar (suçlu oldukları anlamına gelmez): {0}", writers))
        self.app.raise_alert(Alert(
            sev, title, t("Son 1 dakikada {0} belge değişti.", len(self.changed)), key=key, facts=facts, suspects=suspects,
            comment=t("Belgelerin içi veya uzantısı toplu olarak bozulmuş görünüyor. Fidye yazılımı tam olarak "
                      "böyle davranır. Dosyaları bilerek şifreleyen veya dönüştüren bir program çalıştırmadıysan "
                      "ciddiye al.") if sev == HIGH else
                    t("Dosyaların içi sağlam görünüyor ya da denetlenemedi. Toplu silme, taşıma, fotoğraf "
                      "düzenleme, yedekleme veya bulut eşitlemesi buna yol açar. O sırada böyle bir şey "
                      "yapmadıysan bak.")))


# --------------------------------------------------------------------------
# Alışılmadık yazma
# --------------------------------------------------------------------------

class WriteWatcher:
    """Daha önce çok yazmamış bir program kısa sürede çok veri yazarsa haber verir."""
    name = "Diske yazma"
    setting = "watch_disk_writes"
    every, WINDOW = 30, 300
    LEARN_SECONDS = 3 * 86400

    def __init__(self, app, reader=None):
        self.app = app
        self.reader = reader or self._read
        self.next = 0.0
        self.last: dict[tuple, int] = {}
        self.steps: deque[tuple[float, Counter]] = deque()

    @staticmethod
    def _read() -> dict[tuple, tuple[str, int]]:
        out = {}
        for p in psutil.process_iter(["create_time"]):
            if p.pid in (0, 4, os.getpid()):
                continue
            try:
                out[(p.pid, p.info["create_time"])] = (p.exe(), p.io_counters().write_bytes)
            except (psutil.Error, OSError):
                continue
        return out

    def poll(self) -> None:
        if time.monotonic() < self.next:
            return
        self.next = time.monotonic() + self.every
        now, cur, step = time.time(), self.reader(), Counter()
        for key, (exe, total) in cur.items():
            before = self.last.get(key)
            if before is None:  # yeni açılan program sıfırdan sayılır; eskiden beri çalışan için başlangıç noktası alınır
                before = 0 if self.last and now - key[1] < self.every * 2 else total
            if exe and total > before:
                step[exe] += total - before
        self.last = {k: v[1] for k, v in cur.items()}
        self.steps.append((now, step))
        while now - self.steps[0][0] > self.WINDOW:
            self.steps.popleft()
        since = self.app.state.data.get("writers_since")
        if since is None:
            since = now
            self.app.state.set("writers_since", now)
        total = sum((s for _, s in self.steps), Counter())
        for exe, n in total.items():
            known = self.app.state.data.get("known_writers", [])
            if n < self.app.cfg["heavy_write_gb"] * 1e9 or exe.lower() in known:
                continue
            self.app.state.set("known_writers", known + [exe.lower()])
            info = analysis.inspect(exe)
            live = [k for k, v in cur.items() if v[0] == exe]
            pids = [str(k[0]) for k in live][:5]
            top = sorted(live, key=lambda k: cur[k][1], reverse=True)[:1]
            self.app.raise_alert(Alert(
                LOW if now - since < self.LEARN_SECONDS else MEDIUM, t("Bir program diske çok yazıyor"),
                t("{0} son 5 dakikada yaklaşık {1:.1f} GB yazdı.", info.name, n / 1e9),
                facts=analysis.file_facts(info) + [f"PID: {', '.join(pids) or t("kapanmış")}"],
                suspects=[(*k, info.name) for k in top if pause.can_pause(k[0])],
                comment=analysis.file_comment(info) + t(" Oyun indirme, güncelleme, yedekleme ve video işleme çok "
                                                        "yazar. Sayıya programın diske gitmeyen aktarımları da "
                                                        "karışabilir. Bu programı artık tanıyorum, bir daha "
                                                        "uyarmam.")))


# --------------------------------------------------------------------------
# Boş alan ve disk sağlığı
# --------------------------------------------------------------------------

def fixed_drives() -> dict[str, tuple[int, int]]:
    out = {}
    for p in psutil.disk_partitions(all=False):
        if "fixed" in p.opts:
            try:
                u = psutil.disk_usage(p.mountpoint)
                out[p.mountpoint] = (u.free, u.total)
            except OSError:
                continue
    return out


def disk_health() -> list[dict]:
    raw = analysis.run_powershell(
        "@(Get-PhysicalDisk -ErrorAction Stop | ForEach-Object { @{name=[string]$_.FriendlyName; "
        "health=[int]$_.CimInstanceProperties['HealthStatus'].Value; "
        "status=[string]($_.OperationalStatus -join ', ')} }) | ConvertTo-Json -Compress")
    data = json.loads(raw) if raw else []
    return data if isinstance(data, list) else [data]


class DiskWatcher:
    name = "Disk durumu"
    setting = "watch_disk_health"
    every, HEALTH_EVERY = 300, 6 * 3600
    DROP = 30e9  # bir saatte bu kadar azalırsa haber ver

    def __init__(self, app, space=fixed_drives, health=disk_health):
        self.app, self.space, self.health = app, space, health
        self.next = self.next_health = 0.0
        self.history: dict[str, deque] = {}

    def poll(self) -> None:
        if time.monotonic() < self.next:
            return
        self.next = time.monotonic() + self.every
        self.check_space(time.time())
        if time.monotonic() >= self.next_health:
            self.next_health = time.monotonic() + self.HEALTH_EVERY
            self.check_health()

    def check_space(self, now: float) -> None:
        for drive, (free, total) in self.space().items():
            h = self.history.setdefault(drive, deque())
            h.append((now, free))
            while now - h[0][0] > 3600:
                h.popleft()
            peak = max(f for _, f in h)
            facts = [t("Sürücü: {0}", drive), t("Boş alan: {0:.1f} GB / {1:.0f} GB", free / 1e9, total / 1e9)]
            if peak - free >= self.DROP:
                h.clear()
                h.append((now, free))
                writers, suspects = top_writers()
                self.app.raise_alert(Alert(
                    MEDIUM, t("Disk hızla doldu"), t("{0} sürücüsünde son 1 saatte {1:.0f} GB azaldı.", drive, (peak - free) / 1e9),
                    facts=facts + [t("Şu an en çok yazanlar: {0}", writers)], suspects=suspects,
                    comment=t("Büyük bir oyun, video veya güncelleme indirdiysen normal. İndirmediysen yeri neyin "
                              "doldurduğunu bul.")))
            if free / total * 100 < self.app.cfg["disk_low_percent"]:
                warned = self.app.state.data.get("low_disk", {})
                if now - warned.get(drive, 0) > 7 * 86400:
                    self.app.state.set("low_disk", {**warned, drive: now})
                    self.app.raise_alert(Alert(
                        MEDIUM, t("Disk dolmak üzere"), t("{0} sürücüsünde {1:.1f} GB boş yer kaldı.", drive, free / 1e9), facts=facts,
                        comment=t("Bu bir saldırı işareti değil. Ama disk dolarsa Windows yavaşlar ve "
                                  "güncellemeler kurulamaz.")))

    def check_health(self) -> None:
        disks = self.health()
        bad = [d for d in disks if d["health"] in (1, 2)]  # 1 = uyarı, 2 = sağlıksız; bilinmeyen sayılmaz
        self.app.state.set("disk_health", "sorunlu" if bad else "sağlıklı" if disks and all(
            d["health"] == 0 for d in disks) else "bilinmiyor")
        warned = self.app.state.data.get("bad_disks", {})
        for d in bad:
            if time.time() - warned.get(d["name"], 0) > 86400:
                warned = {**warned, d["name"]: time.time()}
                self.app.state.set("bad_disks", warned)
                self.app.raise_alert(Alert(
                    HIGH, t("Disk arızası belirtisi"), t("Windows '{0}' diskinin sağlıklı olmadığını bildiriyor.", d['name']),
                    facts=[t("Disk: {0}", d['name']), t("Durum: {0}", d['status'])], comment=t(FAILURE_COMMENT)))


FAILURE_COMMENT = ("Bu bir saldırı değil, donanım sorunu olabilir. Disk aniden bozulabilir; önce önemli dosyalarını "
                   "başka bir yere kopyala.")


def disk_event_handlers() -> dict:
    """Windows'un Sistem günlüğüne yazdığı disk hataları. Aynı numarayı başka kaynaklar da kullanır."""
    def handler(provider: str, sev: int, what: str):
        def h(ev):
            if not ev["provider"].lower().endswith(provider):
                return None
            d = ev["data"]
            dev = d.get("DriveName") or d.get("DeviceName") or d.get("Data") or t("bildirilmedi")
            return Alert(sev, t("Disk arızası belirtisi"), t(what), key=f"disk-event-{provider}-{ev['id']}",
                         facts=[t("Aygıt: {0}", dev), t("Kayıt: {0} {1}", ev['provider'], ev['id'])], comment=t(FAILURE_COMMENT))
        return h
    return {7: handler("disk", HIGH, "Diskte bozuk bir alan bulundu."),
            52: handler("disk", HIGH, "Disk yakında bozulabileceğini bildirdi."),
            55: handler("ntfs", MEDIUM, "Bir sürücünün dosya sisteminde bozulma bulundu.")}
