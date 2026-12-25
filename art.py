"""Köpek ve kedi simgeleri. Hepsi burada kodla çizilir (özgün çizim)."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

INK, BLUE, PINK = "#33231A", "#8FC1FF", "#F0728F"
N = 512  # büyük çizilip küçültülür

# Her ırk: ad ve görünüş. fur = tüy, dark = kulak ve kuyruk, light = ağız çevresi ve patiler
# ear: flop (sarkık), point (dik), curl (kıvırcık) — mark: yüzdeki desen — eyes: göz renkleri (yoksa koyu)
BREEDS: dict[str, dict] = {
    "dog_classic": dict(name="Köpek — Sevimli karışık", fur="#E2A45C", dark="#9A5B2C", light="#FFF1DC", ear="flop", mark="blaze"),
    "dog_golden": dict(name="Köpek — Golden Retriever", fur="#EDBE73", dark="#D49A4A", light="#FBE7C2", ear="flop"),
    "dog_labrador_white": dict(name="Köpek — Beyaz Labrador", fur="#FAF3E6", dark="#EBC9A0", light="#FFFFFF", ear="flop",
                               nose="#D4848C", eyes=("#A8743A", "#A8743A")),
    "dog_labrador": dict(name="Köpek — Siyah Labrador", fur="#43403F", dark="#2A2827", light="#5C5856", ear="flop", nose="#111111"),
    "dog_kangal": dict(name="Köpek — Kangal", fur="#E3C79C", dark="#4A3B33", light="#4A3B33", ear="flop", nose="#15100D", mark="mask"),
    "dog_husky": dict(name="Köpek — Husky", fur="#7C8794", dark="#59636F", light="#FFFFFF", ear="point", mark="spectacles",
                      eyes=("#6FC3F2", "#6FC3F2")),
    "dog_shepherd": dict(name="Köpek — Alman Çoban", fur="#C98E4E", dark="#3B302A", light="#3B302A", ear="point", nose="#120E0C",
                         mark="saddle"),
    "dog_corgi": dict(name="Köpek — Corgi", fur="#E59A4B", dark="#D08336", light="#FFFFFF", ear="point", mark="blaze"),
    "dog_beagle": dict(name="Köpek — Beagle", fur="#C98545", dark="#8A4F26", light="#FFFFFF", ear="flop", mark="blaze", back="#3B302A"),
    "dog_dalmatian": dict(name="Köpek — Dalmaçyalı", fur="#FFFFFF", dark="#33302E", light="#F1EFEC", ear="flop", mark="spots"),
    "dog_poodle": dict(name="Köpek — Kaniş", fur="#F6EDE3", dark="#E6D6C5", light="#FFFFFF", ear="curl", mark="curls"),
    "dog_dachshund": dict(name="Köpek — Dachshund (sosis)", fur="#9C5427", dark="#6F3817", light="#C98A55", ear="flop"),
    "cat_tabby": dict(name="Kedi — Tekir", fur="#A79684", dark="#5F5348", light="#EFE6DB", mark="stripes", eyes=("#B9CF5A",) * 2),
    "cat_orange": dict(name="Kedi — Sarman", fur="#F0A04B", dark="#CC7426", light="#FFF0DC", mark="stripes", eyes=("#D9B53C",) * 2),
    "cat_black": dict(name="Kedi — Siyah", fur="#3B3A40", dark="#29282D", light="#4C4B52", eyes=("#F1CB3E",) * 2),
    "cat_tuxedo": dict(name="Kedi — Smokin", fur="#3B3A40", dark="#29282D", light="#FFFFFF", mark="blaze", eyes=("#A6D26B",) * 2),
    "cat_van": dict(name="Kedi — Van kedisi", fur="#FFFFFF", dark="#EFE3D6", light="#FFFFFF", eyes=("#5DB7EC", "#EFA93A")),
    "cat_calico": dict(name="Kedi — Üç renkli", fur="#FFFFFF", dark="#E8944A", light="#FFFFFF", mark="calico", eyes=("#B9CF5A",) * 2),
    "cat_siamese": dict(name="Kedi — Siyam", fur="#F1E3CB", dark="#5B4438", light="#5B4438", mark="siamese", eyes=("#5DB7EC",) * 2),
    "cat_gray": dict(name="Kedi — British Shorthair", fur="#8D97A5", dark="#737D8B", light="#A3ADBA", eyes=("#EFA93A",) * 2),
}
DEFAULT_BREED = "dog_classic"
OUTLINE = "#B9A896"  # beyaz hayvanlar açık zeminde de görünsün


def kind(breed: str) -> str:
    return breed.split("_")[0]


def _z(d: ImageDraw.ImageDraw, x: float, y: float, s: float) -> None:
    d.line([(x, y), (x + s, y), (x, y + s), (x + s, y + s)], fill=BLUE, width=max(6, int(s / 4)), joint="curve")


def _clip(im: Image.Image, shape: tuple, draw) -> None:
    """Deseni yalnızca verilen elipsin içine çizer."""
    layer, mask = Image.new("RGBA", im.size, (0, 0, 0, 0)), Image.new("L", im.size, 0)
    draw(ImageDraw.Draw(layer))
    ImageDraw.Draw(mask).ellipse(shape, fill=255)
    im.paste(layer, (0, 0), Image.composite(layer.getchannel("A"), Image.new("L", im.size, 0), mask))


def _puffs(d: ImageDraw.ImageDraw, points, r: int, fill: str) -> None:
    for x, y in points:
        d.ellipse((x - r, y - r, x + r, y + r), fill=fill, outline=OUTLINE, width=5)


def sleeping(zs: int = 3, breath: int = 0, breed: str = DEFAULT_BREED) -> Image.Image:
    """Kıvrılmış uyuyan hayvan; zs = kaç tane z, breath = nefes alırken sırtın yükselmesi."""
    b, cat = BREEDS[breed], kind(breed) == "cat"
    fur, dark, light, mark = b["fur"], b["dark"], b["light"], b.get("mark")
    line = dict(outline=OUTLINE, width=7) if fur in ("#FFFFFF", "#F6EDE3", "#FAF3E6") else {}
    nose = b.get("nose", INK)
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if not cat:
        d.arc((330, 250, 505, 440), 250, 80, fill=dark, width=44)  # kuyruk
    body = (120, 190 - breath, 480, 480)
    d.ellipse(body, fill=fur, **line)

    def pattern(p: ImageDraw.ImageDraw) -> None:
        if mark == "stripes":
            for x in (265, 325, 385):
                p.arc((x - 60, 150 - breath, x + 60, 330), 290, 60, fill=dark, width=20)
        elif mark in ("saddle", "spectacles") or b.get("back"):
            p.ellipse((200, 130 - breath, 470, 335), fill=b.get("back", dark))
        elif mark == "spots":
            for x, y, r in ((300, 235, 20), (365, 270, 24), (320, 310, 16), (425, 330, 20), (395, 220, 13)):
                p.ellipse((x - r, y - r - breath, x + r, y + r - breath), fill=dark)
        elif mark == "calico":
            p.ellipse((250, 160 - breath, 380, 290), fill="#E8944A")
            p.ellipse((360, 210 - breath, 500, 330), fill="#3B3A40")
    _clip(im, body, pattern)
    d.ellipse((250, 330, 480, 480), fill=_shade(fur), **line)  # arka bacak
    if cat:  # kuyruk gövdenin önüne kıvrılır
        d.arc((150, 300, 500, 500), 10, 115, fill=dark, width=42)
    d.rounded_rectangle((60, 425, 330, 485), 30, fill=light, **line)  # ön patiler
    if cat:
        for x in (50, 165):  # dik kulaklar
            d.polygon([(x, 290), (x + 18, 165), (x + 95, 250)], fill=dark if mark == "siamese" else fur, **line)
            d.polygon([(x + 18, 262), (x + 25, 200), (x + 66, 245)], fill="#F2B5B5")
    elif b["ear"] == "point":
        d.polygon([(150, 270), (205, 130), (262, 290)], fill=dark)
    face = (20, 235, 260, 455)
    d.ellipse(face, fill=fur, **line)
    if mark == "stripes":
        _clip(im, face, lambda p: [p.line([(x, 225), (x + 4, 285)], fill=dark, width=15) for x in (110, 142, 174)])
    elif mark == "calico":
        _clip(im, face, lambda p: p.ellipse((150, 215, 290, 340), fill="#E8944A"))
    elif mark == "siamese":
        _clip(im, face, lambda p: p.ellipse((0, 300, 190, 480), fill=dark))
    if cat:
        d.ellipse((38, 355, 160, 445), fill=light)
        d.polygon([(78, 365), (112, 365), (95, 385)], fill="#D9707F")
        for y in (378, 402):
            d.line([(150, y), (215, y - 8 + (y - 378))], fill="#8F857C", width=6)
        d.arc((28, 305, 80, 350), 20, 160, fill=INK if fur != "#3B3A40" else "#E9E2D8", width=12)
        d.arc((118, 305, 180, 350), 20, 160, fill=INK if fur != "#3B3A40" else "#E9E2D8", width=12)
    else:
        d.ellipse((10, 340, 165, 460), fill=light)  # burun çevresi
        d.ellipse((8, 345, 72, 395), fill=nose)
        d.arc((95, 290, 160, 340), 20, 160, fill=INK if breed != "dog_labrador" else "#E9E2D8", width=13)  # kapalı göz
        if b["ear"] == "flop":
            d.ellipse((170, 235, 275, 420), fill=dark)
        elif b["ear"] == "curl":
            _puffs(d, ((215, 270), (240, 315), (220, 360), (235, 400)), 40, dark)
            _puffs(d, ((110, 240), (160, 225)), 42, fur)
    for i, (x, y, s) in enumerate([(255, 120, 56), (335, 60, 72), (425, 5, 80)]):
        if i < zs:
            _z(d, x, y, s)
    return im


def _shade(color: str) -> str:
    return "#" + "".join(f"{int(int(color[i:i + 2], 16) * .93):02X}" for i in (1, 3, 5))


def head(background: str, badge: str = "", breed: str = DEFAULT_BREED) -> Image.Image:
    """Uyanık yüz; renkli daire içinde."""
    b, cat = BREEDS[breed], kind(breed) == "cat"
    fur, dark, light, mark = b["fur"], b["dark"], b["light"], b.get("mark")
    nose = b.get("nose", INK)
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((4, 4, N - 4, N - 4), fill=background)
    face = (106, 125, 406, 425) if cat else (116, 90, 396, 420)
    if cat or b.get("ear") == "point":
        outer = dark if not cat or mark in ("siamese", "calico") else fur
        for s in (-1, 1):
            tip, inner, base = (256 + s * 140, 45), (256 + s * 35, 145), (256 + s * 148, 240)
            d.polygon([tip, inner, base], fill="#3B3A40" if mark == "calico" and s == 1 else outer)
            d.polygon([(256 + s * 124, 95), (256 + s * 72, 150), (256 + s * 126, 195)], fill="#F2B5B5")
    if b.get("ear") == "curl":
        _puffs(d, [(256 + s * x, y) for s in (-1, 1) for x, y in ((150, 190), (165, 250), (150, 305))], 48, dark)
    d.ellipse(face, fill=fur)

    def pattern(p: ImageDraw.ImageDraw) -> None:
        if mark == "blaze":
            p.polygon([(256, 95), (218, 260), (294, 260)], fill=light)
        elif mark == "spectacles":
            p.ellipse((130, 165, 262, 420), fill=light)
            p.ellipse((250, 165, 382, 420), fill=light)
        elif mark in ("mask", "saddle"):
            p.ellipse((150, 215, 362, 440), fill=dark)
            if mark == "saddle":
                p.ellipse((190, 40, 322, 165), fill=dark)
        elif mark == "siamese":
            p.ellipse((150, 185, 362, 440), fill=dark)
        elif mark == "stripes":
            for x in (206, 256, 306):
                p.line([(x, 110), (256 + (x - 256) * .8, 185)], fill=dark, width=20)
            for s in (-1, 1):
                for y in (285, 325):
                    p.line([(256 + s * 155, y - 10), (256 + s * 105, y)], fill=dark, width=15)
        elif mark == "spots":
            for x, y, r in ((190, 130, 17), (300, 125, 22), (350, 215, 18), (150, 270, 16), (355, 320, 15), (250, 165, 12)):
                p.ellipse((x - r, y - r, x + r, y + r), fill=dark)
        elif mark == "calico":
            p.ellipse((80, 90, 250, 270), fill="#E8944A")
            p.ellipse((290, 80, 440, 235), fill="#3B3A40")
    _clip(im, face, pattern)
    if b.get("ear") == "flop":
        d.ellipse((70, 95, 175, 325), fill=dark)
        d.ellipse((337, 95, 442, 325), fill=dark)
    elif b.get("ear") == "curl":
        _puffs(d, ((200, 105), (256, 85), (312, 105), (228, 130), (286, 130)), 42, fur)
    if cat:
        d.ellipse((180, 285, 262, 372), fill=light)
        d.ellipse((250, 285, 332, 372), fill=light)
        if mark == "siamese":
            d.ellipse((190, 270, 322, 372), fill=dark)
    else:
        d.ellipse((165, 240, 347, 425), fill=light)
    for x, color in zip((200, 312), b.get("eyes") or (None, None)):
        if cat:
            d.ellipse((x - 35, 205, x + 35, 275), fill=color, outline=INK, width=6)
            d.ellipse((x - 11, 210, x + 11, 270), fill="#1B1412")
            d.ellipse((x + 2, 217, x + 16, 231), fill="white")
        else:
            d.ellipse((x - 25, 185, x + 25, 240), fill=color or INK, outline="#F5EEE4" if breed == "dog_labrador" else INK, width=5)
            if color:
                d.ellipse((x - 12, 199, x + 12, 226), fill="#1B1412")
            d.ellipse((x - 2, 194, x + 14, 210), fill="white")
    pale = "#E9E2D8" if light in ("#4A3B33", "#3B302A", "#5B4438", "#5C5856", "#4C4B52") else INK
    if cat:
        d.polygon([(232, 290), (280, 290), (256, 318)], fill="#E88393")
        d.line([(256, 314), (256, 334)], fill=pale, width=8)
        d.arc((206, 300, 256, 352), 20, 150, fill=pale, width=9)
        d.arc((256, 300, 306, 352), 30, 160, fill=pale, width=9)
        for s in (-1, 1):
            for y, dy in ((315, -18), (335, 4)):
                d.line([(256 + s * 80, y), (256 + s * 178, y + dy)], fill="#F5EEE4" if fur == "#3B3A40" else "#8F857C", width=7)
    else:
        d.rounded_rectangle((226, 345, 286, 440), 30, fill=PINK)  # dil
        d.ellipse((214, 252, 298, 312), fill=nose)
        d.ellipse((232, 262, 256, 276), fill="#EDB4B8" if nose == "#D4848C" else "#6B625C")
        d.line([(256, 305), (256, 345)], fill=pale, width=11)
        d.arc((186, 290, 256, 355), 20, 150, fill=pale, width=11)
        d.arc((256, 290, 326, 355), 30, 160, fill=pale, width=11)
    if badge == "?":
        d.ellipse((330, 330, 508, 508), fill=INK)
        d.arc((378, 355, 460, 430), 180, 80, fill="white", width=22)
        d.line([(419, 425), (419, 445)], fill="white", width=22)
        d.ellipse((407, 462, 431, 486), fill="white")
    return im


def small(im: Image.Image, size: int = 64) -> Image.Image:
    return im.resize((size, size), Image.LANCZOS)


def icons(breed: str) -> dict:
    """Görev çubuğu simgeleri: uyku kareleri, alarm ve 'iyi değil'."""
    return {"frames": [small(sleeping(i, 14 if i in (1, 2) else 0, breed)) for i in range(4)],
            "alert": small(head("#DC2626", breed=breed)), "sick": small(head("#F0B414", "?", breed))}


if __name__ == "__main__":
    head("#2F6FDE").save(Path(__file__).resolve().parent / "installer" / "watchdog.ico",
                         sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)])
