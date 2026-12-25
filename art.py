"""Köpek simgeleri. Hepsi burada kodla çizilir (özgün çizim)."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

FUR, DARK, CREAM, INK, BLUE = "#E2A45C", "#9A5B2C", "#FFF1DC", "#33231A", "#8FC1FF"
N = 512  # büyük çizilip küçültülür


def _z(d: ImageDraw.ImageDraw, x: float, y: float, s: float) -> None:
    d.line([(x, y), (x + s, y), (x, y + s), (x + s, y + s)], fill=BLUE, width=max(6, int(s / 4)), joint="curve")


def sleeping(zs: int = 3, breath: int = 0) -> Image.Image:
    """Kıvrılmış uyuyan köpek; zs = kaç tane z, breath = nefes alırken sırtın yükselmesi."""
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.arc((330, 250, 505, 440), 250, 80, fill=DARK, width=44)  # kuyruk
    d.ellipse((120, 190 - breath, 480, 480), fill=FUR)
    d.ellipse((250, 330, 480, 480), fill="#D4934A")  # arka bacak
    d.rounded_rectangle((60, 425, 330, 485), 30, fill=CREAM)  # ön patiler
    d.ellipse((20, 235, 260, 455), fill=FUR)
    d.ellipse((10, 340, 165, 460), fill=CREAM)  # burun çevresi
    d.ellipse((8, 345, 72, 395), fill=INK)
    d.arc((95, 290, 160, 340), 20, 160, fill=INK, width=13)  # kapalı göz
    d.ellipse((170, 235, 275, 420), fill=DARK)  # kulak
    for i, (x, y, s) in enumerate([(255, 120, 56), (335, 60, 72), (425, 5, 80)]):
        if i < zs:
            _z(d, x, y, s)
    return im


def head(background: str, badge: str = "") -> Image.Image:
    """Uyanık köpek yüzü; renkli daire içinde."""
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((4, 4, N - 4, N - 4), fill=background)
    d.ellipse((116, 90, 396, 420), fill=FUR)
    d.polygon([(256, 95), (222, 250), (290, 250)], fill=CREAM)
    d.ellipse((70, 95, 175, 325), fill=DARK)
    d.ellipse((337, 95, 442, 325), fill=DARK)
    d.ellipse((165, 240, 347, 425), fill=CREAM)
    for x in (200, 312):
        d.ellipse((x - 25, 185, x + 25, 240), fill=INK)
        d.ellipse((x - 2, 194, x + 14, 210), fill="white")
    d.rounded_rectangle((226, 345, 286, 440), 30, fill="#F0728F")  # dil
    d.ellipse((214, 252, 298, 312), fill=INK)
    d.line([(256, 305), (256, 345)], fill=INK, width=11)
    d.arc((186, 290, 256, 355), 20, 150, fill=INK, width=11)
    d.arc((256, 290, 326, 355), 30, 160, fill=INK, width=11)
    if badge == "?":
        d.ellipse((330, 330, 508, 508), fill=INK)
        d.arc((378, 355, 460, 430), 180, 80, fill="white", width=22)
        d.line([(419, 425), (419, 445)], fill="white", width=22)
        d.ellipse((407, 462, 431, 486), fill="white")
    return im


def write_all(folder: Path) -> None:
    def save(im: Image.Image, name: str) -> None:
        im.resize((64, 64), Image.LANCZOS).save(folder / name)
    for i in range(4):
        save(sleeping(i, 14 if i in (1, 2) else 0), f"sleep_{i}.png")
    save(head("#DC2626"), "alert.png")
    save(head("#F0B414", "?"), "sick.png")


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    write_all(root / "assets")
    head("#2F6FDE").save(root / "installer" / "watchdog.ico", sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)])
