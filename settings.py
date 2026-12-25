"""Ayarlar penceresi ve ayarların denetimi."""
from __future__ import annotations

import ipaddress

import art
from art import BREEDS
from i18n import LANGUAGES, t

# (anahtar, tür, etiket, açıklama) — tür: bool, (en az, en çok) sayı aralığı, "text" veya "list"
TABS = [
    ("Ses", [
        ("bark", bool, "Uyarıda havla", ""),
        ("force_sound", bool, "YÜKSEK uyarıda bilgisayarın sesi kapalı olsa da havla",
         "Sesi kısa süreliğine açar, sonra eski hâline getirir. Gece modunda zorlamaz."),
        ("force_sound_min_volume", (10, 100), "Zorla havlarken en düşük ses (%)", ""),
        ("night_mode", bool, "Gece sessiz modu", "Gece ORTA uyarılar sessizdir, YÜKSEK uyarılar kısık sesle havlar."),
        ("night_start", (0, 23), "Gece başlangıcı (saat)", ""),
        ("night_end", (0, 23), "Gece bitişi (saat)", ""),
    ]),
    ("Nöbetçiler", [
        ("watch_scheduled_tasks", bool, "Yeni zamanlanmış görevleri izle", ""),
        ("watch_usb", bool, "Takılan USB aygıtlarını izle", ""),
        ("watch_programs", bool, "Yeni kurulan programları haber ver", "Sessizce bildirir, alarm çalmaz."),
        ("watch_defender_exclusions", bool, "Defender istisnalarını izle",
         "Defender'ın taramayacağı bir yer eklenirse alarm verir."),
        ("ransomware_trap", bool, "Fidye yazılımı tuzağı",
         "Belgeler'e tuzak dosyaları koyar. Kapatınca değişmemiş tuzak dosyalarını kaldırır."),
    ]),
    ("Disk", [
        ("watch_files", bool, "Belgelerin toplu değişmesini izle",
         "Belgeler, Masaüstü ve Resimler klasörlerine bakar. Dosyaları değiştirmez."),
        ("file_change_threshold", (10, 5000), "1 dakikada kaç belge değişince uyarayım",
         "Belgeler bozuluyor gibi görünüyorsa bu sayıyı beklemem."),
        ("watch_disk_writes", bool, "Alışılmadık yoğun yazmayı izle", "İlk 3 gün programları tanır, sadece günlüğe yazar."),
        ("heavy_write_gb", (1, 500), "5 dakikada kaç GB yazınca uyarayım", ""),
        ("watch_disk_health", bool, "Boş alanı ve disk sağlığını izle", ""),
        ("disk_low_percent", (1, 50), "Boş alan yüzde kaçın altına inince uyarayım", ""),
    ]),
    ("Uyarılar", [
        ("open_window_on_high_alert", bool, "YÜKSEK uyarıda pencereyi kendiliğinden aç", ""),
        ("weekly_report", bool, "Haftalık özet göster", ""),
        ("local_failed_logon_threshold", (2, 50), "Kaç yanlış şifrede uyarayım (10 dakikada)", ""),
        ("alert_cooldown_minutes", (1, 1440), "Aynı uyarıyı kaç dakika tekrarlamayayım", ""),
        ("ignore_remote_ips", "list", "Uyarmayacağım IP adresleri",
         "Virgülle ayır. Yalnızca kendi cihazlarını yaz: bu adreslerden gelen girişlere havlamam."),
        ("ignore_listener_processes", "list", "Port açınca uyarmayacağım programlar", "Virgülle ayır, örnek: spotify.exe"),
    ]),
    ("Görünüm", [
        ("language", LANGUAGES, "Dil", ""),
        ("breed", {k: v["name"] for k, v in BREEDS.items()}, "Hayvan ve ırk", ""),
        ("dog_name", "text", "Köpeğin adı", ""),
        ("animate", bool, "Uyurken hafif animasyon", ""),
    ]),
]
FIELDS = {f[0]: f for _, fields in TABS for f in fields}
PERCENT = {"force_sound_min_volume"}


