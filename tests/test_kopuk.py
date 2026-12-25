"""Run: .venv\\Scripts\\python.exe -m unittest tests.test_kopuk
Uses a temporary folder; never touches the real settings, log, Documents folder or Telegram."""
import ast
import datetime as D
import os
import queue
import re
import string
import sys
import tempfile
import time
import types
import unittest
from collections import deque
from pathlib import Path

TMP = Path(tempfile.mkdtemp(prefix="kopuk-test-"))
os.environ["WATCHDOG_DATA_DIR"] = str(TMP)
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import analysis  # noqa: E402
import art  # noqa: E402
import audio  # noqa: E402
import card  # noqa: E402
import disk  # noqa: E402
import guards  # noqa: E402
import i18n  # noqa: E402
import pause  # noqa: E402
import phone  # noqa: E402
import programs  # noqa: E402
import psutil  # noqa: E402
import settings  # noqa: E402
import watchdog as w  # noqa: E402
from common import HIGH, LOW, MEDIUM, Alert  # noqa: E402

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
SVC = r"C:\Windows\System32\svchost.exe"


class Fake(w.Watchdog):
    """The real alert flow, with recorders instead of the icon, window and sound."""

    def __init__(self):
        w.STATE_FILE.unlink(missing_ok=True)
        self.cfg = dict(w.DEFAULT_CONFIG)
        i18n.set_language("tr")
        i18n.set_pet("dog")
        self.state = w.State()
        self.own_ips = {"127.0.0.1", "-"}
        self.log_error, self.trap_alarm, self.problems = w.log_error, False, {}
        self.cooldowns, self.history, self.unseen = {}, deque(maxlen=200), 0
        self.muted_until = self.last_bark = 0
        self.barks, self.shown, self.sent, self.raised = [], [], [], []
        self.img_sleep = self.img_alert = self.img_sick = None
        self.icon = types.SimpleNamespace(notify=lambda *a: None, update_menu=lambda: None)
        self.window = types.SimpleNamespace(refresh=lambda: None, show=lambda: self.shown.append(1),
                                            cmds=types.SimpleNamespace(put=self.shown.append))
        self.phone = types.SimpleNamespace(send_alert=self.sent.append)
        self.alerts = types.SimpleNamespace(put=lambda a: (self.raised.append(a), self.handle([a])))

    def bark(self, severity):
        self.barks.append(severity)


def fail(path, lt="2", sub="0xc000006a", via="Advapi", off=0):
    t = D.datetime.now(D.timezone.utc) + D.timedelta(seconds=off)
    return {"id": 4625, "time": t.isoformat(), "data": {
        "IpAddress": "-", "TargetUserName": "K", "LogonType": lt, "SubStatus": sub, "ProcessName": path,
        "ProcessId": "0x1", "LogonProcessName": via}}


def xml(cmd, args=""):
    return ('<?xml version="1.0" encoding="UTF-16"?>'
            '<Task xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task"><Triggers><LogonTrigger/></Triggers>'
            f'<Actions><Exec><Command>{cmd}</Command><Arguments>{args}</Arguments></Exec></Actions></Task>')


class Logon(unittest.TestCase):
    def setUp(self):
        self.app = Fake()
        self.r = w.SecurityRules(self.app)

    def feed(self, evs):
        for e in evs:
            a = self.r.failed_logon(e)
            if a:
                self.app.raise_alert(a)

    def test_browser_quiet_and_does_not_mask(self):
        self.feed([fail(EDGE)] * 8 + [fail(SVC)] * 4)
        self.assertEqual((self.app.barks, self.app.shown, self.app.sent), ([], [], []))
        self.feed([fail(SVC)])
        self.assertEqual(self.app.barks, [HIGH])
        self.assertEqual(len(self.app.sent), 1)

    def test_fake_edge_and_trust(self):
        p = TMP / "msedge.exe"
        p.write_bytes(b"MZ sahte")
        self.feed([fail(str(p))] * 5)
        a = self.app.raised[0]
        self.assertEqual(a.severity, HIGH)
        self.assertNotIn("zararsız", a.comment)
        self.app.trust(a.trust_key, "x")
        self.app.cooldowns.clear()
        self.app.barks.clear()
        self.r.local_fails.clear()
        self.feed([fail(str(p))] * 6)
        self.assertEqual(self.app.barks, [])
        p.write_bytes(b"MZ degistirilmis")  # trust ends when an unsigned file changes
        self.app.cooldowns.clear()
        self.feed([fail(str(p))] * 5)
        self.assertEqual(self.app.barks, [HIGH])

    def test_ten_minute_window(self):
        self.feed([fail(SVC, off=-700)] * 4 + [fail(SVC)])
        self.assertEqual(self.app.raised, [])


