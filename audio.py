"""Makes the bark heard even when the PC is muted or very quiet, then restores the volume."""
from __future__ import annotations

import ctypes
import threading
import winsound
from ctypes import wintypes

ole32 = ctypes.OleDLL("ole32")
_lock = threading.Lock()


def _guid(s: str):
    b = (ctypes.c_byte * 16)()
    ole32.CLSIDFromString(s, b)
    return b


def _method(obj, index: int, *types):
    vtbl = ctypes.cast(obj, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p)))[0]
    fn = ctypes.WINFUNCTYPE(ctypes.HRESULT, ctypes.c_void_p, *types)(vtbl[index])
    return lambda *a: fn(obj, *a)


def _release(obj) -> None:
    if obj:
        vtbl = ctypes.cast(obj, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p)))[0]
        ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)(vtbl[2])(obj)


class Volume:
    """Master volume of the default speaker (Windows Core Audio)."""

    def __enter__(self) -> "Volume":
        self.v = ctypes.c_void_p()
        ctypes.WinDLL("ole32").CoInitializeEx(None, 0)
        enum, dev = ctypes.c_void_p(), ctypes.c_void_p()
        try:
            ole32.CoCreateInstance(_guid("{BCDE0395-E52F-467C-8E3D-C4579291692E}"), None, 1,
                                   _guid("{A95664D2-9614-4F35-A746-DE8DB63617E6}"), ctypes.byref(enum))
            _method(enum, 4, ctypes.c_int, ctypes.c_int, ctypes.c_void_p)(0, 0, ctypes.addressof(dev))
            _method(dev, 3, ctypes.c_void_p, wintypes.DWORD, ctypes.c_void_p, ctypes.c_void_p)(
                ctypes.addressof(_guid("{5CDF2C82-841E-4546-9722-0CF74078229A}")), 1, None, ctypes.addressof(self.v))
        except BaseException:
            ctypes.WinDLL("ole32").CoUninitialize()
            raise
        finally:
            _release(dev)
            _release(enum)
        return self

    def __exit__(self, *_) -> None:
        _release(self.v)
        ctypes.WinDLL("ole32").CoUninitialize()

    def get(self) -> tuple[float, bool]:
        level, mute = ctypes.c_float(), wintypes.BOOL()
        _method(self.v, 9, ctypes.c_void_p)(ctypes.addressof(level))
        _method(self.v, 15, ctypes.c_void_p)(ctypes.addressof(mute))
        return level.value, bool(mute.value)

    def set_level(self, level: float) -> None:
        _method(self.v, 7, ctypes.c_float, ctypes.c_void_p)(level, None)

    def set_mute(self, mute: bool) -> None:
        _method(self.v, 14, wintypes.BOOL, ctypes.c_void_p)(mute, None)


def play_loud(path: str, minimum: float, on_error, volume=Volume, play=winsound.PlaySound) -> None:
    """Raises the volume to at least `minimum`, plays the sound, then restores the old level."""
    def work():
        with _lock:
            try:
                with volume() as v:
                    level, mute = v.get()
                    raised = level < minimum
                    try:
                        if raised:
                            v.set_level(minimum)
                        if mute:
                            v.set_mute(False)
                        play(path, winsound.SND_FILENAME)
                    finally:
                        now, now_mute = v.get()
                        # If the user changed the volume during the bark, leave their setting alone
                        if raised and abs(now - minimum) < 0.02:
                            v.set_level(level)
                        if mute and not now_mute:
                            v.set_mute(True)
            except Exception:
                on_error("audio")
                try:
                    play(path, winsound.SND_FILENAME)
                except Exception:
                    on_error("bark")
    threading.Thread(target=work, daemon=True).start()