def to_form(key: str, value):
    """Ayardaki değeri formda gösterilecek hâle çevirir."""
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
    """Formu (temiz ayarlar, hatalar) olarak döndürür."""
    clean, errors = {}, []
    for key, value in form.items():
        _, kind, label, _ = FIELDS[key]
        label = t(label)
        if kind is bool:
            clean[key] = bool(value)
        elif isinstance(kind, dict):  # etiket veya kod
            clean[key] = next((c for c, name in kind.items() if value in (c, name, t(name))), next(iter(kind)))
        elif kind == "text":
            text = " ".join(str(value).split())
            if 1 <= len(text) <= 20:
                clean[key] = text
            else:
                errors.append(t("{0}: 1 ile 20 harf arasında olmalı.", label))
        elif kind == "list":
            items = list(dict.fromkeys(x.strip() for x in str(value).split(",") if x.strip()))
            if key == "ignore_remote_ips":
                for x in items:
                    try:
                        ipaddress.ip_address(x)
                    except ValueError:
                        errors.append(t("{0}: '{1}' geçerli bir IP adresi değil.", label, x))
            clean[key] = items
        else:
            low, high = kind
            try:
                n = int(str(value).strip())
                if not low <= n <= high:
                    raise ValueError
                clean[key] = n / 100 if key in PERCENT else n
            except ValueError:
                errors.append(t("{0}: {1} ile {2} arasında bir sayı olmalı.", label, low, high))
    if clean.get("night_mode") and "night_start" in clean and clean["night_start"] == clean.get("night_end"):
        errors.append(t("Gece başlangıcı ve bitişi aynı saat olamaz."))
    return clean, errors


class SettingsWindow:
    def __init__(self, parent):
        """parent: AlertWindow"""
        import tkinter as tk
        from tkinter import ttk
        self.parent, self.app = parent, parent.app
        self.win = w = parent._dialog(t("Ayarlar"))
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
            if title == "Ses":
                tk.Button(tab, text=t("Havlamayı dene"), font=small, command=self.app.test_alarm).grid(
                    row=row, column=0, sticky="w", pady=(12, 0))
            elif title == "Nöbetçiler":
                self.home = tk.Label(tab, font=font, anchor="w")
                self.home.grid(row=row, column=0, sticky="w", padx=4, pady=(12, 0))
                self.home_btn = tk.Button(tab, font=small, command=self.app.toggle_home)
                self.home_btn.grid(row=row, column=1, sticky="e", pady=(12, 0))
            elif title == "Uyarılar":
                self.phone = tk.Label(tab, font=font, anchor="w")
                self.phone.grid(row=row, column=0, sticky="w", padx=4, pady=(12, 0))
                bar = tk.Frame(tab)
                bar.grid(row=row, column=1, sticky="e", pady=(12, 0))
                tk.Button(bar, text=t("Telefon…"), font=small, command=parent._phone_window).pack(side="left", padx=4)
                tk.Button(bar, text=t("Tanıdıklar…"), font=small, command=parent._trusted_window).pack(side="left")
            elif title == "Görünüm":
                self.preview = tk.Label(tab)
                self.preview.grid(row=row, column=0, columnspan=2, pady=(14, 0))
                self.vars["breed"].trace_add("write", lambda *_: self._show_pet())
                self._show_pet()
        self.msg = tk.Label(w, font=font, justify="left", wraplength=560, anchor="w")
        self.msg.pack(fill="x", padx=14)
        bar = tk.Frame(w, pady=10)
        bar.pack(fill="x", padx=12)
        tk.Button(bar, text=t("  Kaydet  "), font=("Segoe UI", 10, "bold"), command=self.save).pack(side="right")
        tk.Button(bar, text=t("Kapat"), font=font, command=w.destroy).pack(side="right", padx=8)
        self._refresh()

    def _show_pet(self) -> None:
        breed = validate({"breed": self.vars["breed"].get()})[0]["breed"]
        self.photo = self.parent.pet_photo(self.win, breed, 110)
        self.preview.config(image=self.photo)

    def _refresh(self) -> None:
        if not self.win.winfo_exists():
            return
        home = self.app.lan.is_home()
        self.home.config(text=t("Ev ağı: ") + (t("yeni cihazlar izleniyor") if home else t("izlenmiyor")))
        self.home_btn.config(text=t("İzlemeyi bırak") if home else t("Bu ağ evim, izle"))
        ph = self.app.phone
        self.phone.config(text=t("Telefona bildirim: ") + (t("açık ({0})", ph.cfg['who']) if ph.on else t("kapalı")))
        self.win.after(1000, self._refresh)

    def save(self) -> bool:
        clean, errors = validate({k: v.get() for k, v in self.vars.items()})
        look = self.app.cfg["language"], art.kind(self.app.cfg["breed"])
        if not errors:
            try:
                self.app.apply_settings(clean)
            except OSError as e:
                errors.append(t("Ayarlar dosyaya yazılamadı: {0}", e.strerror))
        if errors:
            self.msg.config(text="\n".join(errors), fg="#d93025")
            return False
        if (self.app.cfg["language"], art.kind(self.app.cfg["breed"])) != look:  # metinler değişti: pencereyi yeniden aç
            self.win.destroy()
            self.parent.cmds.put("settings")
            return True
        self.win.title(t("{0} — Ayarlar", self.app.dog))
        self.msg.config(text=t("Kaydedildi. Yeni ayarlar hemen geçerli."), fg="#1e7d32")
        return True