class Flow(unittest.TestCase):
    def test_trust_untrust_persist(self):
        a = Fake()

        def mk():
            return Alert(HIGH, "Inbound connection: SSH", trust_key="k")
        a.raise_alert(mk())
        a.trust("k", "etiket")
        a.raise_alert(mk())
        self.assertEqual(a.barks, [HIGH])
        self.assertEqual(w.State().data["trusted"], {"k": "etiket"})
        a.untrust("k")
        a.raise_alert(mk())
        self.assertEqual(a.barks, [HIGH, HIGH])

    def test_comments(self):
        for t in ("New user account created", "Security log cleared!", "Account locked",
                  "Windows Firewall is off (Public network)"):
            self.assertTrue(w.comment_for(t))
            self.assertNotEqual(w.advice_for(t), w.ADVICE[-1][1])

    def test_no_advice_is_hidden_by_a_shorter_prefix(self):
        for rules in (w.ADVICE, w.COMMENTS):
            for i, (prefix, _) in enumerate(rules):
                self.assertEqual([p for p, _ in rules[:i] if prefix.startswith(p)], [], prefix)
        i18n.set_language("en")
        self.assertIn("Exclusions", w.advice_for(i18n.t("Defender exclusion added")))

    def test_night(self):
        a, real = Fake(), w.datetime
        try:
            for h, want in ((23, True), (3, True), (8, False), (12, False)):
                w.datetime = types.SimpleNamespace(now=lambda h=h: D.datetime(2026, 1, 1, h))
                self.assertEqual(a.is_night(), want, h)
        finally:
            w.datetime = real

    def test_bark_sounds(self):
        a, played, real, loud = Fake(), [], w.winsound.PlaySound, []
        w.winsound.PlaySound = lambda f, _: played.append(Path(f).name)
        real_loud, audio.play_loud = audio.play_loud, lambda p, *_: loud.append(Path(p).name)
        try:
            a.last_bark = 0
            a.is_night = lambda: False
            w.Watchdog.bark(a, HIGH)
            self.assertEqual((loud, played), (["bark.wav"], []))
            a.cfg["force_sound"] = False
            for night, sev in ((False, HIGH), (False, MEDIUM), (True, HIGH), (True, MEDIUM)):
                a.last_bark = 0
                a.is_night = lambda n=night: n
                w.Watchdog.bark(a, sev)
        finally:
            w.winsound.PlaySound = real
            audio.play_loud = real_loud
        self.assertEqual(played, ["bark.wav", "bark_soft.wav", "bark_soft.wav"])

    def test_loud_restores(self):
        for level, mute, change, want in ((1.0, True, None, (1.0, True)), (.1, False, None, (.1, False)),
                                          (.1, True, .8, (.8, True)), (.7, False, None, (.7, False))):
            st, during = {"l": level, "m": mute}, []

            class V:
                def __enter__(s): return s
                def __exit__(s, *_): pass
                def get(s): return st["l"], st["m"]
                def set_level(s, x): st["l"] = x
                def set_mute(s, x): st["m"] = x

            def play(*_):
                during.append((st["l"], st["m"]))
                if change:
                    st["l"] = change
            errors = []
            audio.play_loud("x", .4, errors.append, V, play)
            time.sleep(.1)
            self.assertEqual((during, errors), ([(max(level, .4), False)], []))
            self.assertEqual((st["l"], st["m"]), want)

    def test_defender_command_line(self):
        x = w.defender_handlers()[1116]({"data": {"Threat Name": "T", "Path": "CmdLine:_bash -c __CLAUDE_CC_X gizli" + "x" * 9000}})
        self.assertNotIn("gizli", x.detail)
        self.assertIn("Claude Code", x.comment)
        self.assertLess(max(map(len, x.facts)), 400)

    def test_weekly(self):
        a = Fake()
        a.write_log(Alert(MEDIUM, "Deneme uyarısı"))
        a._weekly_report()
        r = a.raised[-1]
        self.assertIn("1 orta", r.detail)
        self.assertEqual((a.barks, a.unseen), ([], 0))
        self.assertIn(r, a.history)
        self.assertTrue(any(f.startswith(("Defender: açık", "DİKKAT: Defender")) for f in r.facts), r.facts)

    def test_service(self):
        x = w.system_handlers(Fake().state)[7045]({"data": {"ServiceName": "T", "ImagePath": f'"{EDGE}" --svc'}})
        self.assertTrue(any("Microsoft Corporation" in f for f in x.facts))
        self.assertIn("imzalanmış", x.comment)

    def test_autorun(self):
        Fake()  # sets the language
        x = w.SystemConfigWatcher.autorun_alert("New startup program added", r"HKCU\Run\T", f'"{EDGE}" --x')
        self.assertTrue(x.trust_key)
        self.assertIn("imzalanmış", x.comment)


class Settings(unittest.TestCase):
    def tearDown(self):
        w.CONFIG_FILE.unlink(missing_ok=True)

    def test_validate(self):
        ok, err = settings.validate({k: settings.to_form(k, w.DEFAULT_CONFIG[k]) for k in settings.FIELDS})
        self.assertEqual((ok, err), ({k: w.DEFAULT_CONFIG[k] for k in settings.FIELDS}, []))
        for bad in ({"night_start": "25"}, {"night_end": "abc"}, {"dog_name": "  "}, {"ignore_remote_ips": "1.2.3"},
                    {"night_mode": True, "night_start": "5", "night_end": "5"}):
            self.assertTrue(settings.validate(bad)[1], bad)
        self.assertEqual(settings.validate({"ignore_remote_ips": " 10.0.0.1, 10.0.0.1 ,"})[0]["ignore_remote_ips"], ["10.0.0.1"])

    def test_apply_persists_and_keeps_unknown_keys(self):
        w.CONFIG_FILE.write_text('{"poll_seconds": 7, "ozel": 1}', encoding="utf-8")
        a = Fake()
        a.cfg = w.load_config()
        a.apply_settings({"dog_name": "Karabaş", "force_sound_min_volume": .6})
        c = w.load_config()
        self.assertEqual((a.dog, c["dog_name"], c["force_sound_min_volume"], c["poll_seconds"], c["ozel"]),
                         ("Karabaş", "Karabaş", .6, 7, 1))
        self.assertIn("renamed", a.shown)
        self.assertIn("Ayarlar değiştirildi", w.EVENT_LOG.read_text(encoding="utf-8"))

    def test_first_run_asks_for_name_once(self):
        a = Fake()
        a.cfg = w.load_config()
        self.assertFalse(w.dog_is_named())
        a.adopt("Pamuk", "cat_van", "tr")
        self.assertTrue(w.dog_is_named())
        self.assertEqual(w.load_config()["dog_name"], "Pamuk")

    def test_bad_files(self):
        w.CONFIG_FILE.write_text('{"night_start": "gece", "bark": false, "ignore_remote_ips": null}', encoding="utf-8")
        c = w.load_config()
        self.assertEqual((c["night_start"], c["bark"], c["ignore_remote_ips"]), (23, False, []))
        w.CONFIG_FILE.write_text("{bozuk", encoding="utf-8")
        self.assertEqual(w.load_config()["night_start"], 23)
        self.assertEqual(w.CONFIG_FILE.with_suffix(".broken.json").read_text(), "{bozuk")


