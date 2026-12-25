"""Turkish texts, keyed by the English source string. {0}, {1}... are filled in at run time."""

TR = {
    # --- severity ---
    "HIGH": "YÜKSEK",
    "MEDIUM": "ORTA",
    "INFO": "BİLGİ",

    # --- advice, matched by title ---
    "Everything works. Nothing to do.": "Her şey çalışıyor. Yapman gereken bir şey yok.",
    "If this wasn't you, it's serious: turn off Wi-Fi now, change your password, and turn off Remote Desktop in Settings > System > Remote Desktop.":
        "Bunu sen yapmadıysan ciddi: hemen Wi-Fi'ı kapat, şifreni değiştir ve Ayarlar > Sistem > Uzak Masaüstü'nden RDP'yi kapat.",
    "Someone is trying your password over the network. Once may mean nothing. If it keeps happening, check which network you're on (shared ones like cafés and hotels are risky).":
        "Biri ağ üzerinden şifreni deniyor. Tek seferlikse önemsiz olabilir. Tekrarlanıyorsa hangi ağda olduğuna bak (kafe, otel gibi ortak ağlar risklidir).",
    "If you mistyped your password, all is well. If not, someone may be at your PC guessing it.":
        "Şifreyi sen yanlış girdiysen sorun yok. Girmediysen biri bilgisayarının başında şifre deniyor olabilir.",
    "Someone connected to this PC's shared files over the network. If it isn't a device you know (another PC, a NAS), change your password and turn off file sharing.":
        "Biri ağdan bilgisayarındaki paylaşımlara bağlandı. Tanıdığın bir cihaz (diğer bilgisayarın, NAS) değilse şifreni değiştir ve dosya paylaşımını kapat.",
    "If you didn't create this account, it's very serious. Check Settings > Accounts > Other users and get help right away.":
        "Bu hesabı sen açmadıysan çok ciddi. Ayarlar > Hesaplar > Diğer kullanıcılar'a bak ve hemen yardım al.",
    "If this wasn't you, it's serious: someone may be giving themselves administrator rights.":
        "Sen yapmadıysan ciddi: biri kendine yönetici yetkisi veriyor olabilir.",
    "If you didn't delete it, check Settings > Accounts.": "Sen silmediysen Ayarlar > Hesaplar'dan kontrol et.",
    "Too many wrong passwords were entered. If it wasn't you, someone may be guessing.":
        "Çok fazla yanlış şifre girildi. Sen değilsen biri şifre deniyor olabilir.",
    "If you didn't clear it, it's very serious: attackers do this to cover their tracks.":
        "Sen silmediysen çok ciddi: saldırganlar izlerini silmek için bunu yapar.",
    "Normal if you just installed or updated a program. If you don't recognize the name, look it up.":
        "Az önce bir program kurduysan veya güncellediysen normaldir. Adını tanımıyorsan internette arat ya da bana sor.",
    "If you didn't turn it off, it's serious: turn it back on in Windows Security > Virus & threat protection.":
        "Sen kapatmadıysan ciddi: Windows Güvenliği > Virüs ve tehdit koruması'ndan tekrar aç.",
    "If you didn't turn it off, turn it back on in Windows Security.": "Sen kapatmadıysan Windows Güvenliği'nden tekrar aç.",
    "Something tried to turn off Defender and was blocked. Think about what you installed recently.":
        "Bir program Defender'ı kapatmaya çalıştı ve engellendi. Son zamanlarda ne kurduğuna bak.",
    "Defender usually cleans up by itself. For details, see Windows Security > Virus & threat protection > Protection history.":
        "Defender genelde tehdidi kendisi temizler. Ayrıntı için Windows Güvenliği > Virüs ve tehdit koruması > Koruma geçmişi'ne bak.",
    "Defender blocked something suspicious. You usually don't need to do anything else.":
        "Defender şüpheli bir hareketi engelledi. Genelde ek bir şey yapman gerekmez.",
    "Turn it back on in Windows Security > Firewall & network protection.":
        "Windows Güvenliği > Güvenlik duvarı ve ağ koruması'ndan tekrar aç.",
    "If you don't use it, turn it off in Settings > System > Remote Desktop.":
        "Kullanmıyorsan Ayarlar > Sistem > Uzak Masaüstü'nden kapat.",
    "If you don't recognize this connection, turn off Wi-Fi and get help.":
        "Bu bağlantıyı tanımıyorsan Wi-Fi'ı kapat ve yardım al.",
    "Games, Spotify and developer tools do this. If you know the program, all is well.":
        "Oyunlar, Spotify, geliştirme araçları gibi programlar bunu yapar. Programı tanıyorsan sorun yok.",
    "Normal for a program you just installed. If you don't recognize it, disable it in Task Manager > Startup apps.":
        "Yeni kurduğun bir programsa normaldir. Tanımıyorsan Görev Yöneticisi > Başlangıç uygulamaları'ndan kapat.",
    "Normal if you just installed or updated a program. If you don't recognize it, open Task Scheduler, disable the task and look into it.":
        "Az önce bir program kurduysan veya güncellediysen normaldir. Tanımıyorsan Görev Zamanlayıcı'yı açıp görevi devre dışı bırak ve araştır.",
    "Normal after a program update. If you don't recognize the new command, look into it.":
        "Bir program güncellendiyse normaldir. Yeni komutu tanımıyorsan araştır.",
    "If you didn't touch the folder, act fast: turn off Wi-Fi, unplug external drives, and check that your documents still open. If they don't, shut down the PC and get help.":
        "Klasöre sen dokunmadıysan acele et: Wi-Fi'ı kapat, takılı harici diskleri çıkar, belgelerinin açılıp açılmadığına bak. Açılmıyorlarsa bilgisayarı kapat ve yardım al.",
    "If you plugged it in, click \"I know this one\" and I won't bark at it again. If you didn't, unplug it.":
        "Kendin taktıysan \"Bunu tanıyorum\"a bas, bir daha havlamam. Takmadıysan aygıtı çıkar.",
    "Ask the people at home whether they connected a new device.": "Evdekilere yeni bir cihaz bağlayıp bağlamadıklarını sor.",
    "Once is nothing to worry about. If it happens often, check errors.log.":
        "Bir kez olduysa önemli değil. Sık oluyorsa errors.log dosyasına bakmak gerekir.",
    "Act fast: turn off Wi-Fi, unplug external drives, and try opening a few documents. If they won't open, shut down the PC and get help.":
        "Acele et: Wi-Fi'ı kapat, harici diskleri çıkar, birkaç belgeni açmayı dene. Açılmıyorlarsa bilgisayarı kapat ve yardım al.",
    "If you were moving, deleting or syncing files, all is well. If not, open a few files in the folders above and check that they're intact.":
        "O sırada dosya taşıyor, siliyor veya eşitliyorsan sorun yok. Değilse yukarıdaki klasörlerde birkaç dosyayı açıp sağlam olduklarına bak.",
    "If you know the program and it's downloading or processing something, all is well.":
        "Programı tanıyorsan ve bir şey indiriyor ya da işliyorsa sorun yok.",
    "See what's using the space in Settings > System > Storage.": "Ayarlar > Sistem > Depolama'dan yeri neyin kapladığına bak.",
    "Clean up files you don't need in Settings > System > Storage.":
        "Ayarlar > Sistem > Depolama'dan gereksiz dosyaları temizle.",
    "Back up your important files now, then have the drive checked.":
        "Önemli dosyalarını hemen yedekle, sonra diski kontrol ettir.",
    "Unless a line says ATTENTION, there's nothing to do.": "Aşağıda DİKKAT yazan bir satır yoksa yapman gereken bir şey yok.",
    "If you don't recognize it, look into it.": "Tanımadığın bir şeyse bana sor.",
    "This PC started accepting outside connections. If you didn't turn this on, look into it.":
        "Bilgisayar dışarıdan bağlantı kabul etmeye başladı. Sen açmadıysan araştır.",

    # --- general comments ---
    "Whoever logged in knew your password. If it wasn't you, your password has been stolen.":
        "Biri şifreni bilerek giriş yaptı. Bu sen değilsen şifren ele geçmiş demektir.",
    "The login failed, so they didn't get in. If the address starts with 192.168 or 10, it's most likely a device on your own network.":
        "Giriş başarısız oldu, yani içeri giremediler. Adres 192.168 veya 10 ile başlıyorsa kaynak büyük olasılıkla kendi ağındaki bir cihazdır.",
    "The correct password was used. Another PC or a NAS at home often does this.":
        "Doğru şifreyle girilmiş. Evdeki başka bir bilgisayar veya NAS bunu sık yapar.",
    "Some programs create their own account during setup. If you didn't just install something, it's suspicious.":
        "Bazı programlar kurulurken kendi hesabını açar. Az önce bir şey kurmadıysan şüphelidir.",
    "Some installers do this (I use the 'Event Log Readers' group myself to read the logs). Being added to the Administrators group is far more serious.":
        "Bazı kurulumlar bunu yapar (Köpük de günlükleri okuyabilmek için 'Event Log Readers' grubunu kullanır). Yönetici grubuna ekleme ise çok daha ciddidir.",
    "Not dangerous by itself; what matters is that you did it on purpose.":
        "Tek başına tehlikeli değil; önemli olan bunu senin bilerek yapmış olman.",
    "Windows locked the account to protect it after repeated wrong passwords.":
        "Windows art arda yanlış şifre yüzünden hesabı koruma amacıyla kilitledi.",
    "This doesn't happen by itself; a person or a cleanup program has to do it.":
        "Bu kendiliğinden olmaz; birinin veya bir temizlik programının yapması gerekir.",
    "Defender turns itself off when you install another antivirus, which is normal. If you didn't, your PC may be unprotected right now.":
        "Başka bir antivirüs kurduysan Defender kendini kapatır; bu normaldir. Kurmadıysan bilgisayarın şu an korumasız olabilir.",
    "The protection did its job. It's still worth finding out what tried this.":
        "Koruma işini yaptı. Yine de bunu neyin denediğini bulmak gerekir.",
    "Defender took action. Check in Protection history that it succeeded.":
        "Defender harekete geçti. Koruma geçmişinde sonucun başarılı olduğuna bak.",
    "Windows recorded this event; Protection history shows the details and current status.":
        "Windows bu olayı kaydetti; ayrıntısı ve son durumu Koruma geçmişi'nde görünür.",
    "The action was blocked, so it most likely did no harm.": "İşlem engellendi, yani büyük olasılıkla zarar vermedi.",
    "Windows doesn't say here who turned it off. Some antivirus programs do it to use their own firewall.":
        "Windows kimin kapattığını buraya bildirmiyor. Bazı antivirüsler kendi duvarını kullanmak için bunu kapatır.",
    "Being on doesn't mean you're under attack, but if you don't use it, it's an unnecessary open door.":
        "Açık olması saldırı olduğu anlamına gelmez, ama kullanmıyorsan gereksiz bir kapıdır.",

    # --- programs and signatures ---
    "Program: Windows kernel (System)": "Program: Windows çekirdeği (System)",
    "Windows itself manages this.": "Bunu Windows'un kendisi yönetiyor.",
    "I couldn't read the program's details.": "Programın ayrıntılarını okuyamadım.",
    "The program has closed or can't be accessed, so I can't tell whether it's safe.":
        "Program kapanmış veya erişime kapalı, bu yüzden güvenli olup olmadığını söyleyemem.",
    "Started by: {0}": "Başlatan: {0}",
    "unknown": "bilinmiyor",
    "Program: not reported by Windows": "Program: Windows bildirmedi",
    "File: {0} (missing or unreadable)": "Dosya: {0} (bulunamadı veya okunamıyor)",
    "valid — {0}": "geçerli — {0}",
    "none": "yok",
    "BROKEN — the file was changed after it was signed": "BOZUK — dosya imzalandıktan sonra değiştirilmiş",
    "could not be checked": "kontrol edilemedi",
    "could not be verified ({0})": "doğrulanamadı ({0})",
    "File: {0}": "Dosya: {0}",
    "Signature: {0}": "İmza: {0}",
    "File date: {0:%Y-%m-%d %H:%M}": "Dosya tarihi: {0:%d.%m.%Y %H:%M}",
    "I couldn't reach the program's file, so I can't tell whether it's safe.":
        "Programın dosyasına ulaşamadım, bu yüzden güvenli olup olmadığını söyleyemem.",
    "Take this seriously: the file was changed after it was signed. That doesn't happen with normal programs.":
        "Ciddiye al: bu dosya imzalandıktan sonra değiştirilmiş. Normal programlarda bu olmaz.",
    "{0} is a general tool that runs other commands. The tool itself is harmless; what matters is what it was told to run. If you don't recognize the command above, look into it.":
        "{0} başka komutları çalıştıran genel bir araç. Kendisi zararsız olsa da asıl önemli olan ona ne çalıştırttıkları; yukarıdaki komutu tanımıyorsan araştır.",
    "Most likely normal: the program is signed by {0}. A signature shows who made it; if you don't know that name, look into it anyway.":
        "Büyük olasılıkla normal: program {0} tarafından imzalanmış. İmza, programı kimin yaptığını gösterir; bu adı tanımıyorsan yine de araştır.",
    "I couldn't check the program's signature, so I can't tell whether it's safe.":
        "Programın imzasını kontrol edemedim, bu yüzden güvenli olup olmadığını söyleyemem.",
    "Careful: the program is unsigned and sits in a folder where any program can drop files. If you didn't just install it, take it seriously and scan it with Defender.":
        "Dikkat: program imzasız ve herhangi bir programın dosya bırakabileceği bir klasörde. Az önce sen kurmadıysan ciddiye al ve Defender ile tarat.",
    "The program is unsigned. That can be normal for small, free programs, but I couldn't confirm who made it. If you didn't install it, look into it.":
        "Program imzasız. Küçük ve ücretsiz programlarda bu normal olabilir, ama kimin yaptığını doğrulayamadım. Sen kurmadıysan araştır.",

    # --- logins ---
    "Remote Desktop (RDP)": "Uzak Masaüstü (RDP)",
    "local": "yerel",
    "network": "ağ",
    "unlock": "kilit açma",
    "network (plain text)": "ağ (düz metin)",
    "remote desktop": "uzak masaüstü",
    "cached": "önbellekli",
    "wrong password": "şifre yanlış",
    "no such user": "böyle bir kullanıcı yok",
    "account locked": "hesap kilitli",
    "account disabled": "hesap devre dışı",
    "password expired": "şifrenin süresi dolmuş",
    "password must be changed": "şifre değiştirilmeli",
    "outside allowed hours": "izin verilen saatlerin dışında",
    "account expired": "hesabın süresi dolmuş",
    "Edge WebView2 (the browser inside other programs)": "Edge WebView2 (başka programların içindeki tarayıcı)",
    "Windows sign-in screen/service": "Windows oturum açma ekranı/servisi",
    "Windows lock screen": "Windows kilit ekranı",
    "Windows sign-in": "Windows oturum açma",
    "Administrator permission (UAC) prompt": "Yönetici izni (UAC) penceresi",
    "program not reported": "program bildirilmedi",
    "Source: {0} — {1} attempts": "Kaynak: {0} — {1} deneme",
    " (and {0} more)": " (ve {0} tane daha)",
    "Started by: unknown (the program has already closed)": "Başlatan: bulunamadı (program çoktan kapanmış)",
    "Mode: invisible window (headless)": "Çalışma şekli: görünmez pencere (headless)",
    "Reason: {0} · Login type: {1}": "Sebep: {0} · Giriş türü: {1}",
    "Times: ": "Saatler: ",
    " The browser was opened with an invisible window, which is usually done by a script or automation tool.":
        " Tarayıcı görünmez pencereyle açılmış; bunu genelde bir betik veya otomasyon aracı yapar.",
    "Nothing urgent. If a script, test or AI tool was opening browsers at the time, that's the cause. If you weren't running anything like that, find out what opened the browser.":
        "Acil bir şey yok. Bu sırada bir betik, test ya da yapay zekâ aracı tarayıcı açıyorsa sebebi odur. Böyle bir şey çalıştırmadıysan tarayıcıyı neyin açtığını araştır.",
    "Most likely harmless. {0} made these attempts, not someone at the keyboard. When these browsers start with a new profile, they check whether your Windows password is blank; since you have one, Windows records it as a wrong password.{1}":
        "Büyük olasılıkla zararsız. Denemeleri klavyedeki biri değil, {0} yaptı. Bu tarayıcılar yeni bir profille açılırken Windows şifren boş mu diye bakar; şifren olduğu için Windows bunu 'yanlış şifre' diye kaydeder.{1}",
    "The attempts came from Windows' own sign-in or permission screen, so most likely someone at the PC typed them. If it wasn't you at the times above, pay attention.":
        "Denemeler Windows'un kendi giriş veya izin ekranından geldi; yani şifreyi büyük olasılıkla bilgisayarın başındaki biri yazdı. Yukarıdaki saatlerde sen değilsen dikkate al.",
    "Check your mapped network drives and old passwords in Credential Manager.":
        "Kayıtlı ağ sürücülerini ve Kimlik Bilgileri Yöneticisi'ndeki eski şifreleri kontrol et.",
    "Windows didn't say which program tried. The attempt came from inside this PC; it may be a network drive or program using an old password, but that's not certain.":
        "Windows hangi programın denediğini bildirmedi. Deneme bu bilgisayarın içinden geldi; eski bir şifreyi hatırlayan bir ağ sürücüsü veya program olabilir, ama kesin değil.",
    "If you don't recognize this program, take it seriously: check where the file is and scan it with Defender.":
        "Bu programı tanımıyorsan ciddiye al: dosya yolunu kontrol et ve Defender ile tarat.",
    "A program tried the password: {0}. It could be a normal program using an old password, or a malicious one trying to guess yours.":
        "Şifreyi bir program denedi: {0}. Eski bir şifreyi kullanan normal bir program da olabilir, şifreni tahmin etmeye çalışan zararlı bir program da.",
    "The attempts came from more than one source, so I can't call them all harmless. Check each source above.":
        "Denemeler birden fazla kaynaktan geldi, bu yüzden hepsine birden zararsız denemez. Yukarıdaki kaynaklara tek tek bak.",
    "Repeated wrong passwords": "Art arda yanlış şifre girişi",
    "{0} failed logins in the last 10 minutes (user: {1}). Source: {2}.":
        "Son 10 dakikada {0} başarısız giriş (kullanıcı: {1}). Kaynak: {2}.",
    "Wrong password attempts: {0}": "Yanlış şifre denemesi: {0}",
    "Failed remote login attempt": "Uzaktan giriş denemesi başarısız",
    "{0} tried to log in as '{1}' ({2}).": "{0} adresi '{1}' hesabıyla girmeyi denedi ({2}).",
    "Remote Desktop session opened!": "Uzak masaüstü oturumu açıldı!",
    "RDP connection as '{0}' from {1}.": "'{0}' hesabıyla {1} adresinden RDP bağlantısı.",
    "Login over the network": "Ağ üzerinden oturum açıldı",
    "Login as '{0}' from {1} ({2}).": "'{0}' hesabıyla {1} adresinden ({2}) giriş.",
    "Network login: {0}, {1}": "Ağdan giriş: {0}, {1}",
    "Computer name: {0}": "Bilgisayar adı: {0}",
    "not reported": "bildirilmedi",
    "Address: {0}": "Adres: {0}",
    "Account: {0}": "Hesap: {0}",
    "New user account created": "Yeni kullanıcı hesabı oluşturuldu",
    "Account: {0} — created by: {1}": "Hesap: {0} — oluşturan: {1}",
    "User account deleted": "Kullanıcı hesabı silindi",
    "Account: {0} — deleted by: {1}": "Hesap: {0} — silen: {1}",
    " (Windows itself or a service)": " (Windows'un kendisi veya bir servis)",
    "Done by: {0}\\{1}{2}": "İşlemi yapan: {0}\\{1}{2}",
    "An account was added to a local group": "Bir hesap yerel gruba eklendi",
    "{0} → group '{1}'": "{0} → '{1}' grubu",
    "Account locked": "Hesap kilitlendi",
    "'{0}' was locked after too many wrong passwords.": "'{0}' çok fazla yanlış şifre yüzünden kilitlendi.",
    "Security log cleared!": "Güvenlik günlüğü silindi!",
    "Cleared by: {0}. Attackers do this to hide their tracks.": "Silen: {0}. Saldırganlar izlerini böyle siler.",

    # --- services, Defender ---
    "Runs as: {0}": "Çalıştığı hesap: {0}",
    "Start type: {0}": "Başlama şekli: {0}",
    "Service reinstalled (update)": "Servis yeniden kuruldu (güncelleme)",
    "New Windows service installed": "Yeni Windows servisi kuruldu",
    "System log cleared!": "Sistem günlüğü silindi!",
    "Clearing event logs is suspicious.": "Olay günlüklerinin silinmesi şüphelidir.",
    "Severity": "Önem",
    "Type": "Tür",
    "Program": "Program",
    "Location": "Yer",
    "User": "Kullanıcı",
    "Action taken": "Yapılan işlem",
    "Result": "Sonuç",
    "Threat: {0}": "Tehdit: {0}",
    "Defender flagged a command that was about to run, not a file. Judge it by what ran the command, not by the threat's name.":
        "Defender bir dosya değil, çalıştırılmak istenen bir komutu şüpheli buldu. Bunu tehdidin adına değil, komutu neyin çalıştırdığına bakarak değerlendir.",
    " The command has traces of Claude Code: if you were working with Claude at the time, it may be a false alarm. If not, take it seriously.":
        " Komutta Claude Code izi var: o sırada Claude ile çalışıyorsan yanlış alarm olabilir. Çalışmıyorsan ciddiye al.",
    "{0} — in a command line": "{0} — bir komut satırında",
    "Defender found malware": "Defender zararlı yazılım buldu",
    "Defender detected suspicious behaviour": "Defender şüpheli davranış tespit etti",
    "Defender detected a threat": "Defender tehdit tespit etti",
    "Defender acted on a threat": "Defender tehdide müdahale etti",
    "An attack surface rule blocked an action": "Saldırı yüzeyi kuralı bir işlemi engelledi",
    "Defender real-time protection was TURNED OFF": "Defender gerçek zamanlı koruma KAPATILDI",
    "Defender spyware scanning was turned off": "Defender casus yazılım taraması kapatıldı",
    "Defender virus scanning was turned off": "Defender virüs taraması kapatıldı",
    "An attempt to change Defender settings was blocked": "Defender ayarlarını değiştirme girişimi engellendi",
    "Tamper Protection blocked a change.": "Tamper Protection bir değişikliği engelledi.",

    # --- network and system ---
    "A new program opened a port": "Yeni bir program dışarıya port açtı",
    "{0} (PID {1}) started listening on port {2}.": "{0} (PID {1}) {2} numaralı portu dinlemeye başladı.",
    " The address is on your own network.": " Adres kendi ağından.",
    " The address is on the internet, which is more serious.": " Adres internetten geliyor; bu daha ciddi.",
    "Inbound connection: {0}": "Dışarıdan bağlantı: {0}",
    "{0} connected to port {1} on this PC ({2}).": "{0} adresi bilgisayarının {1} portuna bağlandı ({2}).",
    "Connected from: {0}:{1}": "Bağlanan: {0}:{1}",
    "{0} connection: {1}": "{0} bağlantısı: {1}",
    " Windows opens this port by itself when you join a new network.":
        " Windows, yeni bir ağa bağlanınca bu portu kendiliğinden açar.",
    "{0} port opened": "{0} portu açıldı",
    "This PC now accepts connections on port {0}.": "Bilgisayar artık {0} portundan bağlantı kabul ediyor.",
    "Startup folder": "Başlangıç klasörü",
    "Domain": "Etki alanı",
    "Private": "Özel",
    "Public": "Ortak",
    "This is a shortcut; right-click it and choose Properties to see which program it opens.":
        "Bu bir kısayol; hangi programı açtığını görmek için sağ tıklayıp Özellikler'e bak.",
    "Location: {0}": "Yer: {0}",
    "Startup program: {0}": "Açılış programı: {0}",
    "Windows Firewall is off ({0} network)": "Windows Güvenlik Duvarı kapalı ({0} ağ)",
    "The firewall is disabled for this network profile.": "Güvenlik duvarı bu ağ profili için devre dışı.",
    "Remote Desktop (RDP) is on": "Uzak Masaüstü (RDP) açık",
    "This PC accepts remote connections. If you don't use this, it's best to turn it off.":
        "Bu bilgisayara uzaktan bağlanılabilir. Kullanmıyorsan kapatman önerilir.",
    "New startup program added": "Açılışa yeni program eklendi",
    "Startup program changed": "Açılış programı değiştirildi",

    # --- watcher names ---
    "Security log": "Güvenlik günlüğü",
    "System log": "Sistem günlüğü",
    "Defender log": "Defender günlüğü",
    "Network connections": "Ağ bağlantıları",
    "System settings": "Sistem ayarları",
    "Scheduled tasks": "Zamanlanmış görevler",
    "Ransomware trap": "Fidye yazılımı tuzağı",
    "USB devices": "USB aygıtları",
    "Home network": "Ev ağı",
    "Document changes": "Belge değişiklikleri",
    "Disk writes": "Diske yazma",
    "Disk status": "Disk durumu",

    # --- windows ---
    "{0} — Alerts": "{0} — Uyarılar",
    "  Got it — let {0} sleep  ": "  Tamam, gördüm — {0} uyusun  ",
    "Open log file": "Günlük dosyasını aç",
    "Settings": "Ayarlar",
    "{0}: {1} new alert(s) below": "{0}: {1} yeni uyarı var, aşağıda",
    "All quiet. {0} is asleep.": "Her şey sakin. {0} uyuyor.",
    "No alerts yet.\n{0} is fast asleep.": "Henüz hiç uyarı yok.\n{0} mışıl mışıl uyuyor.",
    "⏸ Paused: {0} (PID {1})   ": "⏸ Duraklatıldı: {0} (PID {1})   ",
    "Resume": "Devam ettir",
    "{0:%Y-%m-%d %H:%M:%S}": "{0:%d.%m.%Y %H:%M:%S}",
    "   (new)": "   (yeni)",
    "What should I do? ": "Ne yapmalıyım? ",
    "In short: ": "Yorum: ",
    "In short: {0}": "Yorum: {0}",
    "\n\nIn short: {0}": "\n\nYorum: {0}",
    "Pause: {0} (PID {1})": "Duraklat: {0} (PID {1})",
    "✓ Known: I won't bark at this any more.\n": "✓ Tanıdık: bunun için artık havlamam.\n",
    "I know this one": "Bunu tanıyorum",
    "Welcome": "Hoş geldin",
    "Your new dog is here!": "Yeni köpeğin geldi!",
    "Hi! I'm your PC's new watchdog.": "Merhaba! Bilgisayarının yeni bekçi köpeğiyim.",
    "I nap in the tray and bark when something looks wrong.\nWhat will you call me? Your own dog's name is perfect.":
        "Görev çubuğunda uyurum, şüpheli bir şey olursa havlarım.\nBana ne isim verirsin? Kendi köpeğinin adı da olur.",
    "Couldn't save: {0}": "Kaydedemedim: {0}",
    "  Start guarding  ": "  Nöbete başla  ",
    "Known things": "Tanıdıklar",
    "Known things…": "Tanıdıklar…",
    "I don't bark at these, I only log them.": "Bunlar için havlamam, sadece günlüğe yazarım.",
    "Remove selected (bark again)": "Seçileni listeden çıkar (yeniden havla)",
    "Phone notifications": "Telefona bildirim",
    "On. HIGH alerts are sent by Telegram to: {0}": "Açık. YÜKSEK uyarılar Telegram ile şu kişiye gidiyor: {0}",
    "Disconnect": "Bağlantıyı kes",
    "HIGH alerts from this PC are sent to your phone by Telegram.\n\n1. In Telegram, send /newbot to @BotFather and create a bot.\n2. Paste the bot token it gives you below and click Connect.\n\nWhat is sent: the PC's name and the alert's title, short description and comment. These may contain a user name, program name or IP address, and they pass through Telegram's servers.\nIf someone else uses this PC, let them know. The right-click menu shows that this is on.":
        "Bu bilgisayardaki YÜKSEK uyarılar Telegram ile telefonuna gelir.\n\n1. Telegram'da @BotFather'a /newbot yaz ve bir bot oluştur.\n2. Verdiği bot anahtarını aşağıya yapıştır ve Bağlan'a bas.\n\nGönderilenler: bilgisayarın adı, uyarının başlığı, kısa açıklaması ve yorumu. Bunların içinde kullanıcı adı, program adı veya IP adresi olabilir ve Telegram'ın sunucularından geçer.\nBu bilgisayarı başkası kullanıyorsa ona haber ver. Ayarın açık olduğu sağ tık menüsünde görünür.",
    "In Telegram, open @{0}, press Start and send this code:\n\n{1}\n\nWaiting…":
        "Telegram'da @{0} botunu aç, Başlat'a bas ve şu kodu gönder:\n\n{1}\n\nBekliyorum…",
    "Connected: {0}. A test message was sent.": "Bağlandı: {0}. Deneme mesajı gönderildi.",
    "Something unexpected went wrong; I wrote it to errors.log.": "Beklenmeyen bir hata oldu; errors.log dosyasına yazdım.",
    "Connect": "Bağlan",
    "{0} — all quiet": "{0} — her şey sakin",
    "Settings changed": "Ayarlar değiştirildi",
    "on": "açık",
    "off": "kapalı",
    "Hi, I'm {0}!": "Merhaba, ben {0}!",
    "I'm on guard. I'll bark if something looks wrong.": "Nöbetteyim. Şüpheli bir şey olursa havlarım.",
    "Program paused": "Program duraklatıldı",
    "Program resumed": "Program devam ettirildi",
    "I couldn't resume some parts: ": "Bazı parçaları devam ettiremedim: ",
    "{0} — {1} alert(s)! Click to see": "{0} — {1} uyarı! Görmek için tıkla",
    "{0} isn't well: can't watch {1}": "{0} iyi değil: {1} izlenemiyor",
    "{0}\nClick {1}'s icon for details.": "{0}\nAyrıntı için {1} simgesine tıkla.",
    "{0} new alerts": "{0} yeni uyarı",
    "{0}\nClick {1}'s icon to see them all.": "{0}\nHepsini görmek için {1} simgesine tıkla.",
    "No administrator rights": "Yönetici yetkisi yok",
    "I can't watch the security log. Install with install.ps1 for full protection.":
        "Güvenlik günlüğü izlenemiyor. Tam koruma için install.ps1 ile kur.",
    "Watchdog started": "Watchdog başladı",
    "admin={0}": "yönetici={0}",
    "The dog was restarted": "Köpek yeniden başlatıldı",
    "{0} had stopped unexpectedly and is now back on guard.": "{0} beklenmedik şekilde durmuştu; şimdi yine nöbette.",
    "Most likely a bug. But some malware also tries to shut down security tools, so take care if there were other alerts around the same time.":
        "Büyük olasılıkla bir program hatası. Ama bazı zararlı programlar da güvenlik araçlarını kapatmaya çalışır; aynı saatlerde başka uyarı varsa dikkat et.",
    "Watcher recovered": "Nöbetçi düzeldi",
    "Watcher not working": "Nöbetçi çalışmıyor",
    "can't read {0}: {1}": "{0} okunamıyor: {1}",

    # --- weekly report ---
    "Weekly report": "Haftalık özet",
    "{0}×: {1}": "{0} kez: {1}",
    "Defender: status could not be read": "Defender: durumu okunamadı",
    "Defender: on (definitions {0} day(s) old)": "Defender: açık (tanımlar {0} günlük)",
    "Defender's virus definitions are out of date.": "Defender'ın virüs tanımları eski.",
    "Defender's real-time protection is off (normal if you use another antivirus).":
        "Defender'ın gerçek zamanlı koruması kapalı (başka antivirüs kullanıyorsan normal).",
    "Firewall is off: {0} network.": "Güvenlik duvarı kapalı: {0} ağ.",
    "Firewall: on": "Güvenlik duvarı: açık",
    "Windows last installed updates {0} day(s) ago": "Windows en son {0} gün önce güncelleme kurdu",
    "Windows hasn't installed updates for a long time.": "Windows uzun süredir güncelleme kurmamış.",
    "Windows updates: status could not be read": "Windows güncellemeleri: durumu okunamadı",
    "Windows reports that a drive is unhealthy; make a backup.": "Windows bir diskin sağlıklı olmadığını bildiriyor; yedek al.",
    "Disk health: {0}": "Disk sağlığı: {0}",
    "healthy": "sağlıklı",
    "problem": "sorunlu",
    "{0} has {1:.0f} GB free ({2:.0f}%)": "{0} sürücüsünde {1:.0f} GB boş (%{2:.0f})",
    "{0} can't watch: {1}.": "{0} şunları izleyemiyor: {1}.",
    "ATTENTION: {0}": "DİKKAT: {0}",
    "I suggest looking at the ATTENTION lines above.": "Yukarıda DİKKAT yazan konulara bakmanı öneririm.",
    "There were HIGH alerts this week; make sure you recognize them all.":
        "Bu hafta YÜKSEK uyarı var; hepsini tanıdığından emin ol.",
    "A quiet week. I saw nothing that needs attention.": "Sakin bir hafta. Dikkat gerektiren bir şey görmedim.",
    "Last 7 days: {0} high, {1} medium alerts.": "Son 7 günde {0} yüksek, {1} orta uyarı.",

    # --- tray menu ---
    "Home network not watched": "Ev ağı izlenmiyor",
    "I no longer look for new devices.": "Ağa katılan cihazlara artık bakmıyorum.",
    "Saved as your home network": "Bu ağ evin olarak kaydedildi",
    "I'll learn your devices for the first 24 hours, then tell you about new ones.":
        "İlk 24 saat cihazları tanıyacağım, sonra yenilerini haber vereceğim.",
    "No network found": "Ağ bulunamadı",
    "Connect to your home Wi-Fi first, then try again.": "Önce evdeki Wi-Fi'a bağlan, sonra yeniden dene.",
    "Status: {0}": "Durum: {0}",
    "ALERT — ": "ALARM — ",
    " alert(s)": " uyarı",
    "asleep 💤": "uyuyor 💤",
    "Show alerts": "Uyarıları göster",
    "Let {0} sleep (I've seen the alerts)": "{0} uyusun (uyarıları gördüm)",
    "Show weekly report now": "Haftalık özeti şimdi göster",
    "Settings…": "Ayarlar…",
    "This is my home network, report new devices": "Bu ağ evim, yeni cihazları haber ver",
    "Phone notifications: on ({0})": "Telefona bildirim: açık ({0})",
    "Phone notifications: off…": "Telefona bildirim: kapalı…",
    "Quiet at night ({0}:00–{1}:00)": "Gece sessiz modu ({0}:00–{1}:00)",
    "Bark at HIGH alerts even when muted": "YÜKSEK uyarıda ses kapalı olsa da havla",
    "Unmute": "Sesi aç",
    "Mute for 1 hour": "1 saat sessize al",
    "Test alarm": "Test alarmı",
    "Exit": "Çıkış",
    "Woof woof! I'm {0}, on guard.": "Hav hav! Ben {0}, nöbetteyim.",

    # --- scheduled tasks ---
    "at sign-in": "oturum açılınca",
    "at startup": "bilgisayar açılınca",
    "at a set time": "belirli saatte",
    "on a schedule": "düzenli aralıklarla",
    "as soon as it is registered": "kaydedilir kaydedilmez",
    "when the PC is idle": "bilgisayar boştayken",
    "when an event occurs": "bir olay olunca",
    "on lock/unlock": "kilit açılınca/kapanınca",
    "manually or by another program": "elle veya başka bir program tarafından",
    "Task: {0}": "Görev: {0}",
    "Command: {0}": "Komut: {0}",
    "Runs: {0}": "Ne zaman çalışır: {0}",
    "Rights: administrator": "Yetki: yönetici",
    "Author (as claimed by the task): {0}": "Yazar (görevin kendi beyanı): {0}",
    "The task runs a Windows component (COM) instead of a program; I can't see from here what it does.":
        "Görev bir program yerine bir Windows bileşeni (COM) çalıştırıyor; ne yaptığını buradan göremiyorum.",
    "New scheduled task": "Yeni zamanlanmış görev",
    "Scheduled task changed": "Zamanlanmış görev değiştirildi",

    # --- ransomware trap ---
    "{0} (PID {1}, {2:.1f} MB/s)": "{0} (PID {1}, {2:.1f} MB/sn)",
    "no obvious program": "belirgin bir program yok",
    "{0}: content changed": "{0}: içeriği değişti",
    "{0}: deleted or renamed": "{0}: silindi veya adı değişti",
    "Folder: {0}": "Klasör: {0}",
    "New files in the folder: ": "Klasördeki yeni dosyalar: ",
    "Writing most to disk right now (doesn't mean they're guilty): ":
        "Şu an diske en çok yazanlar (suçlu oldukları anlamına gelmez): ",
    "Writing most to disk right now (doesn't mean they're guilty): {0}":
        "Şu an diske en çok yazanlar (suçlu oldukları anlamına gelmez): {0}",
    "Something touched the ransomware trap!": "Fidye yazılımı tuzağına dokunuldu!",
    "{0} decoy file(s) changed or deleted.": "{0} tuzak dosyası değişti veya silindi.",
    "Nobody normally touches these files. If you or someone at home deleted or moved the folder, all is well. If not, a program may be encrypting your documents right now.":
        "Bu dosyalara normalde kimse dokunmaz. Sen veya evden biri klasörü sildiyse ya da taşıdıysa sorun yok. Değilse bir program şu anda belgelerini şifreliyor olabilir.",

    "Windows is blocking the ransomware trap": "Windows fidye yazılımı tuzağını engelliyor",
    "Controlled folder access doesn't let {0} put decoy files in Documents.":
        "Denetimli klasör erişimi, {0} adlı bekçinin Belgeler'e tuzak dosyaları koymasına izin vermiyor.",
    "Program to allow: {0}": "İzin verilecek program: {0}",
    "To use the trap, open Windows Security > Virus & threat protection > Manage ransomware protection > Allow an app through Controlled folder access, and add the program above. If you don't want the trap, turn it off in Settings > Watchers.":
        "Tuzağı kullanmak için Windows Güvenliği > Virüs ve tehdit koruması > Fidye yazılımı korumasını yönet > Bir uygulamaya denetimli klasör erişimi izni ver'i açıp yukarıdaki programı ekle. Tuzağı istemiyorsan Ayarlar > Nöbetçiler'den kapat.",
    "This isn't an attack. Controlled folder access is Windows' own ransomware protection and it keeps working; only my decoy files are missing. I'll try again every 10 minutes.":
        "Bu bir saldırı değil. Denetimli klasör erişimi, Windows'un kendi fidye yazılımı koruması ve çalışmaya devam ediyor; eksik olan yalnızca benim tuzak dosyalarım. 10 dakikada bir yeniden denerim.",
    "blocked by Controlled folder access": "Denetimli klasör erişimi engelliyor",

    # --- USB ---
    "USB stick or drive": "USB bellek veya disk",
    "USB keyboard": "USB klavye",
    "USB network adapter": "USB ağ bağdaştırıcısı",
    "Phone, camera or portable device": "Telefon, kamera veya taşınabilir aygıt",
    "Normal if you plugged in a new keyboard. If you didn't, take it seriously: some malicious USB devices pose as a keyboard and type commands for you. Gaming mice and wireless receivers can also show up as keyboards.":
        "Yeni bir klavye taktıysan normal. Klavye takmadıysan ciddiye al: bazı zararlı USB aygıtları kendini klavye gibi tanıtıp senin yerine komut yazar. Oyun fareleri ve kablosuz alıcılar da klavye görünebilir.",
    "All is well if you plugged it in. Never open a stick you found or don't recognize.":
        "Kendin taktıysan sorun yok. Bulduğun veya tanımadığın bir belleği açma.",
    "Your internet traffic may pass through this device. If you didn't plug it in, remove it.":
        "İnternet trafiğin bu aygıttan geçebilir. Kendin takmadıysan çıkar.",
    "All is well if you plugged it in.": "Kendin taktıysan sorun yok.",
    "USB plugged in: {0}": "USB takıldı: {0}",
    "Device: {0}": "Aygıt: {0}",
    "Type: {0}": "Tür: {0}",
    "ID: {0}": "Kimlik: {0}",
    "Seen before: ": "Daha önce ",
    "yes": "takılmıştı",
    "never": "hiç takılmamıştı",

    # --- home network ---
    "New device on your home network": "Ev ağına yeni cihaz katıldı",
    "Unknown name": "Adı bilinmiyor",
    "Device name: {0}": "Cihaz adı: {0}",
    " (randomized privacy address)": " (rastgele üretilmiş gizlilik adresi)",
    "Most likely a phone or tablet: they change addresses for privacy, so a device you know can look new. ":
        "Büyük olasılıkla bir telefon veya tablet: bunlar gizlilik için adres değiştirir, bu yüzden tanıdığın bir cihaz da yeni görünebilir. ",
    "If someone at home just connected a new device, that's it. If nobody knows about it, change your Wi-Fi password.":
        "Az önce evde yeni bir cihaz bağlandıysa odur. Kimsenin haberi yoksa Wi-Fi şifreni değiştir.",

    # --- disk ---
    "Your documents may be getting scrambled!": "Belgelerin bozuluyor olabilir!",
    "Many documents changed at once": "Kısa sürede çok belge değişti",
    "changed": "içeriği değişen",
    "renamed": "adı değişen",
    "deleted or moved": "silinen veya taşınan",
    "Content doesn't match the file type: {0} file(s) (e.g. {1})": "İçeriği türüne uymayan: {0} dosya (örnek: {1})",
    "New extensions: ": "Yeni uzantılar: ",
    "(none)": "(yok)",
    "Folder: {0} ({1})": "Klasör: {0} ({1})",
    "Changes came too fast to count them all; the real number may be higher":
        "Değişiklikler çok hızlı olduğu için hepsini sayamadım; gerçek sayı daha fazla olabilir",
    "{0} documents changed in the last minute.": "Son 1 dakikada {0} belge değişti.",
    "Many documents have scrambled content or strange extensions. That is exactly how ransomware behaves. Unless you're running something that encrypts or converts files on purpose, take this seriously.":
        "Belgelerin içi veya uzantısı toplu olarak bozulmuş görünüyor. Fidye yazılımı tam olarak böyle davranır. Dosyaları bilerek şifreleyen veya dönüştüren bir program çalıştırmadıysan ciddiye al.",
    "The files look intact or couldn't be checked. Bulk deleting, moving, photo editing, backups and cloud sync all cause this. If you weren't doing any of that, take a look.":
        "Dosyaların içi sağlam görünüyor ya da denetlenemedi. Toplu silme, taşıma, fotoğraf düzenleme, yedekleme veya bulut eşitlemesi buna yol açar. O sırada böyle bir şey yapmadıysan bak.",
    "A program is writing a lot to disk": "Bir program diske çok yazıyor",
    "{0} wrote about {1:.1f} GB in the last 5 minutes.": "{0} son 5 dakikada yaklaşık {1:.1f} GB yazdı.",
    "closed": "kapanmış",
    " Game downloads, updates, backups and video editing write a lot. The number may include transfers that never reached the disk. I know this program now and won't warn about it again.":
        " Oyun indirme, güncelleme, yedekleme ve video işleme çok yazar. Sayıya programın diske gitmeyen aktarımları da karışabilir. Bu programı artık tanıyorum, bir daha uyarmam.",
    "Drive: {0}": "Disk: {0}",
    "Free space: {0:.1f} GB / {1:.0f} GB": "Boş alan: {0:.1f} GB / {1:.0f} GB",
    "Disk is filling up fast": "Disk hızla doldu",
    "{0} lost {1:.0f} GB of free space in the last hour.": "{0} sürücüsünde son 1 saatte {1:.0f} GB azaldı.",
    "Writing most right now: {0}": "Şu an en çok yazanlar: {0}",
    "Normal if you downloaded a big game, video or update. If not, find out what is using the space.":
        "Büyük bir oyun, video veya güncelleme indirdiysen normal. İndirmediysen yeri neyin doldurduğunu bul.",
    "Disk almost full": "Disk dolmak üzere",
    "{0} has {1:.1f} GB of free space left.": "{0} sürücüsünde {1:.1f} GB boş yer kaldı.",
    "This isn't a sign of an attack. But when the disk is full, Windows slows down and updates can't install.":
        "Bu bir saldırı işareti değil. Ama disk dolarsa Windows yavaşlar ve güncellemeler kurulamaz.",
    "Possible disk failure": "Disk arızası belirtisi",
    "Windows reports that the drive '{0}' is unhealthy.": "Windows '{0}' diskinin sağlıklı olmadığını bildiriyor.",
    "Event: {0} {1}": "Kayıt: {0} {1}",
    "This isn't an attack; it may be a hardware problem. The drive could fail suddenly, so copy your important files somewhere else first.":
        "Bu bir saldırı değil, donanım sorunu olabilir. Disk aniden bozulabilir; önce önemli dosyalarını başka bir yere kopyala.",
    "A bad block was found on the disk.": "Diskte bozuk bir alan bulundu.",
    "The drive reported that it may fail soon.": "Disk yakında bozulabileceğini bildirdi.",
    "Corruption was found in a drive's file system.": "Bir sürücünün dosya sisteminde bozulma bulundu.",

    # --- pets ---
    "Dog — Lovable mix": "Köpek — Sevimli karışık",
    "Dog — Golden Retriever": "Köpek — Golden Retriever",
    "Dog — White Labrador": "Köpek — Beyaz Labrador",
    "Dog — Black Labrador": "Köpek — Siyah Labrador",
    "Dog — Kangal": "Köpek — Kangal",
    "Dog — Husky": "Köpek — Husky",
    "Dog — German Shepherd": "Köpek — Alman Çoban",
    "Dog — Corgi": "Köpek — Corgi",
    "Dog — Beagle": "Köpek — Beagle",
    "Dog — Dalmatian": "Köpek — Dalmaçyalı",
    "Dog — Poodle": "Köpek — Kaniş",
    "Dog — Dachshund": "Köpek — Dachshund (sosis)",
    "Cat — Tabby": "Kedi — Tekir",
    "Cat — Orange tabby": "Kedi — Sarman",
    "Cat — Black": "Kedi — Siyah",
    "Cat — Tuxedo": "Kedi — Smokin",
    "Cat — Turkish Van": "Kedi — Van kedisi",
    "Cat — Calico": "Kedi — Üç renkli",
    "Cat — Siamese": "Kedi — Siyam",
    "Cat — British Shorthair": "Kedi — British Shorthair",
    "🐶 Dog": "🐶 Köpek",
    "🐱 Cat": "🐱 Kedi",
    "Pet and breed": "Hayvan ve ırk",

    # --- new programs and Defender exclusions ---
    "New programs": "Yeni programlar",
    "Defender exclusions": "Defender istisnaları",
    "New program installed": "Yeni program kuruldu",
    "{0} more programs were installed at the same time.": "Aynı anda {0} program daha kuruldu.",
    "Large packages install many parts together. If you didn't just install anything, check Settings > Apps.":
        "Büyük paketler birçok parçayı birlikte kurar. Az önce bir şey kurmadıysan Ayarlar > Uygulamalar'dan bak.",
    "Publisher (as claimed by the program): {0}": "Yayıncı (programın kendi beyanı): {0}",
    "Version: {0}": "Sürüm: {0}",
    "If you just installed it, all is well. If not, it may have come along with another program; you can remove it in Settings > Apps.":
        "Az önce sen kurduysan sorun yok. Kurmadıysan başka bir programın yanında gelmiş olabilir; Ayarlar > Uygulamalar'dan kaldırabilirsin.",
    "If you know it, there's nothing to do. If you don't, remove it in Settings > Apps.":
        "Tanıyorsan yapman gereken bir şey yok. Tanımıyorsan Ayarlar > Uygulamalar'dan kaldır.",
    "Defender exclusion added": "Defender'a istisna eklendi",
    "If you didn't add it, it's serious: remove it in Windows Security > Virus & threat protection > Manage settings > Exclusions, then run a full scan.":
        "Sen eklemediysen ciddi: Windows Güvenliği > Virüs ve tehdit koruması > Ayarları yönet > Dışlamalar'dan kaldır, sonra tam tarama yap.",
    "Defender no longer scans this. Some games and developer tools ask for this to run faster, but malware does the same to hide.":
        "Defender artık burayı taramaz. Bazı oyunlar ve geliştirme araçları bunu hız için ister, ama zararlı programlar da saklanmak için aynısını yapar.",
    "This exclusion is very broad: a malicious file could easily end up here.":
        "Bu istisna çok geniş: zararlı bir dosya buraya kolayca yerleşebilir.",
    "Folder or file": "Klasör veya dosya",
    "File extension": "Dosya uzantısı",
    "Running program": "Çalışan program",
    "Defender exclusion: {0}": "Defender istisnası: {0}",
    "Tell me about newly installed programs": "Yeni kurulan programları haber ver",
    "A quiet notification, no alarm.": "Sessizce bildirir, alarm çalmaz.",
    "Watch Defender exclusions": "Defender istisnalarını izle",
    "Sounds the alarm if something is added that Defender won't scan.": "Defender'ın taramayacağı bir yer eklenirse alarm verir.",

    # --- security report card ---
    "Security report card": "Güvenlik karnesi",
    "Checking your protection…": "Korumalara bakıyorum…",
    "Open setting": "Ayarı aç",
    "I only look and never change your settings. A high score doesn't mean you can't be attacked.":
        "Yalnızca bakar, hiçbir ayarı değiştirmem. Yüksek puan saldırı olmayacağı anlamına gelmez.",
    "Security report card: {0} out of 100": "Güvenlik karnesi: 100 üzerinden {0}",
    " (last time: {0})": " (önceki: {0})",
    "Couldn't check: {0}": "Bakamadım: {0}",
    "Virus protection: {0}": "Virüs koruması: {0}",
    "Virus protection is off": "Virüs koruması kapalı",
    "This matters most. Turn on real-time protection in Windows Security.":
        "En önemli eksik bu. Windows Güvenliği'nden gerçek zamanlı korumayı aç.",
    "Virus definitions are up to date": "Virüs tanımları güncel",
    "Virus definitions are {0} days old": "Virüs tanımları {0} günlük",
    "Run Windows Update; it refreshes the definitions.": "Windows Update'i çalıştır; tanımlar onunla yenilenir.",
    "Firewall is on": "Güvenlik duvarı açık",
    "Firewall is off for at least one network type": "Güvenlik duvarı en az bir ağ türünde kapalı",
    "Turn it on for all networks in Windows Security.": "Windows Güvenliği'nden bütün ağlar için aç.",
    "Windows updates are being installed": "Windows güncellemeleri kuruluyor",
    "No Windows updates installed for {0} days": "{0} gündür Windows güncellemesi kurulmamış",
    "Check for updates and install what's waiting.": "Güncellemeleri denetle ve bekleyenleri kur.",
    "Programs must ask to become administrator (UAC)": "Programlar yönetici olmak için izin istiyor (UAC)",
    "The administrator prompt (UAC) is off": "Yönetici izni sorusu (UAC) kapalı",
    "While it's off, any program can become administrator without asking. Move the slider back to the default.":
        "Kapalıyken her program sana sormadan yönetici olabilir. Kaydırıcıyı varsayılana getir.",
    "The Windows drive is encrypted": "Windows diski şifreli",
    "The Windows drive isn't encrypted": "Windows diski şifreli değil",
    "If the PC is stolen, your files can be read. If you turn it on, be sure to keep the recovery key somewhere else.":
        "Bilgisayar çalınırsa dosyaların okunabilir. Açarsan kurtarma anahtarını mutlaka başka bir yerde sakla.",
    "Remote Desktop is off": "Uzak Masaüstü kapalı",
    "Remote Desktop is on": "Uzak Masaüstü açık",
    "Turn it off if you don't use it; if you do, you can ignore this.":
        "Kullanmıyorsan kapat; kullanıyorsan bunu görmezden gelebilirsin.",
    "Windows asks you to sign in": "Windows açılırken şifre soruyor",
    "Windows signs in without a password": "Windows şifre sormadan açılıyor",
    "Anyone who turns on the PC gets into your account. Use netplwiz to require a password.":
        "Bilgisayarı açan herkes hesabına girer. netplwiz ile şifre sormasını sağla.",
    "Secure Boot is on": "Güvenli Önyükleme açık",
    "Secure Boot is off": "Güvenli Önyükleme kapalı",
    "It's turned on in the PC's BIOS/UEFI settings. If you're not sure, ask someone who knows.":
        "Bilgisayarın BIOS/UEFI ayarlarından açılır. Emin değilsen bilen birine sor.",
    "Drives are healthy": "Diskler sağlıklı",
    "Windows reports an unhealthy drive": "Windows bir diskin sağlıklı olmadığını bildiriyor",
    "Back up your important files now.": "Önemli dosyalarını hemen yedekle.",
    "Defender has {0} exclusion(s), none of them very broad": "Defender'da {0} istisna var, hiçbiri çok geniş değil",
    "Defender has no exclusions": "Defender'da istisna yok",
    "Defender has a very broad exclusion: {0}": "Defender'da çok geniş istisna var: {0}",
    "Malicious files can sit there unnoticed. If you didn't add it, remove it.":
        "Zararlı dosyalar burada fark edilmeden durabilir. Sen eklemediysen kaldır.",
    "I couldn't get enough information, so I'm not giving a score.": "Yeterince bilgi alamadım, bu yüzden puan vermiyorum.",
    "Your basic protection is in great shape.": "Temel korumaların çok iyi durumda.",
    "Good, with a few gaps.": "İyi durumda, ama birkaç eksik var.",
    "There are important gaps. Start with the red lines.": "Önemli eksikler var. Listedeki kırmızı satırlardan başla.",

    # --- phone ---
    "The bot token was rejected.": "Bot anahtarı kabul edilmedi.",
    "Telegram returned an error ({0}).": "Telegram hata verdi ({0}).",
    "Couldn't reach Telegram. Check your internet connection.": "Telegram'a ulaşılamadı. İnternet bağlantını kontrol et.",
    "That doesn't look like a bot token. Paste the whole line BotFather gave you.":
        "Bu bir bot anahtarına benzemiyor. BotFather'ın verdiği satırın tamamını yapıştır.",
    "🐕 {0} is connected. HIGH alerts from {1} will arrive here.":
        "🐕 {0} bağlandı. {1} bilgisayarındaki YÜKSEK uyarılar buraya gelecek.",
    "No code arrived. You can try again.": "Kod gelmedi. Yeniden deneyebilirsin.",
    "🐶 {0} barked — {1}\n{2:%Y-%m-%d %H:%M}\n\n{3}\n{4}": "🐶 {0} havladı — {1}\n{2:%d.%m.%Y %H:%M}\n\n{3}\n{4}",

    # --- pausing ---
    "This program is no longer running.": "Bu program artık çalışmıyor.",
    "Windows or the watchdog needs this program; pausing it could freeze the PC.":
        "Bu, Windows'un veya bekçi köpeğinin ihtiyaç duyduğu bir program; duraklatırsam bilgisayar kilitlenebilir.",
    "Windows didn't let me pause this program.": "Windows bu programı duraklatmama izin vermedi.",

    # --- settings ---
    "Sound": "Ses",
    "Watchers": "Nöbetçiler",
    "Disk": "Disk",
    "Alerts": "Uyarılar",
    "Appearance": "Görünüm",
    "Language": "Dil",
    "Bark at alerts": "Uyarıda havla",
    "Bark at HIGH alerts even when the PC is muted": "YÜKSEK uyarıda bilgisayarın sesi kapalı olsa da havla",
    "Unmutes briefly, then puts your volume back. Doesn't do this at night.":
        "Sesi kısa süreliğine açar, sonra eski hâline getirir. Gece modunda zorlamaz.",
    "Minimum volume for that bark (%)": "Zorla havlarken en düşük ses (%)",
    "Quiet at night": "Gece sessiz modu",
    "At night MEDIUM alerts are silent and HIGH alerts bark softly.":
        "Gece ORTA uyarılar sessizdir, YÜKSEK uyarılar kısık sesle havlar.",
    "Night starts (hour)": "Gece başlangıcı (saat)",
    "Night ends (hour)": "Gece bitişi (saat)",
    "Watch for new scheduled tasks": "Yeni zamanlanmış görevleri izle",
    "Watch for new USB devices": "Takılan USB aygıtlarını izle",
    "Puts decoy files in Documents. Turning it off removes the decoys that haven't changed.":
        "Belgeler'e tuzak dosyaları koyar. Kapatınca değişmemiş tuzak dosyalarını kaldırır.",
    "Watch for bulk document changes": "Belgelerin toplu değişmesini izle",
    "Watches Documents, Desktop and Pictures. Never changes your files.":
        "Belgeler, Masaüstü ve Resimler klasörlerine bakar. Dosyaları değiştirmez.",
    "Warn when this many documents change in 1 minute": "1 dakikada kaç belge değişince uyarayım",
    "If documents look scrambled, I don't wait for this number.": "Belgeler bozuluyor gibi görünüyorsa bu sayıyı beklemem.",
    "Watch for unusually heavy writing": "Alışılmadık yoğun yazmayı izle",
    "Learns your programs for the first 3 days and only logs.": "İlk 3 gün programları tanır, sadece günlüğe yazar.",
    "Warn when a program writes this many GB in 5 minutes": "5 dakikada kaç GB yazınca uyarayım",
    "Watch free space and disk health": "Boş alanı ve disk sağlığını izle",
    "Warn when free space drops below (%)": "Boş alan yüzde kaçın altına inince uyarayım",
    "Open the window automatically for HIGH alerts": "YÜKSEK uyarıda pencereyi kendiliğinden aç",
    "Show a weekly report": "Haftalık özet göster",
    "Warn after this many wrong passwords (in 10 minutes)": "Kaç yanlış şifrede uyarayım (10 dakikada)",
    "Don't repeat the same alert for (minutes)": "Aynı uyarıyı kaç dakika tekrarlamayayım",
    "IP addresses to ignore": "Uyarmayacağım IP adresleri",
    "Separate with commas. Only list your own devices: I won't bark at logins from these.":
        "Virgülle ayır. Yalnızca kendi cihazlarını yaz: bu adreslerden gelen girişlere havlamam.",
    "Programs allowed to open ports": "Port açınca uyarmayacağım programlar",
    "Separate with commas, e.g. spotify.exe": "Virgülle ayır, örnek: spotify.exe",
    "Dog's name": "Köpeğin adı",
    "Gentle sleeping animation": "Uyurken hafif animasyon",
    "{0}: must be 1 to 20 characters.": "{0}: 1 ile 20 harf arasında olmalı.",
    "{0}: '{1}' is not a valid IP address.": "{0}: '{1}' geçerli bir IP adresi değil.",
    "{0}: must be a number from {1} to {2}.": "{0}: {1} ile {2} arasında bir sayı olmalı.",
    "Night can't start and end at the same hour.": "Gece başlangıcı ve bitişi aynı saat olamaz.",
    "Try the bark": "Havlamayı dene",
    "Home network: ": "Ev ağı: ",
    "watching for new devices": "yeni cihazlar izleniyor",
    "not watched": "izlenmiyor",
    "Stop watching": "İzlemeyi bırak",
    "This is my home, watch it": "Bu ağ evim, izle",
    "Phone notifications: ": "Telefona bildirim: ",
    "on ({0})": "açık ({0})",
    "Phone…": "Telefon…",
    "  Save  ": "  Kaydet  ",
    "Close": "Kapat",
    "Settings could not be saved: {0}": "Ayarlar dosyaya yazılamadı: {0}",
    "{0} — Settings": "{0} — Ayarlar",
    "Saved. The new settings are already active.": "Kaydedildi. Yeni ayarlar hemen geçerli.",
}
