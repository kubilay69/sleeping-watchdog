"""Watches newly installed programs and Defender's exclusion list. Changes nothing."""
from __future__ import annotations

import os
import re
import time
import winreg

import analysis
from common import HIGH, LOW, Alert
from i18n import t

HKCU, HKLM = winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE
READ = winreg.KEY_READ | winreg.KEY_WOW64_64KEY
UNINSTALL = [
    (HKLM, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall", "HKLM"),
    (HKLM, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall", "HKLM32"),
    (HKCU, r"Software\Microsoft\Windows\CurrentVersion\Uninstall", "HKCU"),
]
EXCLUSION_ROOTS = [r"SOFTWARE\Microsoft\Windows Defender\Exclusions",
                   r"SOFTWARE\Policies\Microsoft\Windows Defender\Exclusions"]
EXCLUSION_KINDS = {"Paths": "Folder or file", "Extensions": "File extension", "Processes": "Running program"}


def base_name(name: str) -> str:
    """'Git 2.51.0 (x64)' and 'Git 2.52.0 (x64)' are the same program."""
    s = re.sub(r"\(.*?\)|\b(x64|x86|64-bit|32-bit|version|s\u00fcr\u00fcm|update)\b|\bv?\d+([.\-_]\d+)*\b", " ", name.lower())
    return " ".join(re.sub(r"[^\w+#&]+", " ", s).split()) or name.lower()


def installed_programs() -> dict[str, dict]:
    """Desktop programs listed under "Installed apps" (without Microsoft Store apps)."""
    out = {}
    for hive, path, label in UNINSTALL:
        try:
            root = winreg.OpenKey(hive, path, 0, READ)
        except FileNotFoundError:
            continue
        with root:
            for i in range(winreg.QueryInfoKey(root)[0]):
                try:
                    sub = winreg.EnumKey(root, i)
                    with winreg.OpenKey(root, sub, 0, READ) as k:
                        def get(name, k=k):
                            try:
                                return winreg.QueryValueEx(k, name)[0]
                            except OSError:
                                return None
                        name = str(get("DisplayName") or "").strip()
                        if not name or get("SystemComponent") == 1 or get("ParentKeyName") or get("ReleaseType"):
                            continue
                        out[f"{label}\\{sub}"] = {
                            "name": name, "version": str(get("DisplayVersion") or ""), "publisher": str(get("Publisher") or ""),
                            "folder": str(get("InstallLocation") or "").strip('" '), "icon": str(get("DisplayIcon") or "")}
                except OSError:
                    continue  # uninstalled while we were reading
    return out


class ProgramWatcher:
    name = "New programs"
    setting = "watch_programs"

    def __init__(self, app, read=installed_programs):
        self.app, self.read = app, read
        self.next = 0.0
        self.pending: set[str] = set()

    def poll(self) -> None:
        if time.time() < self.next:
            return
        self.next = time.time() + 20
        cur = self.read()
        known = self.app.state.data.get("programs")
        names = {base_name(p["name"]) for p in cur.values()}
        if known is None:  # first run: learn what is installed
            self.app.state.set("programs", sorted(names))
            return
        new = {base_name(p["name"]): p for p in cur.values() if base_name(p["name"]) not in known}
        ready = [n for n in new if n in self.pending]  # wait one round for the installer to finish registering
        self.pending = set(new)
        for n in ready[:3]:
            self.app.raise_alert(self.describe(new[n]))
        if len(ready) > 3:
            self.app.raise_alert(Alert(LOW, t("New program installed"), t("{0} more programs were installed at the "
                                                                          "same time.", len(ready) - 3),
                                       facts=[new[n]["name"] for n in ready[3:20]], quiet=True,
                                       comment=t("Large packages install many parts together. If you didn't just install "
                                                 "anything, check Settings > Apps.")))
        keep = sorted((set(known) & names) | set(ready))
        if keep != known:
            self.app.state.set("programs", keep)

    @staticmethod
    def describe(p: dict) -> Alert:
        facts = [t("Publisher (as claimed by the program): {0}", p["publisher"] or t("not reported"))]
        if p["version"]:
            facts.append(t("Version: {0}", p["version"]))
        if p["folder"]:
            facts.append(t("Folder: {0}", p["folder"]))
        exe = os.path.expandvars(re.sub(r",\s*-?\d+$", "", p["icon"]).strip('" '))
        comment = t("If you just installed it, all is well. If not, it may have come along with another program; you can remove "
                    "it in Settings > Apps.")
        if exe.lower().endswith(".exe") and os.path.isfile(exe):
            info = analysis.inspect(exe)
            facts += analysis.file_facts(info)
            comment = f"{analysis.file_comment(info)} {comment}"
        return Alert(LOW, t("New program installed"), p["name"], facts=facts, comment=comment, quiet=True)


def defender_exclusions() -> dict[str, str] | None:
    """{'Paths|C:\\x': 'Paths'}; None without read permission (Windows shows this only to administrators)."""
    out = {}
    for root in EXCLUSION_ROOTS:
        for kind in EXCLUSION_KINDS:
            try:
                with winreg.OpenKey(HKLM, rf"{root}\{kind}", 0, READ) as k:
                    for i in range(winreg.QueryInfoKey(k)[1]):
                        out[f"{kind}|{winreg.EnumValue(k, i)[0]}"] = kind
            except FileNotFoundError:
                continue
            except PermissionError:
                return None
    return out


def risky_exclusion(key: str) -> bool:
    """Is the exclusion broad enough for malware to settle in easily?"""
    kind, value = key.split("|", 1)
    if kind == "Extensions":
        return value.lower().strip("*.") in {"exe", "dll", "scr", "bat", "cmd", "ps1", "js", "vbs", "msi", "com", ""}
    if kind != "Paths":
        return False
    path = os.path.expandvars(value).lower().rstrip("\\*")
    home = os.path.expanduser("~").lower()
    broad = {home, os.path.dirname(home), rf"{home}\downloads", rf"{home}\desktop", rf"{home}\appdata", rf"{home}\appdata\local",
             rf"{home}\appdata\roaming", rf"{home}\appdata\local\temp"}
    broad |= {os.environ.get(v, "").lower() for v in ("TEMP", "SystemRoot", "ProgramData", "ProgramFiles", "PUBLIC")} - {""}
    return len(path) <= 2 or path in broad


class ExclusionWatcher:
    name = "Defender exclusions"
    setting = "watch_defender_exclusions"

    def __init__(self, app, read=defender_exclusions):
        self.app, self.read = app, read

    def poll(self) -> None:
        cur = self.read()
        if cur is None:  # not an administrator; the report card shows it as "couldn't check"
            return
        known = self.app.state.data.get("defender_exclusions")
        if known is not None:
            for key in cur.keys() - set(known):
                kind, value = key.split("|", 1)
                comment = t("Defender no longer scans this. Some games and developer tools ask for this to run faster, but "
                            "malware does the same to hide.")
                if risky_exclusion(key):
                    comment += " " + t("This exclusion is very broad: a malicious file could easily end up here.")
                self.app.raise_alert(Alert(HIGH, t("Defender exclusion added"), value, key=f"exclusion:{key}",
                                           facts=[t("Type: {0}", t(EXCLUSION_KINDS[kind]))], comment=comment,
                                           trust_key=f"exclusion:{key.lower()}", trust_label=t("Defender exclusion: {0}", value)))
        if known is None or set(known) != set(cur):
            self.app.state.set("defender_exclusions", sorted(cur))