TURKISH = set("çğışÇĞİŞ")
MODULES = ("watchdog", "guards", "disk", "analysis", "phone", "pause", "settings", "common", "art", "card", "programs")


class Translation(unittest.TestCase):
    def tearDown(self):
        i18n.set_language("tr")
        i18n.set_pet("dog")

    def test_cat_never_barks(self):
        """Every text that mentions a dog needs a cat version (except breed names)."""
        dog = re.compile(r"köpe|havla|\bhav\b|🐶|🐕|\bdogs?\b|\bbark|woof|watchdog", re.I)
        fine = {"Watchdog started", "🐶 Dog"} | {b["name"] for b in art.BREEDS.values()}
        need = {k for k, v in i18n.TR.items() if (dog.search(k) or dog.search(v)) and k not in fine}
        for lang, texts in i18n.CAT.items():
            self.assertEqual(need ^ set(texts), set())
            self.assertEqual([v for v in texts.values() if dog.search(v)], [])
            for k, v in texts.items():
                self.assertEqual(*(sorted(f[1] for f in string.Formatter().parse(x) if f[1]) for x in (k, v)))
        i18n.set_pet("cat")
        self.assertEqual(i18n.t("The dog was restarted"), "Kedi yeniden başlatıldı")
        self.assertIn("errors.log", w.advice_for(i18n.t("The dog was restarted")))

    def test_catalog(self):
        """Do the placeholders match, and is there any Turkish in the English texts?"""
        fields = [(k, v, *(sorted({f[1] for f in string.Formatter().parse(x) if f[1]}) for x in (k, v)))
                  for k, v in i18n.TR.items()]
        self.assertEqual([k for k, v, a, b in fields if a != b], [])
        self.assertEqual([k for k in i18n.TR if TURKISH & set(k)], [])

    def test_every_text_is_translated(self):
        """Source texts are English and all of them are in the catalog; the catalog has no leftovers."""
        turkish_on_purpose = {"yöneticiler", "uzak masaüstü kullanıcıları", "Köpük", "Türkçe", "— her şey sakin", w.STARTUP_KEY} | set(w.LEGACY)
        found, used, left = set(), set(), []
        for m in MODULES:
            tree = ast.parse((ROOT / f"{m}.py").read_text(encoding="utf-8-sig"))
            traps = {id(x) for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "TRAPS"
                     for x in ast.walk(n)}
            for n in ast.walk(tree):
                if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in traps:
                    found.add(n.value)
                    if (TURKISH | set("öüÖÜ")) & set(n.value) and n.value not in turkish_on_purpose:
                        left.append((m, n.lineno, n.value[:70]))
                if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "t" and isinstance(n.args[0], ast.Constant):
                    used.add(n.args[0].value)
        self.assertEqual(left, [])
        # texts that reach t() through a table instead of directly
        used |= {text for _, text in w.ADVICE + w.COMMENTS} | {b["name"] for b in art.BREEDS.values()}
        used |= {x for _, fields in settings.TABS for f in fields for x in f[2:4] if x} | {name for name, _ in settings.TABS}
        self.assertEqual(used - set(i18n.TR), set())
        self.assertEqual(set(i18n.TR) - found, set())  # an edited source text leaves its old key behind

    def test_values_saved_by_old_versions(self):
        """Up to 1.6.2 a few Turkish source texts were stored in config.json and state.json."""
        w.CONFIG_FILE.write_text('{"language": "en", "sensitive_ports": {"3389": "Uzak Masaüstü (RDP)", "99": "Benim"}}', encoding="utf-8")
        w.STATE_FILE.write_text('{"disk_health": "sağlıklı"}', encoding="utf-8")
        try:
            self.assertEqual(w.load_config()["sensitive_ports"], {"3389": "Remote Desktop (RDP)", "99": "Benim"})
            self.assertEqual(w.State().data["disk_health"], "healthy")
        finally:
            w.CONFIG_FILE.unlink()
            w.STATE_FILE.unlink()

    def test_alerts_in_english(self):
        a = Fake()
        i18n.set_language("en")
        r = w.SecurityRules(a)
        d = {"TargetUserName": "bob", "SubjectUserName": "amy", "IpAddress": "9.9.9.9", "LogonType": "10", "MemberName": "x"}
        for h in r.handlers().values():
            x = h({"id": 1, "time": "", "data": dict(d)})
            if x:
                a.raise_alert(x)
        for e in [fail(EDGE)] * 5 + [fail(SVC, "7", via="User32")] * 5:
            x = r.failed_logon(e)
            if x:
                a.raise_alert(x)
        for h in list(w.defender_handlers().values()) + list(disk.disk_event_handlers().values()):
            for prov in ("disk", "Ntfs"):
                x = h({"id": 1, "provider": prov, "data": {"Threat Name": "T", "Path": "C:\\x"}})
                if x:
                    a.raise_alert(x)
        a.raise_alert(w.system_handlers(a.state)[7045]({"data": {"ServiceName": "s", "ImagePath": EDGE}}))
        a.raise_alert(w.SystemConfigWatcher.autorun_alert(i18n.t("New startup program added"), "HKCU\\Run\\T", EDGE))
        task = guards.TaskWatcher(a)
        a.raise_alert(task.describe("\\T", ["powershell.exe x"], guards.task_meta(xml("a")), True))
        a.state.data["usb_seen"] = []
        guards.UsbWatcher(a, lambda: {"usb-disk:B": ("USB stick or drive", "K")}).poll()
        a.raise_alert(programs.ProgramWatcher.describe({"name": "P", "publisher": "", "version": "1", "folder": "", "icon": EDGE}))
        a.state.data["defender_exclusions"] = []
        programs.ExclusionWatcher(a, lambda: {"Extensions|exe": "Extensions"}).poll()
        a.write_log(Alert(MEDIUM, "x"))
        a._weekly_report()
        self.assertGreater(len(a.raised), 20)
        for x in a.raised:
            text = "\n".join([x.title, x.detail, x.comment, x.advice or w.advice_for(x.title), x.trust_label, *x.facts])
            self.assertFalse(TURKISH & set(text), text)
            self.assertTrue(x.comment, x.title)
            self.assertNotEqual(w.advice_for(x.title), i18n.t(w.ADVICE[-1][1]), x.title)

    def test_windows_open_in_both_languages(self):
        """Builds the real windows in both languages; nothing may be untranslated or missing."""
        for lang in ("tr", "en"):
            a = Fake()
            a.cfg["language"] = lang
            i18n.set_language(lang)
            a.open_log = lambda: None
            a.lan = types.SimpleNamespace(is_home=lambda: False)
            a.phone = types.SimpleNamespace(on=False)
            a.raise_alert(Alert(MEDIUM, i18n.t("Disk almost full"), "x", facts=["y"], trust_key="k"))
            out = queue.Queue()

            def texts(x):
                got = [str(x.cget("text"))] if "text" in x.keys() else []
                return got + [y for c in x.winfo_children() for y in texts(c)]

            def build(win):
                try:
                    win._fill()
                    win._settings_window()
                    win._trusted_window()
                    win._phone_window()
                    win._welcome_window()
                    win.welcome.change("breed", "cat_van")
                    cat = win.welcome.title()
                    win.welcome.change("language", "en" if lang == "tr" else "tr")
                    if win.welcome.title() == cat:
                        raise AssertionError("dil değişmedi")
                    win.welcome.change("language", lang)
                    win.welcome.finish("")
                    card_box = win._dialog("x")
                    win.draw_card(card_box, *card.grade({"rt": False, "uac": 0, "bl": 2, "autologon": "1", "secureboot": 0,
                                                         "rdp_deny": 0, "days": 99, "firewall": [0, 1, 1], "exclusions": {}}))
                    s = win.settings
                    s.vars["breed"].set(i18n.t(art.BREEDS["cat_black"]["name"]))
                    out.put((texts(win.root) + [win.text.get("1.0", "end")], hasattr(s, "home") and hasattr(s, "phone")))
                except Exception as e:
                    out.put((repr(e), False))
            win = w.AlertWindow(a)
            for _ in range(50):
                if hasattr(win, "log_button"):
                    break
                time.sleep(.1)
            win.root.after(0, build, win)
            found, complete = out.get(timeout=15)
            win.close()
            time.sleep(.5)
            self.assertTrue(complete, found)
            self.assertEqual((a.dog, a.cfg["breed"]), ({"tr": "Pamuk", "en": "Socks"}[lang], "cat_van"))
            if lang == "en":
                self.assertEqual([x for x in found if TURKISH & set(x) and x != "Türkçe"], [])

    def test_language_setting(self):
        a = Fake()
        a.cfg = w.load_config()
        a.apply_settings({"language": "en"})
        self.assertEqual((i18n.language(), w.load_config()["language"]), ("en", "en"))
        self.assertIn("renamed", a.shown)
        self.assertEqual(settings.validate({"language": "Türkçe"})[0], {"language": "tr"})
        w.CONFIG_FILE.unlink()
        i18n_detect, i18n.detect = i18n.detect, lambda: "en"
        try:
            self.assertEqual(w.load_config()["dog_name"], "Buddy")
        finally:
            i18n.detect = i18n_detect

    def test_english_trap(self):
        d, a = Path(tempfile.mkdtemp(dir=TMP)), Fake()
        i18n.set_language("en")
        t = guards.RansomTrap(a, d)
        t.poll()
        self.assertTrue((d / "_Watchdog trap - DO NOT DELETE" / "READ ME.txt").exists())
        i18n.set_language("tr")  # the trap is still recognized and removed after a language change
        t.poll()
        a.cfg["ransomware_trap"] = False
        t.poll()
        self.assertEqual((a.raised, list(d.iterdir())), ([], []))


