"""Settings window and validation."""
from __future__ import annotations

import ipaddress

import art
from art import BREEDS
from i18n import LANGUAGES, t

# (key, type, label, help) — type: bool, a (min, max) number range, "text" or "list"
TABS = [
    ("Sound", [
        ("bark", bool, "Bark at alerts", ""),
        ("force_sound", bool, "Bark at HIGH alerts even when the PC is muted",
         "Unmutes briefly, then puts your volume back. Doesn't do this at night."),
        ("force_sound_min_volume", (10, 100), "Minimum volume for that bark (%)", ""),
        ("night_mode", bool, "Quiet at night", "At night MEDIUM alerts are silent and HIGH alerts bark softly."),
        ("night_start", (0, 23), "Night starts (hour)", ""),
        ("night_end", (0, 23), "Night ends (hour)", ""),
    ]),
    ("Watchers", [
        ("watch_scheduled_tasks", bool, "Watch for new scheduled tasks", ""),
        ("watch_usb", bool, "Watch for new USB devices", ""),
        ("watch_programs", bool, "Tell me about newly installed programs", "A quiet notification, no alarm."),
        ("watch_defender_exclusions", bool, "Watch Defender exclusions",
         "Sounds the alarm if something is added that Defender won't scan."),
        ("ransomware_trap", bool, "Ransomware trap",
         "Puts decoy files in Documents. Turning it off removes the decoys that haven't changed."),
    ]),
    ("Disk", [
        ("watch_files", bool, "Watch for bulk document changes",
         "Watches Documents, Desktop and Pictures. Never changes your files."),
        ("file_change_threshold", (10, 5000), "Warn when this many documents change in 1 minute",
         "If documents look scrambled, I don't wait for this number."),
        ("watch_disk_writes", bool, "Watch for unusually heavy writing", "Learns your programs for the first 3 days and only logs."),
        ("heavy_write_gb", (1, 500), "Warn when a program writes this many GB in 5 minutes", ""),
        ("watch_disk_health", bool, "Watch free space and disk health", ""),
        ("disk_low_percent", (1, 50), "Warn when free space drops below (%)", ""),
    ]),
    ("Alerts", [
        ("open_window_on_high_alert", bool, "Open the window automatically for HIGH alerts", ""),
        ("weekly_report", bool, "Show a weekly report", ""),
        ("local_failed_logon_threshold", (2, 50), "Warn after this many wrong passwords (in 10 minutes)", ""),
        ("alert_cooldown_minutes", (1, 1440), "Don't repeat the same alert for (minutes)", ""),
        ("ignore_remote_ips", "list", "IP addresses to ignore",
         "Separate with commas. Only list your own devices: I won't bark at logins from these."),
        ("ignore_listener_processes", "list", "Programs allowed to open ports", "Separate with commas, e.g. spotify.exe"),
    ]),
    ("Appearance", [
        ("language", LANGUAGES, "Language", ""),
        ("breed", {k: v["name"] for k, v in BREEDS.items()}, "Pet and breed", ""),
        ("dog_name", "text", "Dog's name", ""),
        ("animate", bool, "Gentle sleeping animation", ""),
    ]),
]
FIELDS = {f[0]: f for _, fields in TABS for f in fields}
PERCENT = {"force_sound_min_volume"}


def to_form(key: str, value):
    """Converts a stored setting to what the form shows."""
    kind = FIELDS[key][1]
    if kind is bool:
        return bool(value)
    if isinstance(kind, dict):
        return str(t(kind.get(value, next(iter(kind.values())))))
    if kind == "list":
        return ", ".join(map(str, value))
    if key in PERCENT:
        return str(round(float(value) * 100))
    return str(value)


def validate(form: dict) -> tuple[dict, list[str]]:
    """Returns the form as (clean settings, errors)."""
    clean, errors = {}, []
    for key, value in form.items():
        _, kind, label, _ = FIELDS[key]
        label = t(label)
        if kind is bool:
            clean[key] = bool(value)
        elif isinstance(kind, dict):  # label or code
            clean[key] = next((c for c, name in kind.items() if value in (c, name, t(name))), next(iter(kind)))
        elif kind == "text":
            text = " ".join(str(value).split())
            if 1 <= len(text) <= 20:
                clean[key] = text
            else:
                errors.append(t("{0}: must be 1 to 20 characters.", label))
        elif kind == "list":
            items = list(dict.fromkeys(x.strip() for x in str(value).split(",") if x.strip()))
            if key == "ignore_remote_ips":
                for x in items:
                    try:
                        ipaddress.ip_address(x)
                    except ValueError:
                        errors.append(t("{0}: '{1}' is not a valid IP address.", label, x))
            clean[key] = items
        else:
            low, high = kind
            try:
                n = int(str(value).strip())
                if not low <= n <= high:
                    raise ValueError
                clean[key] = n / 100 if key in PERCENT else n
            except ValueError:
                errors.append(t("{0}: must be a number from {1} to {2}.", label, low, high))
    if clean.get("night_mode") and "night_start" in clean and clean["night_start"] == clean.get("night_end"):
        errors.append(t("Night can't start and end at the same hour."))
    return clean, errors


