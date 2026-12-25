"""Kedi seçilince değişen metinler / Texts that change when the pet is a cat. Anahtar: Türkçe kaynak metin."""

CAT = {
    "tr": {
        "Kendin taktıysan \"Bunu tanıyorum\"a bas, bir daha havlamam. Takmadıysan aygıtı çıkar.":
            "Kendin taktıysan \"Bunu tanıyorum\"a bas, bir daha miyavlamam. Takmadıysan aygıtı çıkar.",
        "✓ Tanıdık: bunun için artık havlamam.\n": "✓ Tanıdık: bunun için artık miyavlamam.\n",
        "Yeni köpeğin geldi!": "Yeni kedin geldi!",
        "Merhaba! Bilgisayarının yeni bekçi köpeğiyim.": "Merhaba! Bilgisayarının yeni bekçi kedisiyim.",
        "Görev çubuğunda uyurum, şüpheli bir şey olursa havlarım.\nBana ne isim verirsin? Kendi köpeğinin adı da olur.":
            "Görev çubuğunda uyurum, şüpheli bir şey olursa miyavlarım.\nBana ne isim verirsin? Kendi kedinin adı da olur.",
        "Bunlar için havlamam, sadece günlüğe yazarım.": "Bunlar için miyavlamam, sadece günlüğe yazarım.",
        "Seçileni listeden çıkar (yeniden havla)": "Seçileni listeden çıkar (yeniden miyavla)",
        "Nöbetteyim. Şüpheli bir şey olursa havlarım.": "Nöbetteyim. Şüpheli bir şey olursa miyavlarım.",
        "Köpek yeniden başlatıldı": "Kedi yeniden başlatıldı",
        "YÜKSEK uyarıda ses kapalı olsa da havla": "YÜKSEK uyarıda ses kapalı olsa da miyavla",
        "Hav hav! Ben {0}, nöbetteyim.": "Miyav! Ben {0}, nöbetteyim.",
        "🐕 {0} bağlandı. {1} bilgisayarındaki YÜKSEK uyarılar buraya gelecek.":
            "🐈 {0} bağlandı. {1} bilgisayarındaki YÜKSEK uyarılar buraya gelecek.",
        "🐶 {0} havladı — {1}\n{2:%d.%m.%Y %H:%M}\n\n{3}\n{4}": "🐱 {0} miyavladı — {1}\n{2:%d.%m.%Y %H:%M}\n\n{3}\n{4}",
        "Bu, Windows'un veya bekçi köpeğinin ihtiyaç duyduğu bir program; duraklatırsam bilgisayar kilitlenebilir.":
            "Bu, Windows'un veya bekçi kedisinin ihtiyaç duyduğu bir program; duraklatırsam bilgisayar kilitlenebilir.",
        "Uyarıda havla": "Uyarıda miyavla",
        "YÜKSEK uyarıda bilgisayarın sesi kapalı olsa da havla": "YÜKSEK uyarıda bilgisayarın sesi kapalı olsa da miyavla",
        "Zorla havlarken en düşük ses (%)": "Zorla miyavlarken en düşük ses (%)",
        "Gece ORTA uyarılar sessizdir, YÜKSEK uyarılar kısık sesle havlar.":
            "Gece ORTA uyarılar sessizdir, YÜKSEK uyarılar kısık sesle miyavlar.",
        "Virgülle ayır. Yalnızca kendi cihazlarını yaz: bu adreslerden gelen girişlere havlamam.":
            "Virgülle ayır. Yalnızca kendi cihazlarını yaz: bu adreslerden gelen girişlere miyavlamam.",
        "Köpeğin adı": "Kedinin adı",
        "Havlamayı dene": "Miyavlamayı dene",
    },
    "en": {
        "Kendin taktıysan \"Bunu tanıyorum\"a bas, bir daha havlamam. Takmadıysan aygıtı çıkar.":
            "If you plugged it in, click \"I know this one\" and I won't meow at it again. If you didn't, unplug it.",
        "✓ Tanıdık: bunun için artık havlamam.\n": "✓ Known: I won't meow at this any more.\n",
        "Yeni köpeğin geldi!": "Your new cat is here!",
        "Merhaba! Bilgisayarının yeni bekçi köpeğiyim.": "Hi! I'm your PC's new watchcat.",
        "Görev çubuğunda uyurum, şüpheli bir şey olursa havlarım.\nBana ne isim verirsin? Kendi köpeğinin adı da olur.":
            "I nap in the tray and meow when something looks wrong.\nWhat will you call me? Your own cat's name is perfect.",
        "Bunlar için havlamam, sadece günlüğe yazarım.": "I don't meow at these, I only log them.",
        "Seçileni listeden çıkar (yeniden havla)": "Remove selected (meow again)",
        "Nöbetteyim. Şüpheli bir şey olursa havlarım.": "I'm on guard. I'll meow if something looks wrong.",
        "Köpek yeniden başlatıldı": "The cat was restarted",
        "YÜKSEK uyarıda ses kapalı olsa da havla": "Meow at HIGH alerts even when muted",
        "Hav hav! Ben {0}, nöbetteyim.": "Meow! I'm {0}, on guard.",
        "🐕 {0} bağlandı. {1} bilgisayarındaki YÜKSEK uyarılar buraya gelecek.":
            "🐈 {0} is connected. HIGH alerts from {1} will arrive here.",
        "🐶 {0} havladı — {1}\n{2:%d.%m.%Y %H:%M}\n\n{3}\n{4}": "🐱 {0} meowed — {1}\n{2:%Y-%m-%d %H:%M}\n\n{3}\n{4}",
        "Bu, Windows'un veya bekçi köpeğinin ihtiyaç duyduğu bir program; duraklatırsam bilgisayar kilitlenebilir.":
            "Windows or the watchcat needs this program; pausing it could freeze the PC.",
        "Uyarıda havla": "Meow at alerts",
        "YÜKSEK uyarıda bilgisayarın sesi kapalı olsa da havla": "Meow at HIGH alerts even when the PC is muted",
        "Zorla havlarken en düşük ses (%)": "Minimum volume for that meow (%)",
        "Gece ORTA uyarılar sessizdir, YÜKSEK uyarılar kısık sesle havlar.":
            "At night MEDIUM alerts are silent and HIGH alerts meow softly.",
        "Virgülle ayır. Yalnızca kendi cihazlarını yaz: bu adreslerden gelen girişlere havlamam.":
            "Separate with commas. Only list your own devices: I won't meow at logins from these.",
        "Köpeğin adı": "Cat's name",
        "Havlamayı dene": "Try the meow",
    },
}