class Pets(unittest.TestCase):
    def tearDown(self):
        i18n.set_pet("dog")

    def test_every_breed_draws(self):
        looks = set()
        for b in art.BREEDS:
            pet = art.icons(b)
            self.assertEqual({x.size for x in [*pet["frames"], pet["alert"], pet["sick"]]}, {(64, 64)})
            looks.add(pet["alert"].tobytes() + pet["frames"][3].tobytes())
        self.assertEqual(len(looks), len(art.BREEDS))

    def test_switching_pet(self):
        a = Fake()
        a.cfg = w.load_config()
        a.apply_settings({"breed": "cat_tuxedo"})
        self.assertIn("Miyav!", i18n.t("Woof woof! I'm {0}, on guard.", "X"))
        self.assertIs(a.img_alert, a._pets["cat_tuxedo"]["alert"])
        self.assertEqual(w.load_config()["breed"], "cat_tuxedo")
        played = []
        old, w.winsound.PlaySound = w.winsound.PlaySound, lambda p, f: played.append(Path(p).name)
        try:
            a.cfg.update(force_sound=False, night_mode=False)
            w.Watchdog.bark(a, HIGH)
            a.last_bark = 0
            w.Watchdog.bark(a, MEDIUM)
        finally:
            w.winsound.PlaySound = old
        self.assertEqual(played, ["meow.wav", "meow_soft.wav"])
        self.assertTrue(all((w.ASSET_DIR / x).exists() for x in played))
        w.CONFIG_FILE.write_text('{"breed": ["bozuk"]}', encoding="utf-8")
        self.assertEqual(w.load_config()["breed"], art.DEFAULT_BREED)
        w.CONFIG_FILE.unlink()