class SettingsWindow:
    def __init__(self, parent):
        """parent: AlertWindow"""
        import tkinter as tk
        from tkinter import ttk
        self.parent, self.app = parent, parent.app
        self.win = w = parent._dialog(t("Settings"))
        w.resizable(False, False)
        self.vars: dict = {}
        font, small = ("Segoe UI", 10), ("Segoe UI", 9)
        book = ttk.Notebook(w)
        book.pack(fill="both", expand=True, padx=12, pady=(12, 4))
        for title, fields in TABS:
            tab = tk.Frame(book, padx=14, pady=10)
            book.add(tab, text=f"  {t(title)}  ")
            tab.columnconfigure(0, weight=1)
            row = 0
            for key, kind, label, hint in fields:
                label, hint = t(label), t(hint)
                value = to_form(key, self.app.cfg[key])
                if kind is bool:
                    var = tk.BooleanVar(w, value)
                    tk.Checkbutton(tab, text=label, variable=var, font=font, anchor="w").grid(
                        row=row, column=0, columnspan=2, sticky="w", pady=(4, 0))
                else:
                    var = tk.StringVar(w, value)
                    tk.Label(tab, text=label, font=font, anchor="w").grid(row=row, column=0, sticky="w", padx=4, pady=(6, 0))
                    if isinstance(kind, dict):
                        ttk.Combobox(tab, textvariable=var, values=[str(t(x)) for x in kind.values()], state="readonly", width=30,
                                     font=font).grid(row=row, column=1, sticky="e", pady=(6, 0))
                    elif isinstance(kind, tuple):
                        tk.Spinbox(tab, from_=kind[0], to=kind[1], textvariable=var, width=6, font=font).grid(
                            row=row, column=1, sticky="e", pady=(6, 0))
                    else:
                        tk.Entry(tab, textvariable=var, width=30, font=font).grid(row=row, column=1, sticky="e", pady=(6, 0))
                self.vars[key] = var
                row += 1
                if hint:
                    tk.Label(tab, text=hint, font=small, fg="#666666", justify="left", wraplength=520).grid(
                        row=row, column=0, columnspan=2, sticky="w", padx=26 if kind is bool else 4)
                    row += 1
            if title == "Sound":
                tk.Button(tab, text=t("Try the bark"), font=small, command=self.app.test_alarm).grid(
                    row=row, column=0, sticky="w", pady=(12, 0))
            elif title == "Watchers":
                self.home = tk.Label(tab, font=font, anchor="w")
                self.home.grid(row=row, column=0, sticky="w", padx=4, pady=(12, 0))
                self.home_btn = tk.Button(tab, font=small, command=self.app.toggle_home)
                self.home_btn.grid(row=row, column=1, sticky="e", pady=(12, 0))
            elif title == "Alerts":
                self.phone = tk.Label(tab, font=font, anchor="w")
                self.phone.grid(row=row, column=0, sticky="w", padx=4, pady=(12, 0))
                bar = tk.Frame(tab)
                bar.grid(row=row, column=1, sticky="e", pady=(12, 0))
                tk.Button(bar, text=t("Phone…"), font=small, command=parent._phone_window).pack(side="left", padx=4)
                tk.Button(bar, text=t("Known things…"), font=small, command=parent._trusted_window).pack(side="left")
            elif title == "Appearance":
                self.preview = tk.Label(tab)
                self.preview.grid(row=row, column=0, columnspan=2, pady=(14, 0))
                self.vars["breed"].trace_add("write", lambda *_: self._show_pet())
                self._show_pet()
        self.msg = tk.Label(w, font=font, justify="left", wraplength=560, anchor="w")
        self.msg.pack(fill="x", padx=14)
        bar = tk.Frame(w, pady=10)
        bar.pack(fill="x", padx=12)
        tk.Button(bar, text=t("  Save  "), font=("Segoe UI", 10, "bold"), command=self.save).pack(side="right")
        tk.Button(bar, text=t("Close"), font=font, command=w.destroy).pack(side="right", padx=8)
        self._refresh()

    def _show_pet(self) -> None:
        breed = validate({"breed": self.vars["breed"].get()})[0]["breed"]
        self.photo = self.parent.pet_photo(self.win, breed, 110)
        self.preview.config(image=self.photo)

    def _refresh(self) -> None:
        if not self.win.winfo_exists():
            return
        home = self.app.lan.is_home()
        self.home.config(text=t("Home network: ") + (t("watching for new devices") if home else t("not watched")))
        self.home_btn.config(text=t("Stop watching") if home else t("This is my home, watch it"))
        ph = self.app.phone
        self.phone.config(text=t("Phone notifications: ") + (t("on ({0})", ph.cfg['who']) if ph.on else t("off")))
        self.win.after(1000, self._refresh)

    def save(self) -> bool:
        clean, errors = validate({k: v.get() for k, v in self.vars.items()})
        look = self.app.cfg["language"], art.kind(self.app.cfg["breed"])
        if not errors:
            try:
                self.app.apply_settings(clean)
            except OSError as e:
                errors.append(t("Settings could not be saved: {0}", e.strerror))
        if errors:
            self.msg.config(text="\n".join(errors), fg="#d93025")
            return False
        if (self.app.cfg["language"], art.kind(self.app.cfg["breed"])) != look:  # the texts changed: reopen the window
            self.win.destroy()
            self.parent.cmds.put("settings")
            return True
        self.win.title(t("{0} — Settings", self.app.dog))
        self.msg.config(text=t("Saved. The new settings are already active."), fg="#1e7d32")
        return True
