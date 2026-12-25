"""Phone notifications: sends HIGH alerts through the user's own Telegram bot. Off until set up."""
from __future__ import annotations

import base64
import json
import queue
import re
import secrets
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

import win32crypt

from i18n import t

TOKEN_RE = re.compile(r"\d{5,20}:[A-Za-z0-9_-]{30,60}")


class PhoneError(Exception):
    """An error that can be shown to the user (never contains the bot token)."""


def call(token: str, method: str, params: dict | None = None, timeout: int = 15) -> dict:
    req = urllib.request.Request(f"https://api.telegram.org/bot{token}/{method}",
                                 json.dumps(params or {}).encode(), {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r)["result"]
    except urllib.error.HTTPError as e:
        code = e.code
        raise PhoneError(t("The bot token was rejected.") if code in (401, 404) else t("Telegram returned an error "
                                                                                       "({0}).", code)) from None
    except Exception:
        raise PhoneError(t("Couldn't reach Telegram. Check your internet connection.")) from None


class Phone:
    def __init__(self, file: Path, pc_name: str, dog: str, on_error, api=call):
        self.file, self.pc, self.dog, self.on_error, self.api = file, pc_name, dog, on_error, api
        self.cfg: dict | None = None
        self.q: queue.Queue[str] = queue.Queue(maxsize=50)
        try:
            raw = json.loads(file.read_text(encoding="utf-8"))
            token = win32crypt.CryptUnprotectData(base64.b64decode(raw["token"]), None, None, None, 0)[1].decode()
            self.cfg = {"token": token, "chat": raw["chat"], "who": raw["who"]}
        except FileNotFoundError:
            pass
        except Exception:
            on_error("telegram-load")
        threading.Thread(target=self._sender, daemon=True).start()

    @property
    def on(self) -> bool:
        return self.cfg is not None

    def pair(self, token: str, show_code, cancelled, wait: int = 300) -> str:
        """Verifies the bot and links to the chat that sends the code; returns that person's name."""
        token = token.strip()
        if not TOKEN_RE.fullmatch(token):
            raise PhoneError(t("That doesn't look like a bot token. Paste the whole line BotFather gave you."))
        bot = self.api(token, "getMe")["username"]
        code = f"{secrets.randbelow(10**6):06d}"
        show_code(bot, code)
        end, offset = time.monotonic() + wait, 0
        while time.monotonic() < end and not cancelled():
            for u in self.api(token, "getUpdates", {"offset": offset, "timeout": 5}):
                offset = u["update_id"] + 1
                m = u.get("message") or {}
                if m.get("chat", {}).get("type") == "private" and code in (m.get("text") or ""):
                    who = m["chat"].get("first_name") or m["chat"].get("username") or "?"
                    self._save({"token": token, "chat": m["chat"]["id"], "who": who})
                    self.api(token, "getUpdates", {"offset": offset})
                    self.send(t("🐕 {0} is connected. HIGH alerts from {1} will arrive here.", self.dog(), self.pc))
                    return who
            time.sleep(0.2)
        raise PhoneError(t("No code arrived. You can try again."))

    def _save(self, cfg: dict) -> None:
        blob = win32crypt.CryptProtectData(cfg["token"].encode(), "Watchdog", None, None, None, 0)
        self.file.write_text(json.dumps({"token": base64.b64encode(blob).decode(), "chat": cfg["chat"],
                                         "who": cfg["who"]}), encoding="utf-8")
        self.cfg = cfg

    def disconnect(self) -> None:
        self.cfg = None
        self.file.unlink(missing_ok=True)

    def send(self, text: str) -> None:
        if self.on:
            try:
                self.q.put_nowait(text[:3500])
            except queue.Full:
                pass

    def send_alert(self, a) -> None:
        self.send(t("🐶 {0} barked — {1}\n{2:%Y-%m-%d %H:%M}\n\n{3}\n{4}", self.dog(), self.pc, a.when, a.title, a.detail)
                  + (t("\n\nIn short: {0}", a.comment) if a.comment else ""))

    def _sender(self) -> None:
        while True:
            text = self.q.get()
            for delay in (5, 30, 120, 600, 0):  # without internet, keeps trying for about 12 minutes
                cfg = self.cfg
                if not cfg:
                    break
                try:
                    self.api(cfg["token"], "sendMessage", {"chat_id": cfg["chat"], "text": text})
                    break
                except PhoneError:
                    if not delay:
                        self.on_error("telegram-send")
                    time.sleep(delay)