class Programs(unittest.TestCase):
    @staticmethod
    def prog(name, icon=""):
        return {"name": name, "version": "1", "publisher": "P", "folder": "", "icon": icon}

    def test_new_program(self):
        a, cur = Fake(), {"k1": self.prog("Git 2.51.0 (x64)")}
        x = programs.ProgramWatcher(a, lambda: dict(cur))

        def poll(n=1):
            for _ in range(n):
                x.next = 0
                x.poll()
        poll(3)
        self.assertEqual(a.raised, [])  # learns in the first round
        cur.clear()
        cur["k2"] = self.prog("Git 2.52.0 (x64)")
        poll(3)
        self.assertEqual(a.raised, [])  # an update isn't a new program
        cur["k3"] = self.prog("Eclipse Temurin JDK", EDGE + ",0")
        poll()
        self.assertEqual(a.raised, [])  # waits one round for the installation to finish
        poll(3)
        self.assertEqual([r.detail for r in a.raised], ["Eclipse Temurin JDK"])
        r = a.raised[0]
        self.assertTrue(r.quiet and any("Microsoft" in f for f in r.facts), r.facts)
        self.assertEqual((a.barks, a.unseen), ([], 0))
        for i in range(30):
            cur[f"s{i}"] = self.prog(f"Paket parça{'abcdefghijklmnopqrstuvwxyzABCD'[i] * 3}")
        poll(3)
        self.assertLessEqual(len(a.raised), 5)

    def test_real_programs(self):
        self.assertGreater(len(programs.installed_programs()), 5)

    def test_exclusions(self):
        a, cur = Fake(), {"Paths|C:\\Oyun": "Paths"}
        x = programs.ExclusionWatcher(a, lambda: cur)
        x.poll()
        self.assertEqual(a.raised, [])
        cur = {**cur, "Extensions|.exe": "Extensions"}
        x.poll()
        x.poll()
        self.assertEqual([(r.severity, r.detail) for r in a.raised], [(HIGH, ".exe")])
        self.assertIn("çok geniş", a.raised[0].comment)
        cur = None  # if it can't be read, it neither forgets nor barks
        x.poll()
        self.assertEqual(len(a.raised), 1)
        self.assertTrue(programs.risky_exclusion("Paths|C:\\") and programs.risky_exclusion("Paths|%TEMP%\\*"))
        self.assertFalse(programs.risky_exclusion("Paths|C:\\Oyun") or programs.risky_exclusion("Processes|a.exe"))


class Card(unittest.TestCase):
    GOOD = {"rt": True, "age": 0, "av": ["Windows Defender"], "fwp": [], "firewall": [1, 1, 1], "days": 5, "uac": 1, "bl": 1,
            "rdp_deny": 1, "autologon": "0", "secureboot": 1, "health": "healthy", "exclusions": {}}

    def test_grades(self):
        score, items = card.grade(self.GOOD)
        self.assertEqual((score, [i.text for i in items if i.fix]), (100, []))
        worse, items = card.grade({**self.GOOD, "rt": False, "firewall": [1, 0, 1]})
        self.assertLess(worse, 70)
        self.assertEqual(sum(i.ok is False for i in items), 2)
        self.assertEqual(card.grade({**self.GOOD, "rt": False, "av": ["Başka AV"]})[0], 100)
        self.assertEqual(card.grade({**self.GOOD, "bl": None, "uac": None})[0], 100)  # unknowns don't lower the score
        self.assertIsNone(card.grade({})[0])  # no information, no made-up score

    def test_real_pc(self):
        score, items = card.grade(card.collect())
        self.assertIsInstance(score, int)
        self.assertGreater(sum(i.ok is not None for i in items), 6)


