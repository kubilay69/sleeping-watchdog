"""English texts, keyed by the Turkish source string. {0}, {1}... are filled in at run time."""

EN = {
    # --- severity ---
    "YÜKSEK": "HIGH", "ORTA": "MEDIUM", "BİLGİ": "INFO",

    # --- advice, matched by title ---
    "Her şey çalışıyor. Yapman gereken bir şey yok.": "Everything works. Nothing to do.",
    "Bunu sen yapmadıysan ciddi: hemen Wi-Fi'ı kapat, şifreni değiştir ve Ayarlar > Sistem > Uzak Masaüstü'nden RDP'yi kapat.":
        "If this wasn't you, it's serious: turn off Wi-Fi now, change your password, and turn off Remote Desktop in Settings > System > Remote Desktop.",
    "Biri ağ üzerinden şifreni deniyor. Tek seferlikse önemsiz olabilir. Tekrarlanıyorsa hangi ağda olduğuna bak (kafe, otel gibi ortak ağlar risklidir).":
        "Someone is trying your password over the network. Once may mean nothing. If it keeps happening, check which network you're on (shared ones like cafés and hotels are risky).",
    "Şifreyi sen yanlış girdiysen sorun yok. Girmediysen biri bilgisayarının başında şifre deniyor olabilir.":
        "If you mistyped your password, all is well. If not, someone may be at your PC guessing it.",
    "Biri ağdan bilgisayarındaki paylaşımlara bağlandı. Tanıdığın bir cihaz (diğer bilgisayarın, NAS) değilse şifreni değiştir ve dosya paylaşımını kapat.":
        "Someone connected to this PC's shared files over the network. If it isn't a device you know (another PC, a NAS), change your password and turn off file sharing.",
    "Bu hesabı sen açmadıysan çok ciddi. Ayarlar > Hesaplar > Diğer kullanıcılar'a bak ve hemen yardım al.":
        "If you didn't create this account, it's very serious. Check Settings > Accounts > Other users and get help right away.",
    "Sen yapmadıysan ciddi: biri kendine yönetici yetkisi veriyor olabilir.":
        "If this wasn't you, it's serious: someone may be giving themselves administrator rights.",
    "Sen silmediysen Ayarlar > Hesaplar'dan kontrol et.": "If you didn't delete it, check Settings > Accounts.",
    "Çok fazla yanlış şifre girildi. Sen değilsen biri şifre deniyor olabilir.":
        "Too many wrong passwords were entered. If it wasn't you, someone may be guessing.",
    "Sen silmediysen çok ciddi: saldırganlar izlerini silmek için bunu yapar.":
        "If you didn't clear it, it's very serious: attackers do this to cover their tracks.",
    "Az önce bir program kurduysan veya güncellediysen normaldir. Adını tanımıyorsan internette arat ya da bana sor.":
        "Normal if you just installed or updated a program. If you don't recognize the name, look it up.",
    "Sen kapatmadıysan ciddi: Windows Güvenliği > Virüs ve tehdit koruması'ndan tekrar aç.":
        "If you didn't turn it off, it's serious: turn it back on in Windows Security > Virus & threat protection.",
    "Sen kapatmadıysan Windows Güvenliği'nden tekrar aç.": "If you didn't turn it off, turn it back on in Windows Security.",
    "Bir program Defender'ı kapatmaya çalıştı ve engellendi. Son zamanlarda ne kurduğuna bak.":
        "Something tried to turn off Defender and was blocked. Think about what you installed recently.",
    "Defender genelde tehdidi kendisi temizler. Ayrıntı için Windows Güvenliği > Virüs ve tehdit koruması > Koruma geçmişi'ne bak.":
        "Defender usually cleans up by itself. For details, see Windows Security > Virus & threat protection > Protection history.",
    "Defender şüpheli bir hareketi engelledi. Genelde ek bir şey yapman gerekmez.":
        "Defender blocked something suspicious. You usually don't need to do anything else.",
    "Windows Güvenliği > Güvenlik duvarı ve ağ koruması'ndan tekrar aç.":
        "Turn it back on in Windows Security > Firewall & network protection.",
    "Kullanmıyorsan Ayarlar > Sistem > Uzak Masaüstü'nden kapat.":
        "If you don't use it, turn it off in Settings > System > Remote Desktop.",
    "Bu bağlantıyı tanımıyorsan Wi-Fi'ı kapat ve yardım al.": "If you don't recognize this connection, turn off Wi-Fi and get help.",
    "Oyunlar, Spotify, geliştirme araçları gibi programlar bunu yapar. Programı tanıyorsan sorun yok.":
        "Games, Spotify and developer tools do this. If you know the program, all is well.",
    "Yeni kurduğun bir programsa normaldir. Tanımıyorsan Görev Yöneticisi > Başlangıç uygulamaları'ndan kapat.":
        "Normal for a program you just installed. If you don't recognize it, disable it in Task Manager > Startup apps.",
    "Az önce bir program kurduysan veya güncellediysen normaldir. Tanımıyorsan Görev Zamanlayıcı'yı açıp görevi devre dışı bırak ve araştır.":
        "Normal if you just installed or updated a program. If you don't recognize it, open Task Scheduler, disable the task and look into it.",
    "Bir program güncellendiyse normaldir. Yeni komutu tanımıyorsan araştır.":
        "Normal after a program update. If you don't recognize the new command, look into it.",
    "Klasöre sen dokunmadıysan acele et: Wi-Fi'ı kapat, takılı harici diskleri çıkar, belgelerinin açılıp açılmadığına bak. Açılmıyorlarsa bilgisayarı kapat ve yardım al.":
        "If you didn't touch the folder, act fast: turn off Wi-Fi, unplug external drives, and check that your documents still open. If they don't, shut down the PC and get help.",
    "Kendin taktıysan \"Bunu tanıyorum\"a bas, bir daha havlamam. Takmadıysan aygıtı çıkar.":
        "If you plugged it in, click \"I know this one\" and I won't bark at it again. If you didn't, unplug it.",
    "Evdekilere yeni bir cihaz bağlayıp bağlamadıklarını sor.": "Ask the people at home whether they connected a new device.",
    "Bir kez olduysa önemli değil. Sık oluyorsa errors.log dosyasına bakmak gerekir.":
        "Once is nothing to worry about. If it happens often, check errors.log.",
    "Acele et: Wi-Fi'ı kapat, harici diskleri çıkar, birkaç belgeni açmayı dene. Açılmıyorlarsa bilgisayarı kapat ve yardım al.":
        "Act fast: turn off Wi-Fi, unplug external drives, and try opening a few documents. If they won't open, shut down the PC and get help.",
    "O sırada dosya taşıyor, siliyor veya eşitliyorsan sorun yok. Değilse yukarıdaki klasörlerde birkaç dosyayı açıp sağlam olduklarına bak.":
        "If you were moving, deleting or syncing files, all is well. If not, open a few files in the folders above and check that they're intact.",
    "Programı tanıyorsan ve bir şey indiriyor ya da işliyorsa sorun yok.":
        "If you know the program and it's downloading or processing something, all is well.",
    "Ayarlar > Sistem > Depolama'dan yeri neyin kapladığına bak.": "See what's using the space in Settings > System > Storage.",
    "Ayarlar > Sistem > Depolama'dan gereksiz dosyaları temizle.": "Clean up files you don't need in Settings > System > Storage.",
    "Önemli dosyalarını hemen yedekle, sonra diski kontrol ettir.": "Back up your important files now, then have the drive checked.",
    "Aşağıda DİKKAT yazan bir satır yoksa yapman gereken bir şey yok.": "Unless a line says ATTENTION, there's nothing to do.",
    "Tanımadığın bir şeyse bana sor.": "If you don't recognize it, look into it.",
    "Bilgisayar dışarıdan bağlantı kabul etmeye başladı. Sen açmadıysan araştır.":
        "This PC started accepting outside connections. If you didn't turn this on, look into it.",

    # --- general comments ---
    "Biri şifreni bilerek giriş yaptı. Bu sen değilsen şifren ele geçmiş demektir.":
        "Whoever logged in knew your password. If it wasn't you, your password has been stolen.",
    "Giriş başarısız oldu, yani içeri giremediler. Adres 192.168 veya 10 ile başlıyorsa kaynak büyük olasılıkla kendi ağındaki bir cihazdır.":
        "The login failed, so they didn't get in. If the address starts with 192.168 or 10, it's most likely a device on your own network.",
    "Doğru şifreyle girilmiş. Evdeki başka bir bilgisayar veya NAS bunu sık yapar.":
        "The correct password was used. Another PC or a NAS at home often does this.",
    "Bazı programlar kurulurken kendi hesabını açar. Az önce bir şey kurmadıysan şüphelidir.":
        "Some programs create their own account during setup. If you didn't just install something, it's suspicious.",
    "Bazı kurulumlar bunu yapar (Köpük de günlükleri okuyabilmek için 'Event Log Readers' grubunu kullanır). Yönetici grubuna ekleme ise çok daha ciddidir.":
        "Some installers do this (I use the 'Event Log Readers' group myself to read the logs). Being added to the Administrators group is far more serious.",
    "Tek başına tehlikeli değil; önemli olan bunu senin bilerek yapmış olman.":
        "Not dangerous by itself; what matters is that you did it on purpose.",
    "Windows art arda yanlış şifre yüzünden hesabı koruma amacıyla kilitledi.":
        "Windows locked the account to protect it after repeated wrong passwords.",
    "Bu kendiliğinden olmaz; birinin veya bir temizlik programının yapması gerekir.":
        "This doesn't happen by itself; a person or a cleanup program has to do it.",
    "Başka bir antivirüs kurduysan Defender kendini kapatır; bu normaldir. Kurmadıysan bilgisayarın şu an korumasız olabilir.":
        "Defender turns itself off when you install another antivirus, which is normal. If you didn't, your PC may be unprotected right now.",
    "Koruma işini yaptı. Yine de bunu neyin denediğini bulmak gerekir.":
        "The protection did its job. It's still worth finding out what tried this.",
    "Defender harekete geçti. Koruma geçmişinde sonucun başarılı olduğuna bak.":
        "Defender took action. Check in Protection history that it succeeded.",
    "Windows bu olayı kaydetti; ayrıntısı ve son durumu Koruma geçmişi'nde görünür.":
        "Windows recorded this event; Protection history shows the details and current status.",
    "İşlem engellendi, yani büyük olasılıkla zarar vermedi.": "The action was blocked, so it most likely did no harm.",
    "Windows kimin kapattığını buraya bildirmiyor. Bazı antivirüsler kendi duvarını kullanmak için bunu kapatır.":
        "Windows doesn't say here who turned it off. Some antivirus programs do it to use their own firewall.",
    "Açık olması saldırı olduğu anlamına gelmez, ama kullanmıyorsan gereksiz bir kapıdır.":
        "Being on doesn't mean you're under attack, but if you don't use it, it's an unnecessary open door.",

    # --- programs and signatures ---
    "Program: Windows çekirdeği (System)": "Program: Windows kernel (System)",
    "Bunu Windows'un kendisi yönetiyor.": "Windows itself manages this.",
    "Programın ayrıntılarını okuyamadım.": "I couldn't read the program's details.",
    "Program kapanmış veya erişime kapalı, bu yüzden güvenli olup olmadığını söyleyemem.":
        "The program has closed or can't be accessed, so I can't tell whether it's safe.",
    "Başlatan: {0}": "Started by: {0}",
    "bilinmeyen": "unknown",
    "Program: Windows bildirmedi": "Program: not reported by Windows",
    "Dosya: {0} (bulunamadı veya okunamıyor)": "File: {0} (missing or unreadable)",
    "geçerli — {0}": "valid — {0}",
    "yok": "none",
    "BOZUK — dosya imzalandıktan sonra değiştirilmiş": "BROKEN — the file was changed after it was signed",
    "kontrol edilemedi": "could not be checked",
    "doğrulanamadı ({0})": "could not be verified ({0})",
    "Dosya: {0}": "File: {0}",
    "İmza: {0}": "Signature: {0}",
    "Dosya tarihi: {0:%d.%m.%Y %H:%M}": "File date: {0:%Y-%m-%d %H:%M}",
    "Programın dosyasına ulaşamadım, bu yüzden güvenli olup olmadığını söyleyemem.":
        "I couldn't reach the program's file, so I can't tell whether it's safe.",
    "Ciddiye al: bu dosya imzalandıktan sonra değiştirilmiş. Normal programlarda bu olmaz.":
        "Take this seriously: the file was changed after it was signed. That doesn't happen with normal programs.",
    "{0} başka komutları çalıştıran genel bir araç. Kendisi zararsız olsa da asıl önemli olan ona ne çalıştırttıkları; yukarıdaki komutu tanımıyorsan araştır.":
        "{0} is a general tool that runs other commands. The tool itself is harmless; what matters is what it was told to run. If you don't recognize the command above, look into it.",
    "Büyük olasılıkla normal: program {0} tarafından imzalanmış. İmza, programı kimin yaptığını gösterir; bu adı tanımıyorsan yine de araştır.":
        "Most likely normal: the program is signed by {0}. A signature shows who made it; if you don't know that name, look into it anyway.",
    "Programın imzasını kontrol edemedim, bu yüzden güvenli olup olmadığını söyleyemem.":
        "I couldn't check the program's signature, so I can't tell whether it's safe.",
    "Dikkat: program imzasız ve herhangi bir programın dosya bırakabileceği bir klasörde. Az önce sen kurmadıysan ciddiye al ve Defender ile tarat.":
        "Careful: the program is unsigned and sits in a folder where any program can drop files. If you didn't just install it, take it seriously and scan it with Defender.",
    "Program imzasız. Küçük ve ücretsiz programlarda bu normal olabilir, ama kimin yaptığını doğrulayamadım. Sen kurmadıysan araştır.":
        "The program is unsigned. That can be normal for small, free programs, but I couldn't confirm who made it. If you didn't install it, look into it.",

    # --- logins ---
    "Uzak Masaüstü (RDP)": "Remote Desktop (RDP)",
    "yerel": "local", "ağ": "network", "kilit açma": "unlock", "ağ (düz metin)": "network (plain text)",
    "uzak masaüstü": "remote desktop", "önbellekli": "cached",
    "şifre yanlış": "wrong password", "böyle bir kullanıcı yok": "no such user", "hesap kilitli": "account locked",
    "hesap devre dışı": "account disabled", "şifrenin süresi dolmuş": "password expired",
    "şifre değiştirilmeli": "password must be changed", "izin verilen saatlerin dışında": "outside allowed hours",
    "hesabın süresi dolmuş": "account expired",
    "Edge WebView2 (başka programların içindeki tarayıcı)": "Edge WebView2 (the browser inside other programs)",
    "Windows oturum açma ekranı/servisi": "Windows sign-in screen/service",
    "Windows kilit ekranı": "Windows lock screen", "Windows oturum açma": "Windows sign-in",
    "Yönetici izni (UAC) penceresi": "Administrator permission (UAC) prompt",
    "program bildirilmedi": "program not reported",
    "Kaynak: {0} — {1} deneme": "Source: {0} — {1} attempts",
    " (ve {0} tane daha)": " (and {0} more)",
    "Başlatan: bulunamadı (program çoktan kapanmış)": "Started by: unknown (the program has already closed)",
    "Çalışma şekli: görünmez pencere (headless)": "Mode: invisible window (headless)",
    "Sebep: {0} · Giriş türü: {1}": "Reason: {0} · Login type: {1}",
    "Saatler: ": "Times: ",
    " Tarayıcı görünmez pencereyle açılmış; bunu genelde bir betik veya otomasyon aracı yapar.":
        " The browser was opened with an invisible window, which is usually done by a script or automation tool.",
    "Acil bir şey yok. Bu sırada bir betik, test ya da yapay zekâ aracı tarayıcı açıyorsa sebebi odur. Böyle bir şey çalıştırmadıysan tarayıcıyı neyin açtığını araştır.":
        "Nothing urgent. If a script, test or AI tool was opening browsers at the time, that's the cause. If you weren't running anything like that, find out what opened the browser.",
    "Büyük olasılıkla zararsız. Denemeleri klavyedeki biri değil, {0} yaptı. Bu tarayıcılar yeni bir profille açılırken Windows şifren boş mu diye bakar; şifren olduğu için Windows bunu 'yanlış şifre' diye kaydeder.{1}":
        "Most likely harmless. {0} made these attempts, not someone at the keyboard. When these browsers start with a new profile, they check whether your Windows password is blank; since you have one, Windows records it as a wrong password.{1}",
    "Denemeler Windows'un kendi giriş veya izin ekranından geldi; yani şifreyi büyük olasılıkla bilgisayarın başındaki biri yazdı. Yukarıdaki saatlerde sen değilsen dikkate al.":
        "The attempts came from Windows' own sign-in or permission screen, so most likely someone at the PC typed them. If it wasn't you at the times above, pay attention.",
    "Kayıtlı ağ sürücülerini ve Kimlik Bilgileri Yöneticisi'ndeki eski şifreleri kontrol et.":
        "Check your mapped network drives and old passwords in Credential Manager.",
    "Windows hangi programın denediğini bildirmedi. Deneme bu bilgisayarın içinden geldi; eski bir şifreyi hatırlayan bir ağ sürücüsü veya program olabilir, ama kesin değil.":
        "Windows didn't say which program tried. The attempt came from inside this PC; it may be a network drive or program using an old password, but that's not certain.",
    "Bu programı tanımıyorsan ciddiye al: dosya yolunu kontrol et ve Defender ile tarat.":
        "If you don't recognize this program, take it seriously: check where the file is and scan it with Defender.",
    "Şifreyi bir program denedi: {0}. Eski bir şifreyi kullanan normal bir program da olabilir, şifreni tahmin etmeye çalışan zararlı bir program da.":
        "A program tried the password: {0}. It could be a normal program using an old password, or a malicious one trying to guess yours.",
    "Denemeler birden fazla kaynaktan geldi, bu yüzden hepsine birden zararsız denemez. Yukarıdaki kaynaklara tek tek bak.":
        "The attempts came from more than one source, so I can't call them all harmless. Check each source above.",
    "Art arda yanlış şifre girişi": "Repeated wrong passwords",
    "Son 10 dakikada {0} başarısız giriş (kullanıcı: {1}). Kaynak: {2}.": "{0} failed logins in the last 10 minutes (user: {1}). Source: {2}.",
    "Yanlış şifre denemesi: {0}": "Wrong password attempts: {0}",
    "Uzaktan giriş denemesi başarısız": "Failed remote login attempt",
    "{0} adresi '{1}' hesabıyla girmeyi denedi ({2}).": "{0} tried to log in as '{1}' ({2}).",
    "Uzak masaüstü oturumu açıldı!": "Remote Desktop session opened!",
    "'{0}' hesabıyla {1} adresinden RDP bağlantısı.": "RDP connection as '{0}' from {1}.",
    "Ağ üzerinden oturum açıldı": "Login over the network",
    "'{0}' hesabıyla {1} adresinden ({2}) giriş.": "Login as '{0}' from {1} ({2}).",
    "Ağdan giriş: {0}, {1}": "Network login: {0}, {1}",
    "Bilgisayar adı: {0}": "Computer name: {0}", "bildirmedi": "not reported", "bildirilmedi": "not reported",
    "Adres: {0}": "Address: {0}", "Hesap: {0}": "Account: {0}",
    "Yeni kullanıcı hesabı oluşturuldu": "New user account created",
    "Hesap: {0} — oluşturan: {1}": "Account: {0} — created by: {1}",
    "Kullanıcı hesabı silindi": "User account deleted",
    "Hesap: {0} — silen: {1}": "Account: {0} — deleted by: {1}",
    " (Windows'un kendisi veya bir servis)": " (Windows itself or a service)",
    "İşlemi yapan: {0}\\{1}{2}": "Done by: {0}\\{1}{2}",
    "Bir hesap yerel gruba eklendi": "An account was added to a local group",
    "{0} → '{1}' grubu": "{0} → group '{1}'",
    "Hesap kilitlendi": "Account locked",
    "'{0}' çok fazla yanlış şifre yüzünden kilitlendi.": "'{0}' was locked after too many wrong passwords.",
    "Güvenlik günlüğü silindi!": "Security log cleared!",
    "Silen: {0}. Saldırganlar izlerini böyle siler.": "Cleared by: {0}. Attackers do this to hide their tracks.",

    # --- services, Defender ---
    "Çalıştığı hesap: {0}": "Runs as: {0}", "Başlama şekli: {0}": "Start type: {0}",
    "Servis yeniden kuruldu (güncelleme)": "Service reinstalled (update)",
    "Yeni Windows servisi kuruldu": "New Windows service installed",
    "Sistem günlüğü silindi!": "System log cleared!",
    "Olay günlüklerinin silinmesi şüphelidir.": "Clearing event logs is suspicious.",
    "Önem": "Severity", "Tür": "Type", "Program": "Program", "Yer": "Location", "Kullanıcı": "User",
    "Yapılan işlem": "Action taken", "Sonuç": "Result", "Tehdit: {0}": "Threat: {0}",
    "Defender bir dosya değil, çalıştırılmak istenen bir komutu şüpheli buldu. Bunu tehdidin adına değil, komutu neyin çalıştırdığına bakarak değerlendir.":
        "Defender flagged a command that was about to run, not a file. Judge it by what ran the command, not by the threat's name.",
    " Komutta Claude Code izi var: o sırada Claude ile çalışıyorsan yanlış alarm olabilir. Çalışmıyorsan ciddiye al.":
        " The command has traces of Claude Code: if you were working with Claude at the time, it may be a false alarm. If not, take it seriously.",
    "{0} — bir komut satırında": "{0} — in a command line",
    "Defender zararlı yazılım buldu": "Defender found malware",
    "Defender şüpheli davranış tespit etti": "Defender detected suspicious behaviour",
    "Defender tehdit tespit etti": "Defender detected a threat",
    "Defender tehdide müdahale etti": "Defender acted on a threat",
    "Saldırı yüzeyi kuralı bir işlemi engelledi": "An attack surface rule blocked an action",
    "Defender gerçek zamanlı koruma KAPATILDI": "Defender real-time protection was TURNED OFF",
    "Defender casus yazılım taraması kapatıldı": "Defender spyware scanning was turned off",
    "Defender virüs taraması kapatıldı": "Defender virus scanning was turned off",
    "Defender ayarlarını değiştirme girişimi engellendi": "An attempt to change Defender settings was blocked",
    "Tamper Protection bir değişikliği engelledi.": "Tamper Protection blocked a change.",

    # --- network and system ---
    "Yeni bir program dışarıya port açtı": "A new program opened a port",
    "{0} (PID {1}) {2} numaralı portu dinlemeye başladı.": "{0} (PID {1}) started listening on port {2}.",
    " Adres kendi ağından.": " The address is on your own network.",
    " Adres internetten geliyor; bu daha ciddi.": " The address is on the internet, which is more serious.",
    "Dışarıdan bağlantı: {0}": "Inbound connection: {0}",
    "{0} adresi bilgisayarının {1} portuna bağlandı ({2}).": "{0} connected to port {1} on this PC ({2}).",
    "Bağlanan: {0}:{1}": "Connected from: {0}:{1}",
    "{0} bağlantısı: {1}": "{0} connection: {1}",
    " Windows, yeni bir ağa bağlanınca bu portu kendiliğinden açar.": " Windows opens this port by itself when you join a new network.",
    "{0} portu açıldı": "{0} port opened",
    "Bilgisayar artık {0} portundan bağlantı kabul ediyor.": "This PC now accepts connections on port {0}.",
    "Başlangıç klasörü": "Startup folder",
    "Etki alanı": "Domain", "Özel": "Private", "Ortak": "Public",
    "Bu bir kısayol; hangi programı açtığını görmek için sağ tıklayıp Özellikler'e bak.":
        "This is a shortcut; right-click it and choose Properties to see which program it opens.",
    "Yer: {0}": "Location: {0}",
    "Açılış programı: {0}": "Startup program: {0}",
    "Windows Güvenlik Duvarı kapalı ({0} ağ)": "Windows Firewall is off ({0} network)",
    "Güvenlik duvarı bu ağ profili için devre dışı.": "The firewall is disabled for this network profile.",
    "Uzak Masaüstü (RDP) açık": "Remote Desktop (RDP) is on",
    "Bu bilgisayara uzaktan bağlanılabilir. Kullanmıyorsan kapatman önerilir.":
        "This PC accepts remote connections. If you don't use this, it's best to turn it off.",
    "Açılışa yeni program eklendi": "New startup program added",
    "Açılış programı değiştirildi": "Startup program changed",

    # --- watcher names ---
    "Güvenlik günlüğü": "Security log", "Sistem günlüğü": "System log", "Defender günlüğü": "Defender log",
    "Ağ bağlantıları": "Network connections", "Sistem ayarları": "System settings",
    "Zamanlanmış görevler": "Scheduled tasks", "Fidye yazılımı tuzağı": "Ransomware trap", "USB aygıtları": "USB devices",
    "Ev ağı": "Home network", "Belge değişiklikleri": "Document changes", "Diske yazma": "Disk writes", "Disk durumu": "Disk status",

    # --- windows ---
    "{0} — Uyarılar": "{0} — Alerts",
    "  Tamam, gördüm — {0} uyusun  ": "  Got it — let {0} sleep  ",
    "Günlük dosyasını aç": "Open log file",
    "Ayarlar": "Settings",
    "{0}: {1} yeni uyarı var, aşağıda": "{0}: {1} new alert(s) below",
    "Her şey sakin. {0} uyuyor.": "All quiet. {0} is asleep.",
    "Henüz hiç uyarı yok.\n{0} mışıl mışıl uyuyor.": "No alerts yet.\n{0} is fast asleep.",
    "⏸ Duraklatıldı: {0} (PID {1})   ": "⏸ Paused: {0} (PID {1})   ",
    "Devam ettir": "Resume",
    "{0:%d.%m.%Y %H:%M:%S}": "{0:%Y-%m-%d %H:%M:%S}",
    "   (yeni)": "   (new)",
    "Ne yapmalıyım? ": "What should I do? ",
    "Yorum: ": "In short: ", "Yorum: {0}": "In short: {0}", "\n\nYorum: {0}": "\n\nIn short: {0}",
    "Duraklat: {0} (PID {1})": "Pause: {0} (PID {1})",
    "✓ Tanıdık: bunun için artık havlamam.\n": "✓ Known: I won't bark at this any more.\n",
    "Bunu tanıyorum": "I know this one",
    "Hoş geldin": "Welcome",
    "Yeni köpeğin geldi!": "Your new dog is here!",
    "Merhaba! Bilgisayarının yeni bekçi köpeğiyim.": "Hi! I'm your PC's new watchdog.",
    "Görev çubuğunda uyurum, şüpheli bir şey olursa havlarım.\nBana ne isim verirsin? Kendi köpeğinin adı da olur.":
        "I nap in the tray and bark when something looks wrong.\nWhat will you call me? Your own dog's name is perfect.",
    "Kaydedemedim: {0}": "Couldn't save: {0}",
    "  Nöbete başla  ": "  Start guarding  ",
    "Tanıdıklar": "Known things", "Tanıdıklar…": "Known things…",
    "Bunlar için havlamam, sadece günlüğe yazarım.": "I don't bark at these, I only log them.",
    "Seçileni listeden çıkar (yeniden havla)": "Remove selected (bark again)",
    "Telefona bildirim": "Phone notifications",
    "Açık. YÜKSEK uyarılar Telegram ile şu kişiye gidiyor: {0}": "On. HIGH alerts are sent by Telegram to: {0}",
    "Bağlantıyı kes": "Disconnect",
    "Bu bilgisayardaki YÜKSEK uyarılar Telegram ile telefonuna gelir.\n\n1. Telegram'da @BotFather'a /newbot yaz ve bir bot oluştur.\n2. Verdiği bot anahtarını aşağıya yapıştır ve Bağlan'a bas.\n\nGönderilenler: bilgisayarın adı, uyarının başlığı, kısa açıklaması ve yorumu. Bunların içinde kullanıcı adı, program adı veya IP adresi olabilir ve Telegram'ın sunucularından geçer.\nBu bilgisayarı başkası kullanıyorsa ona haber ver. Ayarın açık olduğu sağ tık menüsünde görünür.":
        "HIGH alerts from this PC are sent to your phone by Telegram.\n\n1. In Telegram, send /newbot to @BotFather and create a bot.\n2. Paste the bot token it gives you below and click Connect.\n\nWhat is sent: the PC's name and the alert's title, short description and comment. These may contain a user name, program name or IP address, and they pass through Telegram's servers.\nIf someone else uses this PC, let them know. The right-click menu shows that this is on.",
    "Telegram'da @{0} botunu aç, Başlat'a bas ve şu kodu gönder:\n\n{1}\n\nBekliyorum…":
        "In Telegram, open @{0}, press Start and send this code:\n\n{1}\n\nWaiting…",
    "Bağlandı: {0}. Deneme mesajı gönderildi.": "Connected: {0}. A test message was sent.",
    "Beklenmeyen bir hata oldu; errors.log dosyasına yazdım.": "Something unexpected went wrong; I wrote it to errors.log.",
    "Bağlan": "Connect",
    "{0} — her şey sakin": "{0} — all quiet",
    "Ayarlar değiştirildi": "Settings changed",
    "açık": "on", "kapalı": "off",
    "Merhaba, ben {0}!": "Hi, I'm {0}!",
    "Nöbetteyim. Şüpheli bir şey olursa havlarım.": "I'm on guard. I'll bark if something looks wrong.",
    "Program duraklatıldı": "Program paused", "Program devam ettirildi": "Program resumed",
    "Bazı parçaları devam ettiremedim: ": "I couldn't resume some parts: ",
    "{0} — {1} uyarı! Görmek için tıkla": "{0} — {1} alert(s)! Click to see",
    "{0} iyi değil: {1} izlenemiyor": "{0} isn't well: can't watch {1}",
    "{0}\nAyrıntı için {1} simgesine tıkla.": "{0}\nClick {1}'s icon for details.",
    "{0} yeni uyarı": "{0} new alerts",
    "{0}\nHepsini görmek için {1} simgesine tıkla.": "{0}\nClick {1}'s icon to see them all.",
    "Yönetici yetkisi yok": "No administrator rights",
    "Güvenlik günlüğü izlenemiyor. Tam koruma için install.ps1 ile kur.":
        "I can't watch the security log. Install with install.ps1 for full protection.",
    "Watchdog başladı": "Watchdog started", "yönetici={0}": "admin={0}",
    "Köpek yeniden başlatıldı": "The dog was restarted",
    "{0} beklenmedik şekilde durmuştu; şimdi yine nöbette.": "{0} had stopped unexpectedly and is now back on guard.",
    "Büyük olasılıkla bir program hatası. Ama bazı zararlı programlar da güvenlik araçlarını kapatmaya çalışır; aynı saatlerde başka uyarı varsa dikkat et.":
        "Most likely a bug. But some malware also tries to shut down security tools, so take care if there were other alerts around the same time.",
    "Nöbetçi düzeldi": "Watcher recovered", "Nöbetçi çalışmıyor": "Watcher not working",
    "{0} okunamıyor: {1}": "can't read {0}: {1}",

    # --- weekly report ---
    "Haftalık özet": "Weekly report",
    "{0} kez: {1}": "{0}×: {1}",
    "Defender: durumu okunamadı": "Defender: status could not be read",
    "Defender: açık (tanımlar {0} günlük)": "Defender: on (definitions {0} day(s) old)",
    "Defender'ın virüs tanımları eski.": "Defender's virus definitions are out of date.",
    "Defender'ın gerçek zamanlı koruması kapalı (başka antivirüs kullanıyorsan normal).":
        "Defender's real-time protection is off (normal if you use another antivirus).",
    "Güvenlik duvarı kapalı: {0} ağ.": "Firewall is off: {0} network.",
    "Güvenlik duvarı: açık": "Firewall: on",
    "Windows en son {0} gün önce güncelleme kurdu": "Windows last installed updates {0} day(s) ago",
    "Windows uzun süredir güncelleme kurmamış.": "Windows hasn't installed updates for a long time.",
    "Windows güncellemeleri: durumu okunamadı": "Windows updates: status could not be read",
    "Windows bir diskin sağlıklı olmadığını bildiriyor; yedek al.": "Windows reports that a drive is unhealthy; make a backup.",
    "Disk sağlığı: {0}": "Disk health: {0}", "sağlıklı": "healthy", "sorunlu": "problem", "bilinmiyor": "unknown",
    "{0} sürücüsünde {1:.0f} GB boş (%{2:.0f})": "{0} has {1:.0f} GB free ({2:.0f}%)",
    "{0} şunları izleyemiyor: {1}.": "{0} can't watch: {1}.",
    "DİKKAT: {0}": "ATTENTION: {0}",
    "Yukarıda DİKKAT yazan konulara bakmanı öneririm.": "I suggest looking at the ATTENTION lines above.",
    "Bu hafta YÜKSEK uyarı var; hepsini tanıdığından emin ol.": "There were HIGH alerts this week; make sure you recognize them all.",
    "Sakin bir hafta. Dikkat gerektiren bir şey görmedim.": "A quiet week. I saw nothing that needs attention.",
    "Son 7 günde {0} yüksek, {1} orta uyarı.": "Last 7 days: {0} high, {1} medium alerts.",

    # --- tray menu ---
    "Ev ağı izlenmiyor": "Home network not watched",
    "Ağa katılan cihazlara artık bakmıyorum.": "I no longer look for new devices.",
    "Bu ağ evin olarak kaydedildi": "Saved as your home network",
    "İlk 24 saat cihazları tanıyacağım, sonra yenilerini haber vereceğim.":
        "I'll learn your devices for the first 24 hours, then tell you about new ones.",
    "Ağ bulunamadı": "No network found",
    "Önce evdeki Wi-Fi'a bağlan, sonra yeniden dene.": "Connect to your home Wi-Fi first, then try again.",
    "Durum: {0}": "Status: {0}", "ALARM — ": "ALERT — ", " uyarı": " alert(s)", "uyuyor 💤": "asleep 💤",
    "Uyarıları göster": "Show alerts",
    "{0} uyusun (uyarıları gördüm)": "Let {0} sleep (I've seen the alerts)",
    "Haftalık özeti şimdi göster": "Show weekly report now",
    "Ayarlar…": "Settings…",
    "Bu ağ evim, yeni cihazları haber ver": "This is my home network, report new devices",
    "Telefona bildirim: açık ({0})": "Phone notifications: on ({0})",
    "Telefona bildirim: kapalı…": "Phone notifications: off…",
    "Gece sessiz modu ({0}:00–{1}:00)": "Quiet at night ({0}:00–{1}:00)",
    "YÜKSEK uyarıda ses kapalı olsa da havla": "Bark at HIGH alerts even when muted",
    "Sesi aç": "Unmute", "1 saat sessize al": "Mute for 1 hour",
    "Test alarmı": "Test alarm", "Çıkış": "Exit",
    "Hav hav! Ben {0}, nöbetteyim.": "Woof woof! I'm {0}, on guard.",

    # --- scheduled tasks ---
    "oturum açılınca": "at sign-in", "bilgisayar açılınca": "at startup", "belirli saatte": "at a set time",
    "düzenli aralıklarla": "on a schedule", "kaydedilir kaydedilmez": "as soon as it is registered",
    "bilgisayar boştayken": "when the PC is idle", "bir olay olunca": "when an event occurs",
    "kilit açılınca/kapanınca": "on lock/unlock",
    "elle veya başka bir program tarafından": "manually or by another program",
    "Görev: {0}": "Task: {0}", "Komut: {0}": "Command: {0}", "Ne zaman çalışır: {0}": "Runs: {0}",
    "Yetki: yönetici": "Rights: administrator",
    "Yazar (görevin kendi beyanı): {0}": "Author (as claimed by the task): {0}",
    "Görev bir program yerine bir Windows bileşeni (COM) çalıştırıyor; ne yaptığını buradan göremiyorum.":
        "The task runs a Windows component (COM) instead of a program; I can't see from here what it does.",
    "Yeni zamanlanmış görev": "New scheduled task",
    "Zamanlanmış görev değiştirildi": "Scheduled task changed",

    # --- ransomware trap ---
    "{0} (PID {1}, {2:.1f} MB/sn)": "{0} (PID {1}, {2:.1f} MB/s)",
    "belirgin bir program yok": "no obvious program",
    "{0}: içeriği değişti": "{0}: content changed",
    "{0}: silindi veya adı değişti": "{0}: deleted or renamed",
    "Klasör: {0}": "Folder: {0}",
    "Klasördeki yeni dosyalar: ": "New files in the folder: ",
    "Şu an diske en çok yazanlar (suçlu oldukları anlamına gelmez): ": "Writing most to disk right now (doesn't mean they're guilty): ",
    "Şu an diske en çok yazanlar (suçlu oldukları anlamına gelmez): {0}": "Writing most to disk right now (doesn't mean they're guilty): {0}",
    "Fidye yazılımı tuzağına dokunuldu!": "Something touched the ransomware trap!",
    "{0} tuzak dosyası değişti veya silindi.": "{0} decoy file(s) changed or deleted.",
    "Bu dosyalara normalde kimse dokunmaz. Sen veya evden biri klasörü sildiyse ya da taşıdıysa sorun yok. Değilse bir program şu anda belgelerini şifreliyor olabilir.":
        "Nobody normally touches these files. If you or someone at home deleted or moved the folder, all is well. If not, a program may be encrypting your documents right now.",

    # --- USB ---
    "USB bellek veya disk": "USB stick or drive", "USB klavye": "USB keyboard", "USB ağ bağdaştırıcısı": "USB network adapter",
    "Telefon, kamera veya taşınabilir aygıt": "Phone, camera or portable device",
    "Yeni bir klavye taktıysan normal. Klavye takmadıysan ciddiye al: bazı zararlı USB aygıtları kendini klavye gibi tanıtıp senin yerine komut yazar. Oyun fareleri ve kablosuz alıcılar da klavye görünebilir.":
        "Normal if you plugged in a new keyboard. If you didn't, take it seriously: some malicious USB devices pose as a keyboard and type commands for you. Gaming mice and wireless receivers can also show up as keyboards.",
    "Kendin taktıysan sorun yok. Bulduğun veya tanımadığın bir belleği açma.":
        "All is well if you plugged it in. Never open a stick you found or don't recognize.",
    "İnternet trafiğin bu aygıttan geçebilir. Kendin takmadıysan çıkar.":
        "Your internet traffic may pass through this device. If you didn't plug it in, remove it.",
    "Kendin taktıysan sorun yok.": "All is well if you plugged it in.",
    "USB takıldı: {0}": "USB plugged in: {0}",
    "Aygıt: {0}": "Device: {0}", "Tür: {0}": "Type: {0}", "Kimlik: {0}": "ID: {0}",
    "Daha önce ": "Seen before: ", "takılmıştı": "yes", "hiç takılmamıştı": "never",

    # --- home network ---
    "Ev ağına yeni cihaz katıldı": "New device on your home network",
    "Adı bilinmiyor": "Unknown name", "Cihaz adı: {0}": "Device name: {0}",
    " (rastgele üretilmiş gizlilik adresi)": " (randomized privacy address)",
    "Büyük olasılıkla bir telefon veya tablet: bunlar gizlilik için adres değiştirir, bu yüzden tanıdığın bir cihaz da yeni görünebilir. ":
        "Most likely a phone or tablet: they change addresses for privacy, so a device you know can look new. ",
    "Az önce evde yeni bir cihaz bağlandıysa odur. Kimsenin haberi yoksa Wi-Fi şifreni değiştir.":
        "If someone at home just connected a new device, that's it. If nobody knows about it, change your Wi-Fi password.",

    # --- disk ---
    "Belgelerin bozuluyor olabilir!": "Your documents may be getting scrambled!",
    "Kısa sürede çok belge değişti": "Many documents changed at once",
    "içeriği değişen": "changed", "adı değişen": "renamed", "silinen veya taşınan": "deleted or moved",
    "İçeriği türüne uymayan: {0} dosya (örnek: {1})": "Content doesn't match the file type: {0} file(s) (e.g. {1})",
    "Yeni uzantılar: ": "New extensions: ", "(yok)": "(none)",
    "Klasör: {0} ({1})": "Folder: {0} ({1})",
    "Değişiklikler çok hızlı olduğu için hepsini sayamadım; gerçek sayı daha fazla olabilir":
        "Changes came too fast to count them all; the real number may be higher",
    "Son 1 dakikada {0} belge değişti.": "{0} documents changed in the last minute.",
    "Belgelerin içi veya uzantısı toplu olarak bozulmuş görünüyor. Fidye yazılımı tam olarak böyle davranır. Dosyaları bilerek şifreleyen veya dönüştüren bir program çalıştırmadıysan ciddiye al.":
        "Many documents have scrambled content or strange extensions. That is exactly how ransomware behaves. Unless you're running something that encrypts or converts files on purpose, take this seriously.",
    "Dosyaların içi sağlam görünüyor ya da denetlenemedi. Toplu silme, taşıma, fotoğraf düzenleme, yedekleme veya bulut eşitlemesi buna yol açar. O sırada böyle bir şey yapmadıysan bak.":
        "The files look intact or couldn't be checked. Bulk deleting, moving, photo editing, backups and cloud sync all cause this. If you weren't doing any of that, take a look.",
    "Bir program diske çok yazıyor": "A program is writing a lot to disk",
    "{0} son 5 dakikada yaklaşık {1:.1f} GB yazdı.": "{0} wrote about {1:.1f} GB in the last 5 minutes.",
    "kapanmış": "closed",
    " Oyun indirme, güncelleme, yedekleme ve video işleme çok yazar. Sayıya programın diske gitmeyen aktarımları da karışabilir. Bu programı artık tanıyorum, bir daha uyarmam.":
        " Game downloads, updates, backups and video editing write a lot. The number may include transfers that never reached the disk. I know this program now and won't warn about it again.",
    "Sürücü: {0}": "Drive: {0}", "Boş alan: {0:.1f} GB / {1:.0f} GB": "Free space: {0:.1f} GB / {1:.0f} GB",
    "Disk hızla doldu": "Disk is filling up fast",
    "{0} sürücüsünde son 1 saatte {1:.0f} GB azaldı.": "{0} lost {1:.0f} GB of free space in the last hour.",
    "Şu an en çok yazanlar: {0}": "Writing most right now: {0}",
    "Büyük bir oyun, video veya güncelleme indirdiysen normal. İndirmediysen yeri neyin doldurduğunu bul.":
        "Normal if you downloaded a big game, video or update. If not, find out what is using the space.",
    "Disk dolmak üzere": "Disk almost full",
    "{0} sürücüsünde {1:.1f} GB boş yer kaldı.": "{0} has {1:.1f} GB of free space left.",
    "Bu bir saldırı işareti değil. Ama disk dolarsa Windows yavaşlar ve güncellemeler kurulamaz.":
        "This isn't a sign of an attack. But when the disk is full, Windows slows down and updates can't install.",
    "Disk arızası belirtisi": "Possible disk failure",
    "Windows '{0}' diskinin sağlıklı olmadığını bildiriyor.": "Windows reports that the drive '{0}' is unhealthy.",
    "Disk: {0}": "Drive: {0}", "Kayıt: {0} {1}": "Event: {0} {1}",
    "Bu bir saldırı değil, donanım sorunu olabilir. Disk aniden bozulabilir; önce önemli dosyalarını başka bir yere kopyala.":
        "This isn't an attack; it may be a hardware problem. The drive could fail suddenly, so copy your important files somewhere else first.",
    "Diskte bozuk bir alan bulundu.": "A bad block was found on the disk.",
    "Disk yakında bozulabileceğini bildirdi.": "The drive reported that it may fail soon.",
    "Bir sürücünün dosya sisteminde bozulma bulundu.": "Corruption was found in a drive's file system.",

    # --- pets ---
    "Köpek — Sevimli karışık": "Dog — Lovable mix", "Köpek — Golden Retriever": "Dog — Golden Retriever",
    "Köpek — Beyaz Labrador": "Dog — White Labrador",
    "Köpek — Siyah Labrador": "Dog — Black Labrador", "Köpek — Kangal": "Dog — Kangal", "Köpek — Husky": "Dog — Husky",
    "Köpek — Alman Çoban": "Dog — German Shepherd", "Köpek — Corgi": "Dog — Corgi", "Köpek — Beagle": "Dog — Beagle",
    "Köpek — Dalmaçyalı": "Dog — Dalmatian", "Köpek — Kaniş": "Dog — Poodle", "Köpek — Dachshund (sosis)": "Dog — Dachshund",
    "Kedi — Tekir": "Cat — Tabby", "Kedi — Sarman": "Cat — Orange tabby", "Kedi — Siyah": "Cat — Black",
    "Kedi — Smokin": "Cat — Tuxedo", "Kedi — Van kedisi": "Cat — Turkish Van", "Kedi — Üç renkli": "Cat — Calico",
    "Kedi — Siyam": "Cat — Siamese", "Kedi — British Shorthair": "Cat — British Shorthair",
    "🐶 Köpek": "🐶 Dog", "🐱 Kedi": "🐱 Cat", "Hayvan ve ırk": "Pet and breed",

    # --- new programs and Defender exclusions ---
    "Yeni programlar": "New programs", "Defender istisnaları": "Defender exclusions",
    "Yeni program kuruldu": "New program installed",
    "Aynı anda {0} program daha kuruldu.": "{0} more programs were installed at the same time.",
    "Büyük paketler birçok parçayı birlikte kurar. Az önce bir şey kurmadıysan Ayarlar > Uygulamalar'dan bak.":
        "Large packages install many parts together. If you didn't just install anything, check Settings > Apps.",
    "Yayıncı (programın kendi beyanı): {0}": "Publisher (as claimed by the program): {0}",
    "Sürüm: {0}": "Version: {0}",
    "Az önce sen kurduysan sorun yok. Kurmadıysan başka bir programın yanında gelmiş olabilir; Ayarlar > Uygulamalar'dan kaldırabilirsin.":
        "If you just installed it, all is well. If not, it may have come along with another program; you can remove it in Settings > Apps.",
    "Tanıyorsan yapman gereken bir şey yok. Tanımıyorsan Ayarlar > Uygulamalar'dan kaldır.":
        "If you know it, there's nothing to do. If you don't, remove it in Settings > Apps.",
    "Defender'a istisna eklendi": "Defender exclusion added",
    "Sen eklemediysen ciddi: Windows Güvenliği > Virüs ve tehdit koruması > Ayarları yönet > Dışlamalar'dan kaldır, sonra tam tarama yap.":
        "If you didn't add it, it's serious: remove it in Windows Security > Virus & threat protection > Manage settings > Exclusions, then run a full scan.",
    "Defender artık burayı taramaz. Bazı oyunlar ve geliştirme araçları bunu hız için ister, ama zararlı programlar da saklanmak için aynısını yapar.":
        "Defender no longer scans this. Some games and developer tools ask for this to run faster, but malware does the same to hide.",
    "Bu istisna çok geniş: zararlı bir dosya buraya kolayca yerleşebilir.":
        "This exclusion is very broad: a malicious file could easily end up here.",
    "Klasör veya dosya": "Folder or file", "Dosya uzantısı": "File extension", "Çalışan program": "Running program",
    "Defender istisnası: {0}": "Defender exclusion: {0}",
    "Yeni kurulan programları haber ver": "Tell me about newly installed programs",
    "Sessizce bildirir, alarm çalmaz.": "A quiet notification, no alarm.",
    "Defender istisnalarını izle": "Watch Defender exclusions",
    "Defender'ın taramayacağı bir yer eklenirse alarm verir.": "Sounds the alarm if something is added that Defender won't scan.",

    # --- security report card ---
    "Güvenlik karnesi": "Security report card",
    "Korumalara bakıyorum…": "Checking your protection…",
    "Ayarı aç": "Open setting",
    "Yalnızca bakar, hiçbir ayarı değiştirmem. Yüksek puan saldırı olmayacağı anlamına gelmez.":
        "I only look and never change your settings. A high score doesn't mean you can't be attacked.",
    "Güvenlik karnesi: 100 üzerinden {0}": "Security report card: {0} out of 100", " (önceki: {0})": " (last time: {0})",
    "Bakamadım: {0}": "Couldn't check: {0}",
    "Virüs koruması: {0}": "Virus protection: {0}", "Virüs koruması kapalı": "Virus protection is off",
    "En önemli eksik bu. Windows Güvenliği'nden gerçek zamanlı korumayı aç.":
        "This matters most. Turn on real-time protection in Windows Security.",
    "Virüs tanımları güncel": "Virus definitions are up to date", "Virüs tanımları {0} günlük": "Virus definitions are {0} days old",
    "Windows Update'i çalıştır; tanımlar onunla yenilenir.": "Run Windows Update; it refreshes the definitions.",
    "Güvenlik duvarı açık": "Firewall is on",
    "Güvenlik duvarı en az bir ağ türünde kapalı": "Firewall is off for at least one network type",
    "Windows Güvenliği'nden bütün ağlar için aç.": "Turn it on for all networks in Windows Security.",
    "Windows güncellemeleri kuruluyor": "Windows updates are being installed",
    "{0} gündür Windows güncellemesi kurulmamış": "No Windows updates installed for {0} days",
    "Güncellemeleri denetle ve bekleyenleri kur.": "Check for updates and install what's waiting.",
    "Programlar yönetici olmak için izin istiyor (UAC)": "Programs must ask to become administrator (UAC)",
    "Yönetici izni sorusu (UAC) kapalı": "The administrator prompt (UAC) is off",
    "Kapalıyken her program sana sormadan yönetici olabilir. Kaydırıcıyı varsayılana getir.":
        "While it's off, any program can become administrator without asking. Move the slider back to the default.",
    "Windows diski şifreli": "The Windows drive is encrypted", "Windows diski şifreli değil": "The Windows drive isn't encrypted",
    "Bilgisayar çalınırsa dosyaların okunabilir. Açarsan kurtarma anahtarını mutlaka başka bir yerde sakla.":
        "If the PC is stolen, your files can be read. If you turn it on, be sure to keep the recovery key somewhere else.",
    "Uzak Masaüstü kapalı": "Remote Desktop is off", "Uzak Masaüstü açık": "Remote Desktop is on",
    "Kullanmıyorsan kapat; kullanıyorsan bunu görmezden gelebilirsin.": "Turn it off if you don't use it; if you do, you can ignore this.",
    "Windows açılırken şifre soruyor": "Windows asks you to sign in", "Windows şifre sormadan açılıyor": "Windows signs in without a password",
    "Bilgisayarı açan herkes hesabına girer. netplwiz ile şifre sormasını sağla.":
        "Anyone who turns on the PC gets into your account. Use netplwiz to require a password.",
    "Güvenli Önyükleme açık": "Secure Boot is on", "Güvenli Önyükleme kapalı": "Secure Boot is off",
    "Bilgisayarın BIOS/UEFI ayarlarından açılır. Emin değilsen bilen birine sor.":
        "It's turned on in the PC's BIOS/UEFI settings. If you're not sure, ask someone who knows.",
    "Diskler sağlıklı": "Drives are healthy", "Windows bir diskin sağlıklı olmadığını bildiriyor": "Windows reports an unhealthy drive",
    "Önemli dosyalarını hemen yedekle.": "Back up your important files now.",
    "Defender'da {0} istisna var, hiçbiri çok geniş değil": "Defender has {0} exclusion(s), none of them very broad",
    "Defender'da istisna yok": "Defender has no exclusions",
    "Defender'da çok geniş istisna var: {0}": "Defender has a very broad exclusion: {0}",
    "Zararlı dosyalar burada fark edilmeden durabilir. Sen eklemediysen kaldır.":
        "Malicious files can sit there unnoticed. If you didn't add it, remove it.",
    "Yeterince bilgi alamadım, bu yüzden puan vermiyorum.": "I couldn't get enough information, so I'm not giving a score.",
    "Temel korumaların çok iyi durumda.": "Your basic protection is in great shape.",
    "İyi durumda, ama birkaç eksik var.": "Good, with a few gaps.",
    "Önemli eksikler var. Listedeki kırmızı satırlardan başla.": "There are important gaps. Start with the red lines.",

    # --- phone ---
    "Bot anahtarı kabul edilmedi.": "The bot token was rejected.",
    "Telegram hata verdi ({0}).": "Telegram returned an error ({0}).",
    "Telegram'a ulaşılamadı. İnternet bağlantını kontrol et.": "Couldn't reach Telegram. Check your internet connection.",
    "Bu bir bot anahtarına benzemiyor. BotFather'ın verdiği satırın tamamını yapıştır.":
        "That doesn't look like a bot token. Paste the whole line BotFather gave you.",
    "🐕 {0} bağlandı. {1} bilgisayarındaki YÜKSEK uyarılar buraya gelecek.": "🐕 {0} is connected. HIGH alerts from {1} will arrive here.",
    "Kod gelmedi. Yeniden deneyebilirsin.": "No code arrived. You can try again.",
    "🐶 {0} havladı — {1}\n{2:%d.%m.%Y %H:%M}\n\n{3}\n{4}": "🐶 {0} barked — {1}\n{2:%Y-%m-%d %H:%M}\n\n{3}\n{4}",

    # --- pausing ---
    "Bu program artık çalışmıyor.": "This program is no longer running.",
    "Bu, Windows'un veya bekçi köpeğinin ihtiyaç duyduğu bir program; duraklatırsam bilgisayar kilitlenebilir.":
        "Windows or the watchdog needs this program; pausing it could freeze the PC.",
    "Windows bu programı duraklatmama izin vermedi.": "Windows didn't let me pause this program.",

    # --- settings ---
    "Ses": "Sound", "Nöbetçiler": "Watchers", "Disk": "Disk", "Uyarılar": "Alerts", "Görünüm": "Appearance",
    "Dil": "Language",
    "Uyarıda havla": "Bark at alerts",
    "YÜKSEK uyarıda bilgisayarın sesi kapalı olsa da havla": "Bark at HIGH alerts even when the PC is muted",
    "Sesi kısa süreliğine açar, sonra eski hâline getirir. Gece modunda zorlamaz.":
        "Unmutes briefly, then puts your volume back. Doesn't do this at night.",
    "Zorla havlarken en düşük ses (%)": "Minimum volume for that bark (%)",
    "Gece sessiz modu": "Quiet at night",
    "Gece ORTA uyarılar sessizdir, YÜKSEK uyarılar kısık sesle havlar.": "At night MEDIUM alerts are silent and HIGH alerts bark softly.",
    "Gece başlangıcı (saat)": "Night starts (hour)", "Gece bitişi (saat)": "Night ends (hour)",
    "Yeni zamanlanmış görevleri izle": "Watch for new scheduled tasks",
    "Takılan USB aygıtlarını izle": "Watch for new USB devices",
    "Belgeler'e tuzak dosyaları koyar. Kapatınca değişmemiş tuzak dosyalarını kaldırır.":
        "Puts decoy files in Documents. Turning it off removes the decoys that haven't changed.",
    "Belgelerin toplu değişmesini izle": "Watch for bulk document changes",
    "Belgeler, Masaüstü ve Resimler klasörlerine bakar. Dosyaları değiştirmez.":
        "Watches Documents, Desktop and Pictures. Never changes your files.",
    "1 dakikada kaç belge değişince uyarayım": "Warn when this many documents change in 1 minute",
    "Belgeler bozuluyor gibi görünüyorsa bu sayıyı beklemem.": "If documents look scrambled, I don't wait for this number.",
    "Alışılmadık yoğun yazmayı izle": "Watch for unusually heavy writing",
    "İlk 3 gün programları tanır, sadece günlüğe yazar.": "Learns your programs for the first 3 days and only logs.",
    "5 dakikada kaç GB yazınca uyarayım": "Warn when a program writes this many GB in 5 minutes",
    "Boş alanı ve disk sağlığını izle": "Watch free space and disk health",
    "Boş alan yüzde kaçın altına inince uyarayım": "Warn when free space drops below (%)",
    "YÜKSEK uyarıda pencereyi kendiliğinden aç": "Open the window automatically for HIGH alerts",
    "Haftalık özet göster": "Show a weekly report",
    "Kaç yanlış şifrede uyarayım (10 dakikada)": "Warn after this many wrong passwords (in 10 minutes)",
    "Aynı uyarıyı kaç dakika tekrarlamayayım": "Don't repeat the same alert for (minutes)",
    "Uyarmayacağım IP adresleri": "IP addresses to ignore",
    "Virgülle ayır. Yalnızca kendi cihazlarını yaz: bu adreslerden gelen girişlere havlamam.":
        "Separate with commas. Only list your own devices: I won't bark at logins from these.",
    "Port açınca uyarmayacağım programlar": "Programs allowed to open ports",
    "Virgülle ayır, örnek: spotify.exe": "Separate with commas, e.g. spotify.exe",
    "Köpeğin adı": "Dog's name", "Uyurken hafif animasyon": "Gentle sleeping animation",
    "{0}: 1 ile 20 harf arasında olmalı.": "{0}: must be 1 to 20 characters.",
    "{0}: '{1}' geçerli bir IP adresi değil.": "{0}: '{1}' is not a valid IP address.",
    "{0}: {1} ile {2} arasında bir sayı olmalı.": "{0}: must be a number from {1} to {2}.",
    "Gece başlangıcı ve bitişi aynı saat olamaz.": "Night can't start and end at the same hour.",
    "Havlamayı dene": "Try the bark",
    "Ev ağı: ": "Home network: ", "yeni cihazlar izleniyor": "watching for new devices", "izlenmiyor": "not watched",
    "İzlemeyi bırak": "Stop watching", "Bu ağ evim, izle": "This is my home, watch it",
    "Telefona bildirim: ": "Phone notifications: ", "açık ({0})": "on ({0})", "Telefon…": "Phone…",
    "  Kaydet  ": "  Save  ", "Kapat": "Close",
    "Ayarlar dosyaya yazılamadı: {0}": "Settings could not be saved: {0}",
    "{0} — Ayarlar": "{0} — Settings",
    "Kaydedildi. Yeni ayarlar hemen geçerli.": "Saved. The new settings are already active.",
}
