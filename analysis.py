"""Inspects the program behind an alert: where it is, who signed it, and what that means."""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from common import CREATE_NO_WINDOW
from i18n import t

POWERSHELL = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"),
                          r"System32\WindowsPowerShell\v1.0\powershell.exe")
# These are signed, but the script they are given does the real work, so a signature alone earns no trust.
SCRIPT_HOSTS = {"powershell.exe", "pwsh.exe", "cmd.exe", "wscript.exe", "cscript.exe", "mshta.exe",
                "rundll32.exe", "regsvr32.exe", "python.exe", "pythonw.exe", "node.exe", "java.exe",
                "javaw.exe", "msbuild.exe", "bash.exe", "conhost.exe", "forfiles.exe", "installutil.exe",
                "msiexec.exe", "certutil.exe", "wsl.exe", "py.exe", "pyw.exe"}


def run_powershell(script: str, env: dict[str, str] | None = None, timeout: int = 25) -> str:
    script = "[Console]::OutputEncoding=[Text.Encoding]::UTF8; $ProgressPreference='SilentlyContinue'; " + script
    r = subprocess.run([POWERSHELL, "-NoProfile", "-NonInteractive", "-Command", script],
                       capture_output=True, timeout=timeout, creationflags=CREATE_NO_WINDOW,
                       stdin=subprocess.DEVNULL, env={**os.environ, **(env or {})})
    return r.stdout.decode("utf-8", "replace").strip()


def exe_from_command(cmd: str) -> str:
    """Extracts the program's full path from a command line; returns the first part if it can't be found."""
    cmd = os.path.expandvars(cmd.strip())
    if cmd.startswith("\\??\\"):
        cmd = cmd[4:]
    root = os.environ.get("SystemRoot", r"C:\Windows")
    low = cmd.lower()
    if low.startswith("\\systemroot\\"):
        cmd = root + cmd[11:]
    elif low.startswith("system32\\"):
        cmd = root + "\\" + cmd
    if cmd.startswith('"'):
        return _resolve(cmd[1:].split('"', 1)[0])
    parts = cmd.split(" ")
    for i in range(1, len(parts) + 1):  # unquoted paths with spaces
        cand = " ".join(parts[:i])
        for c in (cand, cand + ".exe"):
            if os.path.isabs(c) and os.path.isfile(c):
                return c
    first = _resolve(parts[0])
    if os.path.isabs(first) and os.path.isfile(first):
        return first
    m = re.match(r"(?i)(.+?\.(?:exe|com|bat|cmd|sys|ps1|vbs|js|lnk))(?:\s|$)", cmd)
    return _resolve(m.group(1) if m else parts[0])


def _resolve(path: str) -> str:
    if path and not os.path.isabs(path):
        import shutil
        return shutil.which(path) or path
    return path


@dataclass
class FileInfo:
    path: str
    exists: bool = False
    status: str = ""  # Valid, NotSigned, HashMismatch, ...
    signer: str = ""
    modified: float = 0.0
    digest: str = ""

    @property
    def name(self) -> str:
        return self.path.rsplit("\\", 1)[-1]

    @property
    def signed(self) -> bool:
        return self.status == "Valid" and bool(self.signer)

    @property
    def identity(self) -> str | None:
        """Identity for "I know this one": the signer if signed, otherwise the file itself."""
        if self.signed:
            return f"{self.path.lower()}|{self.signer}"
        return f"{self.path.lower()}|{self.digest}" if self.digest else None

    @property
    def user_writable(self) -> bool:
        roots = [os.environ.get(n) for n in ("ProgramFiles", "ProgramFiles(x86)", "ProgramW6432", "SystemRoot")]
        p = self.path.lower()
        safe = any(r and p.startswith(r.lower().rstrip("\\") + "\\") for r in roots)
        return not safe or "\\windows\\temp\\" in p


_cache: dict[tuple, FileInfo] = {}


def inspect(path: str) -> FileInfo:
    info = FileInfo(path or "")
    try:
        st = os.stat(path)
        if not os.path.isfile(path):
            return info
    except (OSError, ValueError, TypeError):
        return info
    key = (path.lower(), st.st_mtime_ns, st.st_size)
    if key in _cache:
        return _cache[key]
    info.exists, info.modified = True, st.st_mtime
    try:
        out = json.loads(run_powershell(
            "$s=Get-AuthenticodeSignature -LiteralPath $env:WD_FILE; $n=''; if($s.SignerCertificate){"
            "$n=$s.SignerCertificate.GetNameInfo('SimpleName',$false)}; "
            "@{s=[string]$s.Status;n=$n}|ConvertTo-Json -Compress", {"WD_FILE": path}))
        info.status, info.signer = out.get("s") or "", out.get("n") or ""
    except Exception:
        info.status = "?"
    if not info.signed:
        try:
            with open(path, "rb") as f:
                info.digest = hashlib.file_digest(f, "sha256").hexdigest()
        except OSError:
            pass
    if info.status != "?":  # don't make a temporary error permanent
        if len(_cache) > 500:
            _cache.clear()
        _cache[key] = info
    return info


def file_facts(info: FileInfo) -> list[str]:
    if not info.path:
        return [t("Program: not reported by Windows")]
    if not info.exists:
        return [t("File: {0} (missing or unreadable)", info.path)]
    if info.signed:
        sig = t("valid — {0}", info.signer)
    elif info.status == "NotSigned":
        sig = t("none")
    elif info.status == "HashMismatch":
        sig = t("BROKEN — the file was changed after it was signed")
    elif info.status == "?":
        sig = t("could not be checked")
    else:
        sig = t("could not be verified ({0})", info.status)
    return [t("File: {0}", info.path), t("Signature: {0}", sig),
            t("File date: {0:%Y-%m-%d %H:%M}", datetime.fromtimestamp(info.modified))]


def file_comment(info: FileInfo) -> str:
    if not info.path or not info.exists:
        return t("I couldn't reach the program's file, so I can't tell whether it's safe.")
    if info.status == "HashMismatch":
        return t("Take this seriously: the file was changed after it was signed. That doesn't happen with normal programs.")
    if info.name.lower() in SCRIPT_HOSTS:
        return (t("{0} is a general tool that runs other commands. The tool itself is harmless; what matters is what "
                  "it was told to run. If you don't recognize the command above, look into it.", info.name))
    if info.signed:
        return (t("Most likely normal: the program is signed by {0}. A signature shows who made it; if you don't "
                  "know that name, look into it anyway.", info.signer))
    if info.status == "?":
        return t("I couldn't check the program's signature, so I can't tell whether it's safe.")
    if info.user_writable:
        return (t("Careful: the program is unsigned and sits in a folder where any program can drop files. If you didn't just "
                  "install it, take it seriously and scan it with Defender."))
    return (t("The program is unsigned. That can be normal for small, free programs, but I couldn't confirm who made it. If "
              "you didn't install it, look into it."))