class Tasks(unittest.TestCase):
    def test_learn_new_changed_update(self):
        a = Fake()
        t = guards.TaskWatcher(a)
        n = r"\Up 1.2{75562A72-4D5B-4FD2-9DF2-30F40191D297}"
        t.check({n: xml(EDGE)})
        t.check({r"\Up 1.3{85562A72-4D5B-4FD2-9DF2-30F40191D297}": xml(EDGE)})  # only the version changed
        self.assertEqual(a.raised, [])
        t.check({r"\Kotu": xml("powershell.exe", "-enc AAAA")})
        self.assertEqual(a.raised[-1].title, "Yeni zamanlanmış görev")
        self.assertIn("genel bir araç", a.raised[-1].comment)
        self.assertEqual(a.barks, [MEDIUM])
        t.check({n: xml(SVC)})
        self.assertEqual(a.raised[-1].title, "Zamanlanmış görev değiştirildi")
        t.check({r"\Microsoft\Windows\X\Y": xml(r"C:\Windows\System32\cleanmgr.exe")})
        self.assertEqual(a.raised[-1].severity, LOW)
        t.check({r"\Microsoft\Windows\X\Z": xml("powershell.exe", "x")})
        self.assertEqual(a.raised[-1].severity, MEDIUM)
        count = len(a.raised)
        guards.TaskWatcher(a).check({r"\Kotu": xml("powershell.exe", "-enc AAAA")})
        self.assertEqual(len(a.raised), count)


class Trap(unittest.TestCase):
    def test_trap(self):
        d, a = Path(tempfile.mkdtemp(dir=TMP)), Fake()
        t, f = guards.RansomTrap(a, d), d / guards.TRAP_DIR
        t.poll()
        t.poll()
        self.assertEqual(a.raised, [])
        self.assertEqual(len(list(f.iterdir())), 4)
        (f / "A_butce.csv").write_bytes(os.urandom(500))
        (f / "Z_notlar.txt").rename(f / "Z_notlar.txt.locked")
        t.poll()
        self.assertEqual(a.barks, [HIGH])
        self.assertIn("2 tuzak", a.raised[0].detail)
        t.poll()
        self.assertEqual(len(a.raised), 1)
        self.assertFalse((f / "Z_notlar.txt").exists())
        a.acknowledge()
        t.poll()
        t.poll()
        self.assertTrue((f / "Z_notlar.txt").exists())
        self.assertEqual(len(a.raised), 1)
        for x in f.iterdir():
            x.unlink()
        f.rmdir()
        guards.RansomTrap(a, d).poll()  # deleted while the dog wasn't running
        self.assertEqual(len(a.raised), 2)

    def test_disable_removes_only_ours(self):
        d, a = Path(tempfile.mkdtemp(dir=TMP)), Fake()
        t, f = guards.RansomTrap(a, d), d / guards.TRAP_DIR
        t.poll()
        (f / "benim.txt").write_text("x")
        a.cfg["ransomware_trap"] = False
        t.poll()
        self.assertEqual([x.name for x in f.iterdir()], ["benim.txt"])
        (f / "benim.txt").unlink()
        f.rmdir()
        a.cfg["ransomware_trap"] = True
        t.poll()
        self.assertTrue((f / "Z_notlar.txt").exists())
        self.assertEqual(a.raised, [])

    def test_blocked_by_windows(self):
        d, a = Path(tempfile.mkdtemp(dir=TMP)), Fake()
        t, real_arm, real_check = guards.RansomTrap(a, d), guards.RansomTrap.arm, guards.folder_access_blocks
        tries = []

        def blocked(_):
            tries.append(1)
            raise OSError(9, "Bad file descriptor")
        try:
            guards.RansomTrap.arm = blocked
            guards.folder_access_blocks = lambda: False
            self.assertRaises(OSError, t.poll)  # any other error is passed on unchanged
            self.assertEqual(a.raised, [])
            guards.folder_access_blocks = lambda: True
            for _ in range(3):
                self.assertRaises(guards.TrapBlocked, t.poll)
            self.assertEqual((len(tries), len(a.raised), a.barks, a.unseen), (2, 1, [], 0))
            self.assertIn("Denetimli klasör erişimi", a.raised[0].detail)
            self.assertRaises(guards.TrapBlocked, guards.RansomTrap(a, d).poll)  # not explained again after a restart
            self.assertEqual(len(a.raised), 1)
        finally:
            guards.RansomTrap.arm, guards.folder_access_blocks = real_arm, real_check
        t.retry = 0
        t.poll()  # allowed now
        self.assertTrue((d / guards.TRAP_DIR / "Z_notlar.txt").exists())
        self.assertFalse(a.state.data["trap_blocked"])

    def test_never_overwrites(self):
        d = Path(tempfile.mkdtemp(dir=TMP))
        (d / guards.TRAP_DIR).mkdir()
        p = d / guards.TRAP_DIR / "Z_notlar.txt"
        p.write_text("benim")
        guards.RansomTrap(Fake(), d).poll()
        self.assertEqual(p.read_text(), "benim")


