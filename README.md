<div align="center">

<img src="docs/hero.gif" width="420" alt="A sleeping cartoon dog in the tray wakes up and barks">

# Sleeping Watchdog

**A tiny dog that naps in your Windows tray and barks when something looks wrong.**

Name it after your own dog. Let it guard your PC.

![Windows 10 | 11](https://img.shields.io/badge/Windows-10%20%7C%2011-2F6FDE)
![Python](https://img.shields.io/badge/Python-3.14-E2A45C)
![License: MIT](https://img.shields.io/badge/License-MIT-9A5B2C)

</div>

---

Windows already records a lot of the warning signs: failed logins, new services, a disabled firewall. It just writes them into logs nobody opens.

Sleeping Watchdog reads those signs for you. Most of the time it sleeps. When something suspicious happens, it **barks**, and then tells you in plain language **what happened, which program did it, and whether you should worry.**

## Meet your dog

The first time it wakes up, it asks for a name. Yours, your childhood dog's, anything you like.

<div align="center"><img src="docs/welcome.png" width="430" alt="First-run window where you name your dog"></div>

## No cryptic alerts

Every alert ends with a human sentence, not an event ID. It shows the program behind the event, who signed it, what started it, and what to do next.

<div align="center"><img src="docs/alert.png" width="620" alt="Alert window with details, advice and a plain-language comment"></div>

Know what it is? Click **"I know this one"** and the dog stops barking about it.

## What makes it bark

| | |
|---|---|
| 🔑 **Logins** | Repeated wrong passwords, remote login attempts, Remote Desktop sessions, new accounts, new admins |
| 🧨 **Ransomware signs** | Decoy files that nobody should touch, plus documents being scrambled or renamed in bulk |
| 🛡️ **Protection switched off** | Defender or firewall disabled, event logs wiped, Defender detections |
| 🪝 **Things that dig in** | New services, scheduled tasks and startup programs |
| 🌐 **Network** | Programs opening ports, inbound connections to sensitive ports, new devices on your home Wi-Fi *(opt-in)* |
| 🔌 **USB** | New drives, network adapters, and "keyboards" you never plugged in |
| 💾 **Disk** | Unusually heavy writes, a disk filling up fast, early signs of drive failure |

## Good dog behaviour

- **Watches, doesn't meddle.** It never blocks or kills anything on its own. If a program looks suspicious during a disk alert, *you* can freeze it with one click and resume it later.
- **Barks even when your PC is muted** for serious alerts, then puts your volume back. You can turn this off.
- **Lets you sleep.** Quieter barks at night.
- **Gets back up.** If it crashes or freezes, it restarts itself. If it can't see something, its icon tells you.
- **Weekly report.** A short summary of what happened and whether your protection is on.
- **Private.** No account, no telemetry, no cloud. The only optional online feature sends serious alerts to your phone through your own Telegram bot, and it stays off until you set it up.

## Install

**[⬇ Download Watchdog-Setup.exe](https://github.com/kubilay69/sleeping-watchdog/releases/latest/download/Watchdog-Setup.exe)** for 64-bit Windows 10 or 11. No Python needed.

The installer isn't code-signed yet, so Windows SmartScreen may warn you about an unknown publisher. If you'd rather not trust a stranger's .exe (good instinct), run it from source instead.

It asks for administrator rights, because Windows only lets administrators read the security log. It then starts when you sign in, and the dog appears next to the clock.

To remove it, turn off the ransomware trap in Settings (this removes the decoy files), then uninstall it from Windows Settings > Apps.

### Run from source

You need [Python](https://www.python.org/downloads/) 3.12 or newer (developed and tested on 3.14).

```powershell
git clone https://github.com/kubilay69/sleeping-watchdog.git
cd sleeping-watchdog
powershell -ExecutionPolicy Bypass -File install.ps1
```

To remove it, turn off the ransomware trap, then run `uninstall.ps1`.

## Settings without config files

Sounds, night hours, limits, watchers, language and the dog's name are all in one window. Changes apply right away.

<div align="center"><img src="docs/settings.png" width="560" alt="Settings window"></div>

## Good to know

- **It speaks English and Turkish.** It picks the language from Windows, and you can change it in Settings. To add yours, translate [`lang_en.py`](lang_en.py), a single file of plain text.
- **It is not an antivirus.** It is an extra pair of ears that works alongside Defender. It can miss things, and it can bark at harmless ones.
- It polls every few seconds, so a very short-lived program may be gone before the dog can see who started it.

## Under the hood

Plain Python, no driver and no background service. The code is small enough to read before you trust it, which is a good habit with any security tool.

| File | Job |
|---|---|
| `watchdog.py` | Event log rules, tray icon, alert window, crash recovery |
| `guards.py` | Scheduled tasks, ransomware trap, USB, home network |
| `disk.py` | Bulk file changes, heavy writes, disk space and health |
| `analysis.py` | Signature checks and the plain-language comments |
| `i18n.py` · `lang_en.py` | Languages |
| `pause.py` · `audio.py` · `phone.py` · `settings.py` · `art.py` | Freeze and resume, barking, Telegram, settings, the dog itself |

Run the tests with:

```powershell
.venv\Scripts\python.exe -m unittest tests.test_kopuk
```

## Contributing

Ideas, bug reports and translations are welcome. So are photos of the dog you named yours after: open an issue and introduce them. 🐾

**If this dog earned a treat, give it a ⭐. It helps other people find it.**

## License

Code and artwork: [MIT](LICENSE). The bark is a real dog, recorded by [Amada44](https://commons.wikimedia.org/wiki/File:Barking_of_a_dog.ogg) and licensed under CC BY-SA 3.0. See [CREDITS](assets/CREDITS.txt).
