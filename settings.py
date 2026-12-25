"""Ayarlar penceresi ve ayarların denetimi."""
from __future__ import annotations

import ipaddress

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
        if kind is bool:
            clean[key] = bool(value)
        elif kind == "text":
            text = " ".join(str(value).split())
            if 1 <= len(text) <= 20:
                clean[key] = text
            else:
                errors.append(f"{label}: 1 ile 20 harf arasında olmalı.")
        elif kind == "list":
            items = list(dict.fromkeys(x.strip() for x in str(value).split(",") if x.strip()))
            if key == "ignore_remote_ips":
                for x in items:
                    try:
                        ipaddress.ip_address(x)
                    except ValueError:
                        errors.append(f"{label}: '{x}' geçerli bir IP adresi değil.")
            clean[key] = items
        else:
            low, high = kind
            try:
                n = int(str(value).strip())
                if not low <= n <= high:
                    raise ValueError
                clean[key] = n / 100 if key in PERCENT else n
            except ValueError:
                errors.append(f"{label}: {low} ile {high} arasında bir sayı olmalı.")
    if clean.get("night_mode") and "night_start" in clean and clean["night_start"] == clean.get("night_end"):
        errors.append("Gece başlangıcı ve bitişi aynı saat olamaz.")
    return clean, errors


class SettingsWindow:
    def __init__(self, parent):
        """parent: AlertWindow"""
        import tkinter as tk
        from tkinter import ttk
        self.parent, self.app = parent, parent.app
        self.win = w = parent._dialog("Ayarlar")
        w.resizable(False, False)
        self.vars: dict = {}
        font, small = ("Segoe UI", 10), ("Segoe UI", 9)
        book = ttk.Notebook(w)
        book.pack(fill="both", expand=True, padx=12, pady=(12, 4))
        for title, fields in TABS:
            tab = tk.Frame(book, padx=14, pady=10)
            book.add(tab, text=f"  {title}  ")
            tab.columnconfigure(0, weight=1)
            row = 0
            for key, kind, label, hint in fields:
                value = to_form(key, self.app.cfg[key])
                if kind is bool:
                    var = tk.BooleanVar(w, value)
                    tk.Checkbutton(tab, text=label, variable=var, font=font, anchor="w").grid(
                        row=row, column=0, columnspan=2, sticky="w", pady=(4, 0))
                else:
                    var = tk.StringVar(w, value)
                    tk.Label(tab, text=label, font=font, anchor="w").grid(row=row, column=0, sticky="w", padx=4, pady=(6, 0))
                    if isinstance(kind, tuple):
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
                tk.Button(tab, text="Havlamayı dene", font=small, command=self.app.test_alarm).grid(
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
                tk.Button(bar, text="Telefon…", font=small, command=parent._phone_window).pack(side="left", padx=4)
                tk.Button(bar, text="Tanıdıklar…", font=small, command=parent._trusted_window).pack(side="left")
        self.msg = tk.Label(w, font=font, justify="left", wraplength=560, anchor="w")
        self.msg.pack(fill="x", padx=14)
        bar = tk.Frame(w, pady=10)
        bar.pack(fill="x", padx=12)
        tk.Button(bar, text="  Kaydet  ", font=("Segoe UI", 10, "bold"), command=self.save).pack(side="right")
        tk.Button(bar, text="Kapat", font=font, command=w.destroy).pack(side="right", padx=8)
        self._refresh()

    def _refresh(self) -> None:
        if not self.win.winfo_exists():
            return
        home = self.app.lan.is_home()
        self.home.config(text="Ev ağı: " + ("yeni cihazlar izleniyor" if home else "izlenmiyor"))
        self.home_btn.config(text="İzlemeyi bırak" if home else "Bu ağ evim, izle")
        ph = self.app.phone
        self.phone.config(text="Telefona bildirim: " + (f"açık ({ph.cfg['who']})" if ph.on else "kapalı"))
        self.win.after(1000, self._refresh)

    def save(self) -> bool:
        clean, errors = validate({k: v.get() for k, v in self.vars.items()})
        if not errors:
            try:
                self.app.apply_settings(clean)
            except OSError as e:
                errors.append(f"Ayarlar dosyaya yazılamadı: {e.strerror}")
        if errors:
            self.msg.config(text="\n".join(errors), fg="#d93025")
            return False
        self.win.title(f"{self.app.dog} — Ayarlar")
        self.msg.config(text="Kaydedildi. Yeni ayarlar hemen geçerli.", fg="#1e7d32")
        return True