class DiskTest(unittest.TestCase):
    def files(self, n, ext=".jpg", head=b"\xff\xd8\xff\xe0"):
        """With the real folder listener: n files that already exist."""
        d, a = Path(tempfile.mkdtemp(dir=TMP)), Fake()
        for i in range(n):
            (d / f"f{i}{ext}").write_bytes(head + b"icerik" * 20)
        f = disk.FileWatcher(a, [d])
        f.poll()
        time.sleep(.5)
        return d, a, f

    def poll(self, f):
        time.sleep(.6)
        f.poll()

    def test_content_scrambled(self):
        d, a, f = self.files(8)
        for x in d.iterdir():
            x.write_bytes(b"\x07" + os.urandom(100))
        self.poll(f)
        self.assertEqual([x.title for x in a.raised], ["Belgelerin bozuluyor olabilir!"])
        self.assertEqual(a.barks, [HIGH])
        self.poll(f)
        self.assertEqual(len(a.raised), 1)

    def test_strange_extension(self):
        d, a, f = self.files(12, ".txt", b"yazi")
        for x in list(d.iterdir()):
            x.rename(str(x) + ".qqq")
        self.poll(f)
        self.assertEqual(a.barks, [HIGH])
        self.assertTrue(any(".qqq (12)" in x for x in a.raised[0].facts))

    def test_normal_use_is_silent(self):
        d, a, f = self.files(20)
        for i in range(60):  # copying new files
            (d / f"yeni{i}.jpg").write_bytes(b"\xff\xd8\xff\xe0" + b"a" * 50)
        for i in range(5):  # editing a few photos
            (d / f"f{i}.jpg").write_bytes(b"\xff\xd8\xff\xe0" + b"b" * 50)
        for i in range(60):  # files that aren't documents
            (d / f"kod{i}.py").write_text("x")
            (d / f"kod{i}.py").unlink()
        self.poll(f)
        self.assertEqual(a.raised, [])

    def test_mass_delete_is_medium(self):
        d, a, f = self.files(45)
        for x in list(d.iterdir()):
            x.unlink()
        self.poll(f)
        self.assertEqual([(x.severity, x.title) for x in a.raised], [(MEDIUM, "Kısa sürede çok belge değişti")])

    def test_heavy_writer(self):
        a, now = Fake(), {(1, 0.0): (EDGE, 100), (2, 0.0): (SVC, 9e12)}
        r = disk.WriteWatcher(a, lambda: dict(now))

        def tick():
            r.next = 0
            r.poll()
        tick()
        self.assertEqual(a.raised, [])  # data written earlier doesn't count
        now[(1, 0.0)] = (EDGE, 6e9)
        tick()
        self.assertEqual([x.severity for x in a.raised], [LOW])
        a.state.data["writers_since"] -= 4 * 86400
        now[(2, 0.0)] = (SVC, 9e12 + 6e9)
        tick()
        tick()
        self.assertEqual([x.severity for x in a.raised], [LOW, MEDIUM])

    def test_space_and_health(self):
        a, sp, he = Fake(), {"C:\\": (100e9, 250e9)}, [{"name": "D", "health": 0, "status": "OK"}]
        x = disk.DiskWatcher(a, lambda: dict(sp), lambda: he)
        x.check_space(1e9)
        x.check_health()
        self.assertEqual((a.raised, a.state.data["disk_health"]), ([], "healthy"))
        sp["C:\\"] = (60e9, 250e9)
        x.check_space(1e9 + 1000)
        sp["C:\\"] = (12e9, 250e9)
        x.check_space(1e9 + 8000)
        x.check_space(1e9 + 8300)
        self.assertEqual([i.title for i in a.raised], ["Disk hızla doldu", "Disk dolmak üzere"])
        he[0]["health"] = 2
        x.check_health()
        x.check_health()
        self.assertEqual(a.barks, [MEDIUM, MEDIUM, HIGH])

    def test_health_retried_after_failure(self):
        a, calls = Fake(), []

        def health():
            calls.append(1)
            if len(calls) == 1:
                raise TimeoutError
            return [{"name": "D", "health": 0, "status": "OK"}]
        x = disk.DiskWatcher(a, dict, health)
        self.assertRaises(TimeoutError, x.poll)
        for _ in range(2):  # the first of these tries again; after a success it waits
            x.next = 0.0
            x.poll()
        self.assertEqual((len(calls), a.state.data["disk_health"]), (2, "healthy"))

    def test_event_provider(self):
        h = disk.disk_event_handlers()
        self.assertIsNone(h[55]({"id": 55, "provider": "Microsoft-Windows-Kernel-Processor-Power", "data": {}}))
        self.assertIsNone(h[7]({"id": 7, "provider": "Microsoft-Windows-Hyper-V-VmSwitch", "data": {}}))
        self.assertEqual(h[7]({"id": 7, "provider": "disk", "data": {}}).severity, HIGH)
        self.assertIsNotNone(h[55]({"id": 55, "provider": "Microsoft-Windows-Ntfs", "data": {}}))


class PauseTest(unittest.TestCase):
    def test_protected(self):
        for p in psutil.process_iter(["name"]):
            if (p.info["name"] or "").lower() in ("csrss.exe", "lsass.exe", "services.exe", "svchost.exe", "explorer.exe",
                                                  "msmpeng.exe", "dwm.exe", "winlogon.exe"):
                self.assertFalse(pause.can_pause(p.pid), p.info["name"])
        self.assertFalse(pause.can_pause(os.getpid()))
        self.assertFalse(pause.can_pause(os.getppid()))
        self.assertFalse(pause.can_pause(4))

    def test_pause_and_resume_real_process(self):
        """With a program we start ourselves that keeps writing to a file."""
        out = TMP / f"yaz{time.time_ns()}"
        src = TMP / "yazici.py"
        src.write_text(f"import time\nwhile True:\n    open({str(out)!r},'ab').write(b'x'*1000)\n    time.sleep(.02)\n")
        # The middle process exits, so the writer isn't our child (we never pause our own family).
        import subprocess
        base = getattr(sys, "_base_executable", sys.executable)
        pid = int(subprocess.run([base, "-c", "import subprocess,sys;print(subprocess.Popen([sys.executable,sys.argv[1]],"
                                  "stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).pid)", str(src)],
                                 capture_output=True, text=True, timeout=20).stdout)
        p = psutil.Process(pid)

        def grows():
            before = out.stat().st_size
            time.sleep(.5)
            return out.stat().st_size > before
        try:
            time.sleep(.7)
            self.assertTrue(grows())
            a = Fake()
            with self.assertRaises(pause.PauseError):
                a.pause_process(pid, p.create_time() - 100)  # as if the PID now belonged to another program
            a.pause_process(pid, p.create_time())
            time.sleep(.1)
            self.assertFalse(grows())
            a.state = w.State()  # the dog restarted
            self.assertEqual(len(a.paused_groups()), 1)
            a.resume_process(a.paused_groups()[0])
            self.assertTrue(grows())
            self.assertEqual(a.paused_groups(), [])
        finally:
            p.kill()


