"""Render the entry picture with PIL (supersampled flat illustration).

Retro-futuristic mission patch for an autonomous night-shift AI
operator: a stitched circular patch, a robot operator in a headset
under a crescent moon, an orbit ring, retro stripes, and crisp
lettering -- NIGHT SHIFT / OPERATOR / 03:00 -- readable at sleeve size.
Run: python3 render.py  ->  entry.png (1024x1024)
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2
W = 1024 * S
OUT = Path(__file__).resolve().parent / "entry.png"

NAVY = (13, 27, 54)
NAVY2 = (22, 44, 82)
CREAM = (250, 238, 205)
ORANGE = (244, 124, 52)
RED = (214, 64, 52)
TEAL = (46, 168, 160)
TEAL_D = (20, 92, 104)
GOLD = (248, 190, 74)
INK = (10, 18, 36)
WHITE = (255, 252, 240)

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]


def font(size):
    for path in FONT_CANDIDATES:
        if Path(path).exists():
            return ImageFont.truetype(path, int(size * S))
    return ImageFont.load_default()


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def thick_line(d, pts, fill, width):
    d.line([(sc(x), sc(y)) for x, y in pts], fill=fill, width=int(sc(width)),
           joint="curve")
    for x, y in (pts[0], pts[-1]):
        r = width / 2
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)


def arc_text(img, text, cx, cy, radius, start_deg, end_deg, size, fill,
             flip=False):
    """Letters along an arc, each rotated tangent. Angles in degrees,
    0 = east, increasing clockwise (screen coords)."""
    f = font(size)
    n = len(text)
    for i, ch in enumerate(text):
        t = i / max(1, n - 1)
        ang = math.radians(start_deg + (end_deg - start_deg) * t)
        x = cx + radius * math.cos(ang)
        y = cy + radius * math.sin(ang)
        tile = Image.new("RGBA", (int(sc(size * 1.6)), int(sc(size * 1.6))),
                         (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        td.text((tile.width / 2, tile.height / 2), ch, font=f, fill=fill,
                anchor="mm")
        rot = -math.degrees(ang) - 90
        if flip:
            rot = -math.degrees(ang) + 90
        tile = tile.rotate(rot, resample=Image.BICUBIC, expand=False)
        img.paste(tile, (int(sc(x)) - tile.width // 2,
                         int(sc(y)) - tile.height // 2), tile)


def star(d, cx, cy, r, fill):
    d.polygon([(sc(cx), sc(cy - r)), (sc(cx + r * 0.3), sc(cy - r * 0.3)),
               (sc(cx + r), sc(cy)), (sc(cx + r * 0.3), sc(cy + r * 0.3)),
               (sc(cx), sc(cy + r)), (sc(cx - r * 0.3), sc(cy + r * 0.3)),
               (sc(cx - r), sc(cy)), (sc(cx - r * 0.3), sc(cy - r * 0.3))],
              fill=fill)


def main():
    img = Image.new("RGB", (W, W), INK)
    d = ImageDraw.Draw(img, "RGBA")

    # card ground: deep navy with faint starfield + halftone corners
    for y in range(1024):
        t = y / 1024
        c = tuple(int(NAVY[i] + (NAVY2[i] - NAVY[i]) * t) for i in range(3))
        d.line([(0, sc(y)), (W, sc(y))], fill=c)
    rnd = random.Random(42)
    for _ in range(130):
        x, y = rnd.uniform(0, 1024), rnd.uniform(0, 1024)
        r = rnd.uniform(1.2, 3.4)
        d.ellipse(box(x - r, y - r, x + r, y + r),
                  fill=(255, 250, 230, rnd.randint(70, 190)))
    for cx, cy in [(70, 70), (954, 70), (70, 954), (954, 954)]:
        star(d, cx, cy, 22, GOLD)

    cx = cy = 512
    # --- patch: layered rings + stitched edge ---
    d.ellipse(box(cx - 452, cy - 452, cx + 452, cy + 452), fill=RED)
    d.ellipse(box(cx - 436, cy - 436, cx + 436, cy + 436), fill=CREAM)
    # stitch dashes on cream ring
    for i in range(72):
        a = 2 * math.pi * i / 72
        x, y = cx + 444 * math.cos(a), cy + 444 * math.sin(a)
        d.ellipse(box(x - 5, y - 5, x + 5, y + 5), fill=NAVY)
    d.ellipse(box(cx - 408, cy - 408, cx + 408, cy + 408), fill=NAVY)
    # inner field: radial-ish bands (retro sun stripes behind emblem)
    inner = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    idr = ImageDraw.Draw(inner)
    stripe_cols = [(28, 58, 104), (24, 78, 110), (20, 92, 104), (30, 110, 108)]
    for i, col in enumerate(stripe_cols):
        idr.rectangle(box(104, 250 + i * 130, 920, 380 + i * 130), fill=col + (255,))
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).ellipse(box(cx - 408, cy - 408, cx + 408, cy + 408),
                                 fill=255)
    img.paste(inner, (0, 0), Image.composite(inner.split()[3],
                                             Image.new("L", (W, W), 0), mask))
    d = ImageDraw.Draw(img, "RGBA")
    # stars inside patch
    rnd = random.Random(7)
    placed = 0
    while placed < 70:
        x, y = rnd.uniform(150, 874), rnd.uniform(150, 874)
        if math.hypot(x - cx, y - cy) > 390:
            continue
        r = rnd.uniform(1.6, 4.2)
        d.ellipse(box(x - r, y - r, x + r, y + r),
                  fill=(255, 250, 230, rnd.randint(110, 230)))
        placed += 1

    # --- crescent moon, upper right of emblem ---
    moon = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    md = ImageDraw.Draw(moon)
    md.ellipse(box(618, 236, 806, 424), fill=GOLD + (255,))
    md.ellipse(box(676, 214, 844, 402), fill=(0, 0, 0, 0))
    # punch the bite out with a mask so no disc edge shows
    bite = Image.new("L", (W, W), 255)
    ImageDraw.Draw(bite).ellipse(box(676, 214, 844, 402), fill=0)
    from PIL import ImageChops
    moon.putalpha(ImageChops.darker(moon.split()[3], bite))
    img.paste(moon, (0, 0), moon)
    d = ImageDraw.Draw(img, "RGBA")
    star(d, 812, 452, 20, CREAM)
    star(d, 238, 330, 20, CREAM)
    star(d, 300, 640, 16, GOLD)

    # --- orbit ring around operator head ---
    ring = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    rd.ellipse(box(196, 372, 828, 652), outline=ORANGE + (255,), width=int(sc(15)))
    rd.ellipse(box(196, 372, 828, 652), outline=CREAM + (255,), width=int(sc(4)))
    ring = ring.rotate(-14, resample=Image.BICUBIC, center=(sc(cx), sc(cy)))
    img.paste(ring, (0, 0), ring)
    d = ImageDraw.Draw(img, "RGBA")
    # satellite dot on the ring
    d.ellipse(box(786, 392, 830, 436), fill=CREAM, outline=ORANGE, width=int(sc(7)))
    d.ellipse(box(800, 406, 816, 422), fill=RED)

    # --- robot operator head (bold silhouette) ---
    # shoulders / suit
    d.rounded_rectangle(box(330, 640, 694, 820), radius=sc(90), fill=TEAL_D)
    d.rounded_rectangle(box(330, 640, 694, 820), radius=sc(90), outline=CREAM,
                        width=int(sc(8)))
    # chest console: dials + blinking lights
    d.rounded_rectangle(box(414, 700, 610, 800), radius=sc(26), fill=NAVY,
                        outline=CREAM, width=int(sc(6)))
    for i, col in enumerate([RED, GOLD, TEAL]):
        lx = 456 + i * 56
        d.ellipse(box(lx - 17, 722, lx + 17, 756), fill=col)
    for i in range(4):
        d.rounded_rectangle(box(440 + i * 38, 772, 466 + i * 38, 786), radius=sc(6),
                            fill=CREAM)
    # neck
    d.rectangle(box(478, 612, 546, 664), fill=CREAM)
    for ny in (626, 642):
        d.line([(sc(478), sc(ny)), (sc(546), sc(ny))], fill=NAVY, width=int(sc(6)))
    # head
    d.rounded_rectangle(box(356, 330, 668, 632), radius=sc(120), fill=CREAM)
    d.rounded_rectangle(box(356, 330, 668, 632), radius=sc(120), outline=NAVY,
                        width=int(sc(9)))
    # face visor
    d.rounded_rectangle(box(396, 392, 628, 566), radius=sc(86), fill=NAVY)
    # visor reflection: moon + stars inside
    d.ellipse(box(540, 414, 606, 480), fill=GOLD)
    d.ellipse(box(566, 406, 622, 472), fill=NAVY)
    star(d, 448, 446, 15, CREAM)
    star(d, 588, 522, 12, CREAM)
    # eyes: calm awake dots with lids (night shift, still on duty)
    for ex in (462, 562):
        d.ellipse(box(ex - 30, 462, ex + 30, 522), fill=WHITE)
        d.ellipse(box(ex - 13, 478, ex + 13, 510), fill=INK)
        d.ellipse(box(ex - 4, 484, ex + 6, 494), fill=WHITE)
    # small determined mouth + cheek lights
    thick_line(d, [(488, 540), (512, 548), (536, 540)], TEAL, 9)
    for chx in (428, 596):
        d.ellipse(box(chx - 15, 518, chx + 15, 544), fill=(244, 140, 110, 220))
    # headset: band + ear cups + mic boom
    d.arc(box(340, 300, 684, 560), start=180, end=360, fill=ORANGE,
          width=int(sc(26)))
    for ex in (356, 668):
        d.rounded_rectangle(box(ex - 34, 452, ex + 34, 556), radius=sc(30),
                            fill=ORANGE, outline=NAVY, width=int(sc(7)))
        d.ellipse(box(ex - 14, 490, ex + 14, 518), fill=CREAM)
    thick_line(d, [(668, 548), (640, 606), (572, 616)], ORANGE, 15)
    d.ellipse(box(548, 600, 584, 632), fill=RED, outline=NAVY, width=int(sc(5)))
    # antenna with signal arcs
    thick_line(d, [(512, 330), (512, 272)], NAVY, 13)
    d.ellipse(box(490, 232, 534, 276), fill=RED, outline=CREAM, width=int(sc(6)))
    for r in (52, 84):
        d.arc(box(512 - r, 254 - r, 512 + r, 254 + r), start=205, end=335,
              fill=TEAL, width=int(sc(11)))


    # --- lettering ---
    arc_text(img, "NIGHT SHIFT", cx, cy, 366, -152, -28, 62, CREAM)
    arc_text(img, "OPERATOR", cx, cy, 350, 138, 42, 60, CREAM, flip=True)
    d = ImageDraw.Draw(img, "RGBA")
    # side stars between the two arcs
    star(d, 146, 512, 24, GOLD)
    star(d, 878, 512, 24, GOLD)
    # 03:00 badge
    d.rounded_rectangle(box(442, 894, 582, 950), radius=sc(28), fill=RED,
                        outline=CREAM, width=int(sc(6)))
    d.text((sc(512), sc(923)), "03:00", font=font(42), fill=WHITE, anchor="mm")

    img = img.resize((1024, 1024), Image.LANCZOS)
    img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=2))
    img.save(OUT, optimize=True)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
