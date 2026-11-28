"""Generate ZiyoAI launcher icons and web logo.

Run: python scripts/generate_logo.py
Requires Pillow. All icons share the same design: a purple-blue gradient tile,
a white Z and a small four-point sparkle.
"""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "android" / "app" / "src" / "main" / "res"
SS = 4  # supersampling

C1 = (124, 92, 255)   # #7c5cff
C2 = (59, 130, 246)   # #3b82f6
WHITE = (255, 255, 255)
SPARKLE = (233, 228, 255)

# Design coordinates in a 108x108 viewport.
Z_POINTS = [(36, 38), (72, 38), (36, 70), (72, 70)]
SPARKLE_POINTS = [(74, 24), (75.7, 28.3), (80, 30), (75.7, 31.7),
                  (74, 36), (72.3, 31.7), (68, 30), (72.3, 28.3)]


def gradient(size):
    img = Image.new("RGB", (size, size))
    px = img.load()
    for y in range(size):
        for x in range(size):
            t = (x + y) / (2 * (size - 1))
            px[x, y] = tuple(round(C1[i] + (C2[i] - C1[i]) * t) for i in range(3))
    return img


def draw_mark(draw, size):
    scale = size / 108.0
    width = max(1, round(8.5 * scale * SS))
    pts = [(x * scale * SS, y * scale * SS) for x, y in Z_POINTS]
    draw.line(pts, fill=WHITE, width=width, joint="curve")
    sp = [(x * scale * SS, y * scale * SS) for x, y in SPARKLE_POINTS]
    draw.polygon(sp, fill=SPARKLE)


def flat_icon(size, round_icon=False):
    s = size * SS
    img = gradient(s).convert("RGBA")
    mask = Image.new("L", (s, s), 0)
    md = ImageDraw.Draw(mask)
    if round_icon:
        md.ellipse((0, 0, s - 1, s - 1), fill=255)
    else:
        radius = round(s * 0.22)
        md.rounded_rectangle((0, 0, s - 1, s - 1), radius=radius, fill=255)
    img.putalpha(mask)
    draw_mark(ImageDraw.Draw(img), size)
    return img.resize((size, size), Image.LANCZOS)


def foreground(size):
    s = size * SS
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    draw_mark(ImageDraw.Draw(img), size)
    return img.resize((size, size), Image.LANCZOS)


DENSITIES = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}

for density, factor in DENSITIES.items():
    folder = RES / f"mipmap-{density}"
    folder.mkdir(parents=True, exist_ok=True)
    icon_size = round(48 * factor)
    flat_icon(icon_size).save(folder / "ic_launcher.png")
    flat_icon(icon_size, round_icon=True).save(folder / "ic_launcher_round.png")
    foreground(round(108 * factor)).save(folder / "ic_launcher_foreground.png")

flat_icon(512).save(ROOT / "public" / "logo.png")
print("Generated launcher icons and public/logo.png")
