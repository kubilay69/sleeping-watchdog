"""Pauses a suspicious program at the user's request and resumes it where it left off."""
from __future__ import annotations

import ctypes
import os
from ctypes import wintypes

import psutil

from i18n import t

# Freezing these would lock up Windows itself or leave the user unable to use the PC.
PROTECTED = {"system", "registry", "smss.exe", "csrss.exe", "wininit.exe", "winlogon.exe", "services.exe", "lsass.exe",
             "lsaiso.exe", "svchost.exe", "dwm.exe", "explorer.exe", "fontdrvhost.exe", "sihost.exe", "ctfmon.exe",
             "audiodg.exe", "logonui.exe", "taskmgr.exe", "msmpeng.exe", "memcompression", "conhost.exe",
             "trustedinstaller.exe", "tiworker.exe", "vmmem", "vmmemwsl"}
QUERY_LIMITED = 0x1000

_k32 = ctypes.WinDLL("kernel32")
_k32.OpenProcess.restype = wintypes.HANDLE
_k32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
_k32.IsProcessCritical.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.BOOL)]
_k32.CloseHandle.argtypes = [wintypes.HANDLE]


class PauseError(Exception):
    """An error that can be shown to the user."""


def _critical(pid: int) -> bool:
    h = _k32.OpenProcess(QUERY_LIMITED, False, pid)
    if not h:
        return True  # leave processes alone if they can't be queried
    try:
        flag = wintypes.BOOL()
        return not _k32.IsProcessCritical(h, ctypes.byref(flag)) or bool(flag.value)
    finally:
        _k32.CloseHandle(h)


def _own_family() -> set[int]:
    me = psutil.Process()
    try:
        return {me.pid, *(p.pid for p in me.parents()), *(p.pid for p in me.children(recursive=True))}
    except psutil.Error:
        return {me.pid, os.getppid()}


def can_pause(pid: int) -> bool:
    if pid <= 4 or pid in _own_family():
        return False
    try:
        p = psutil.Process(pid)
        name, exe = p.name().lower(), ""
        try:
            exe = p.exe().lower()
        except psutil.Error:
            pass
    except psutil.Error:
        return False
    # Names are protected only for the real files in the Windows folder; an "svchost.exe" anywhere else is fake.
    root = os.environ.get("SystemRoot", r"C:\Windows").lower() + "\\"
    if name in PROTECTED and (not exe or not os.path.isabs(exe) or exe.startswith(root) or name == "msmpeng.exe"):
        return False
    return not _critical(pid)


def _same(pid: int, created: float) -> psutil.Process:
    try:
        p = psutil.Process(pid)
        if abs(p.create_time() - created) < 1:
            return p
    except psutil.Error:
        pass
    raise PauseError(t("Bu program artık çalışmıyor."))


def pause(pid: int, created: float) -> list[list]:
    """Freezes the program and its child processes; returns a list of [pid, start time, name]."""
    p = _same(pid, created)
    if not can_pause(pid):
        raise PauseError(t("Bu, Windows'un veya bekçi köpeğinin ihtiyaç duyduğu bir program; duraklatırsam "
                           "bilgisayar kilitlenebilir."))
    done = []
    try:
        p.suspend()  # parent first, so it can't start new children
        done.append([p.pid, p.create_time(), p.name()])
    except psutil.Error:
        raise PauseError(t("Windows bu programı duraklatmama izin vermedi.")) from None
    try:
        children = p.children(recursive=True)
    except psutil.Error:
        children = []
    for c in children:
        try:
            if can_pause(c.pid):
                c.suspend()
                done.append([c.pid, c.create_time(), c.name()])
        except psutil.Error:
            continue
    return done


def resume(items: list[list]) -> list[list]:
    """Resumes frozen processes; returns the ones still running that couldn't be resumed."""
    left = []
    for pid, created, name in reversed(items):  # children first
        try:
            p = _same(pid, created)
        except PauseError:
            continue
        try:
            p.resume()
        except psutil.NoSuchProcess:
            continue
        except psutil.Error:
            left.append([pid, created, name])
    return left[::-1]