class Usb(unittest.TestCase):
    def test_usb(self):
        a, now = Fake(), {"usb-klavye:A": ("USB keyboard", "Eski")}
        u, disk = guards.UsbWatcher(a, lambda: dict(now)), ("USB stick or drive", "Kingston")

        def replug(gone):
            now.pop("usb-disk:B")
            for _ in range(gone):
                u.poll()
            now["usb-disk:B"] = disk
            u.poll()
        u.poll()
        self.assertEqual(a.raised, [])
        self.assertTrue(a.is_trusted("usb-klavye:A"))
        now["usb-disk:B"] = disk
        u.poll()
        self.assertEqual(a.barks, [MEDIUM])
        replug(1)  # brief disconnect on wake-up
        self.assertEqual(len(a.barks), 1)
        replug(3)
        self.assertEqual(len(a.barks), 2)
        a.trust("usb-disk:B", "x")
        replug(3)
        self.assertEqual(len(a.barks), 2)


class Lan(unittest.TestCase):
    def test_lan(self):
        a, real = Fake(), guards.socket.gethostbyaddr

        def no_name(ip):
            raise OSError
        guards.socket.gethostbyaddr = no_name
        try:
            lan = guards.LanWatcher(a)
            lan._scan = lambda: self.fail("ev denmemiş ağ taranmamalı")
            lan.poll()
            a.state.set("home_net", {"gateway": "G", "since": time.time(), "devices": {}})
            lan.compare({"00-11-22-33-44-55": "192.168.1.2"})
            self.assertEqual(a.barks, [])
            a.state.data["home_net"]["since"] -= 90000
            lan.compare({"00-11-22-33-44-55": "192.168.1.9", "02-11-22-33-44-55": "192.168.1.3"})
            self.assertEqual(a.barks, [MEDIUM])
            self.assertIn("telefon", a.raised[-1].comment)
        finally:
            guards.socket.gethostbyaddr = real


class PhoneTest(unittest.TestCase):
    def test_pair_send_encrypt(self):
        token, calls, code, err = "123456789:" + "A" * 35, [], [], []

        def msg(n, text, chat):
            return {"update_id": n, "message": {"text": text, "chat": {"id": chat, "type": "private", "first_name": f"K{chat}"}}}

        def api(t, method, p=None):
            calls.append((method, p))
            if method == "getMe":
                return {"username": "bot"}
            if method == "getUpdates" and p.get("timeout"):
                return [msg(1, "yabancı", 666), msg(2, code[0], 42)]
            return []
        f = TMP / "telegram.json"
        p = phone.Phone(f, "PC", lambda: "Köpük", err.append, api)
        p.send("gitmemeli")
        self.assertTrue(p.q.empty())
        with self.assertRaises(phone.PhoneError):
            p.pair("bozuk", None, None)
        self.assertEqual(p.pair(token, lambda b, c: code.append(c), lambda: False), "K42")
        self.assertNotIn(token, f.read_text())
        q = phone.Phone(f, "PC", lambda: "Köpük", err.append, api)
        self.assertEqual(q.cfg["token"], token)
        q.send_alert(Alert(HIGH, "T", "D", comment="Y"))
        time.sleep(.5)
        sent = [c[1] for c in calls if c[0] == "sendMessage"]
        self.assertEqual({s["chat_id"] for s in sent}, {42})
        self.assertIn("Yorum: Y", sent[-1]["text"])
        q.disconnect()
        self.assertFalse(f.exists())
        self.assertEqual(err, [])


class Supervisor(unittest.TestCase):
    def run_child(self, body, **k):
        log, src = TMP / f"s{time.time_ns()}", TMP / f"c{time.time_ns()}.py"
        src.write_text(f"import sys,time,os\nL={str(log)!r}\nn=len(open(L).readlines()) if os.path.exists(L) else 0\n"
                       f"f=open(L,'a');f.write(' '.join(sys.argv[1:])+'\\n');f.close()\n{body}")
        w.HEARTBEAT.unlink(missing_ok=True)
        w.supervise([sys.executable, str(src)], pause=.5, **k)
        return log.read_text().split("\n")[:-1]

    def test_crash_then_exit(self):
        self.assertEqual(self.run_child("sys.exit(1 if n<2 else 0)"), ["", "--restarted", "--restarted"])

    def test_hang(self):
        self.assertEqual(self.run_child("time.sleep(60 if n<1 else 0)", hang_ticks=4), ["", "--restarted"])


class Analysis(unittest.TestCase):
    def test_paths(self):
        e = analysis.exe_from_command
        self.assertEqual(e(EDGE + " --x"), EDGE)
        self.assertTrue(e("powershell -file x.ps1").lower().endswith("powershell.exe"))
        self.assertTrue(e(r"system32\drivers\ndis.sys").lower().endswith("ndis.sys"))
        self.assertFalse(analysis.inspect("").exists)

    def test_unsigned(self):
        p = TMP / "a b'$(x).exe"
        p.write_bytes(b"MZ")
        i = analysis.inspect(str(p))
        self.assertFalse(i.signed)
        self.assertTrue(i.digest)
        self.assertIn("Dikkat", analysis.file_comment(i))


if __name__ == "__main__":
    unittest.main()
