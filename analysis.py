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
        return [t("Program: Windows bildirmedi")]
    if not info.exists:
        return [t("Dosya: {0} (bulunamadı veya okunamıyor)", info.path)]
    if info.signed:
        sig = t("geçerli — {0}", info.signer)
    elif info.status == "NotSigned":
        sig = t("yok")
    elif info.status == "HashMismatch":
        sig = t("BOZUK — dosya imzalandıktan sonra değiştirilmiş")
    elif info.status == "?":
        sig = t("kontrol edilemedi")
    else:
        sig = t("doğrulanamadı ({0})", info.status)
    return [t("Dosya: {0}", info.path), t("İmza: {0}", sig),
            t("Dosya tarihi: {0:%d.%m.%Y %H:%M}", datetime.fromtimestamp(info.modified))]


def file_comment(info: FileInfo) -> str:
    if not info.path or not info.exists:
        return t("Programın dosyasına ulaşamadım, bu yüzden güvenli olup olmadığını söyleyemem.")
    if info.status == "HashMismatch":
        return t("Ciddiye al: bu dosya imzalandıktan sonra değiştirilmiş. Normal programlarda bu olmaz.")
    if info.name.lower() in SCRIPT_HOSTS:
        return (t("{0} başka komutları çalıştıran genel bir araç. Kendisi zararsız olsa da asıl önemli olan ona ne "
                  "çalıştırttıkları; yukarıdaki komutu tanımıyorsan araştır.", info.name))
    if info.signed:
        return (t("Büyük olasılıkla normal: program {0} tarafından imzalanmış. İmza, programı kimin yaptığını "
                  "gösterir; bu adı tanımıyorsan yine de araştır.", info.signer))
    if info.status == "?":
        return t("Programın imzasını kontrol edemedim, bu yüzden güvenli olup olmadığını söyleyemem.")
    if info.user_writable:
        return (t("Dikkat: program imzasız ve herhangi bir programın dosya bırakabileceği bir klasörde. Az önce "
                  "sen kurmadıysan ciddiye al ve Defender ile tarat."))
    return (t("Program imzasız. Küçük ve ücretsiz programlarda bu normal olabilir, ama kimin yaptığını "
              "doğrulayamadım. Sen kurmadıysan araştır."))
