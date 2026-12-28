#!/usr/bin/env python3
"""Render comparison specimen PNG (PIL + libraqm shaping)."""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "fonts")
OUT = os.path.join(HERE, "..", "specimen")
os.makedirs(OUT, exist_ok=True)

W = 1700
img = Image.new("RGB", (W, 3400), (250, 247, 238))
d = ImageDraw.Draw(img)
INK, ACCENT = (38, 32, 24), (0, 105, 92)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def rtl(text, fnt, y, color=INK):
    d.text((W - 70, y), text, font=fnt, fill=color, anchor="ra",
           direction="rtl", language="ar")


LINE = "فاسُ والقافلةُ: الفقهُ والقلمُ فوقَ الورقِ"
FAMILIES = [
    ("MaghrebiMabsut", "المغربي المبسوط — المصحفي الممتد"),
    ("MaghrebiMujawhar", "المغربي المجوهر — المراسلات المضغوط"),
    ("MaghrebiMusnad", "المغربي المسند — الوثائق والعناوين"),
]
y = 30
for ps, title in FAMILIES:
    rtl(title, font(f"{ps}-Bold.ttf", 50), y, ACCENT); y += 105
    for weight, ar in (("Light", "خفيف"), ("Regular", "عادي"), ("Bold", "عريض")):
        rtl(ar + ":", font("MaghrebiMabsut-Bold.ttf", 30), y, ACCENT); y += 55
        rtl(LINE, font(f"{ps}-{weight}.ttf", 54), y); y += 125
    rtl("بِسْمِ ٱللَّهِ ٱلرَّحْمَٰنِ ٱلرَّحِيمِ", font(f"{ps}-Regular.ttf", 60), y); y += 150
    rtl("ا ب ت ث ج ح خ د ذ ر ز س ش ص ض ط ظ ع غ ف ق ك ل م ن ه و ي  ٠١٢٣٤٥٦٧٨٩",
        font(f"{ps}-Regular.ttf", 40), y); y += 105

para = "كتب الفقيه إلى القاضي في فاس يقول: وقفت على القافلة القادمة من القيروان، فوجدت الفقهاء قد سبقوا إلى القلم والورق."
for ps, label in (("MaghrebiMabsut", "فقرة مبسوط"), ("MaghrebiMujawhar", "فقرة مجوهر"),
                  ("MaghrebiMusnad", "فقرة مسند")):
    rtl(label + ":", font("MaghrebiMabsut-Bold.ttf", 32), y, ACCENT); y += 60
    fnt = font(f"{ps}-Regular.ttf", 38)
    words, lines, cur = para.split(), [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if d.textlength(trial, font=fnt, direction="rtl", language="ar") > W - 140 and cur:
            lines.append(cur); cur = w_
        else:
            cur = trial
    lines.append(cur)
    for line in lines:
        rtl(line, fnt, y); y += 72
    y += 25

img.crop((0, 0, W, min(y + 30, 3400))).save(os.path.join(OUT, "specimen.png"))
print("saved specimen.png height", min(y + 30, 3400))
