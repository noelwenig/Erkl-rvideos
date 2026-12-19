"""Folge 46: Supermarkt-Tricks – warum du immer mehr kaufst als geplant  (9:16, ~28 s)

Rendern:   python3 videos/46_supermarkt.py
Vorschau:  python3 videos/46_supermarkt.py --stills
"""
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from PIL import Image  # noqa: E402

from ev import tts  # noqa: E402
from ev.engine import (S, Pen, Video, canvas, cli, ease_in_out, ease_out,  # noqa: E402
                       ease_out_back, glow, lerp, place, prog, text_sprite)
from ev.shorts import word_captions  # noqa: E402

tts.TEMPO = 1.12
tts.VOICE_SETTINGS = {"stability": 0.3, "similarity_boost": 0.8, "style": 0.5, "use_speaker_boost": True}

BG = ((0, "#10202a"), (0.55, "#163040"), (1, "#1c3a4a"))
RED = "#ff3b3b"
GREEN = "#2ecc71"
GOLD = "#FFD23F"
ORANGE = "#ff8a3d"
WHITE = "#ffffff"
INK = "#14213d"
METAL = "#c9d1dc"


def pill(cv, text, cx, cy, color, alpha=1.0, scale=1.0, size=42, fg=INK):
    spr = text_sprite(text, size, weight="bold", stroke=0, color=fg, max_w=900)
    w, h = spr.width / S + 52, spr.height / S + 24
    img = Image.new("RGBA", (int(w * S) + 4, int(h * S) + 4), (0, 0, 0, 0))
    Pen(img).rrect((0, 0, w, h), h / 2, color)
    place(img, spr, w / 2, h / 2)
    place(cv, img, cx, cy, scale, alpha)


def punch(cv, t, dur=0.35, z0=1.08, shake=0.0):
    z = lerp(z0, 1.0, ease_out(prog(t, 0, dur)))
    a = shake * S
    if z <= 1.001 and a < 0.5:
        return cv
    z = max(z, 1.0 + 2 * a / cv.width + 0.002)
    w, h = cv.size
    cw, ch = int(w / z), int(h / z)
    dx, dy = a * math.sin(t * 61), a * math.cos(t * 47)
    x0 = int(min(max(0, (w - cw) / 2 + dx), w - cw))
    y0 = int(min(max(0, (h - ch) / 2 + dy), h - ch))
    return cv.crop((x0, y0, x0 + cw, y0 + ch)).resize((w, h), Image.BILINEAR)


def stamp(cv, x, y, scale, alpha, text="FALSCH!", col=RED):
    img = Image.new("RGBA", (660 * S, 220 * S), (0, 0, 0, 0))
    ip = Pen(img)
    ip.rrect((10, 10, 650, 210), 24, "#fff6eeee", col, 14)
    place(img, text_sprite(text, 120, color=col, stroke=0), 330, 110)
    img = img.rotate(8, expand=True, resample=Image.BILINEAR)
    place(cv, img, x, y, scale, alpha)


def do_stamp(cv, t, t0, x, y, text="FALSCH!", col=RED):
    if t > t0 - 0.12:
        k = prog(t, t0 - 0.12, t0)
        stamp(cv, x, y, lerp(2.2, 1.0, ease_in_out(k)), min(1, 2 * k), text, col)


def check(p, x, y, r, k=1.0, col=GREEN):
    if k <= 0.02:
        return
    p.circle(x, y, r * k, col)
    p.line([(x - r * 0.45, y), (x - r * 0.1, y + r * 0.35), (x + r * 0.5, y - r * 0.35)], WHITE, r * 0.2 * k)


# ------------------------------------------------------------ Produkte (ohne Marken)
def milk(p, x, y, s=1.0):
    p.rrect((x - 45 * s, y - 70 * s, x + 45 * s, y + 80 * s), 8 * s, WHITE)
    p.poly([(x - 45 * s, y - 70 * s), (x, y - 110 * s), (x + 45 * s, y - 70 * s)], "#e8eef6")
    p.rrect((x - 45 * s, y + 10 * s, x + 45 * s, y + 60 * s), 0, "#3b8ee8")
    p.circle(x, y - 25 * s, 18 * s, "#3b8ee8")


def chips(p, x, y, s=1.0, col="#ff4d6d"):
    p.rrect((x - 55 * s, y - 75 * s, x + 55 * s, y + 75 * s), 18 * s, col)
    p.circle(x, y, 28 * s, GOLD)


def choco(p, x, y, s=1.0):
    p.rrect((x - 80 * s, y - 32 * s, x + 80 * s, y + 32 * s), 8 * s, "#7a3fb0")
    p.rrect((x - 80 * s, y - 8 * s, x + 80 * s, y + 8 * s), 0, WHITE)


def bottle(p, x, y, s=1.0, col="#2ecc71"):
    p.rrect((x - 32 * s, y - 50 * s, x + 32 * s, y + 90 * s), 20 * s, col)
    p.rrect((x - 14 * s, y - 100 * s, x + 14 * s, y - 40 * s), 6 * s, col)
    p.rrect((x - 32 * s, y, x + 32 * s, y + 40 * s), 0, WHITE)


def cereal(p, x, y, s=1.0, col="#ff9f3d"):
    p.rrect((x - 55 * s, y - 90 * s, x + 55 * s, y + 90 * s), 8 * s, col)
    p.circle(x, y - 10 * s, 30 * s, WHITE)


PILE = [(chips, -150, -40, "#ff4d6d"), (cereal, 120, -60, "#ff9f3d"), (bottle, -40, -80, "#2ecc71"),
        (choco, 40, 10, None), (chips, 190, 0, "#4fa3ff"), (bottle, -210, 0, "#ff6bd6"), (choco, -80, 60, None),
        (cereal, 0, -150, "#4fa3ff")]


def cart(cv, p, x, y, items=0.0, t=0.0):
    """Einkaufswagen (Seite), (x, y) = Mitte Korb. items = wie viele Teile (0..len(PILE))."""
    milk(p, x + 230, y - 40, 0.9)
    for i, (fn, dx, dy, col) in enumerate(PILE):
        k = ease_out_back(min(1.0, max(0.0, items - i)))
        if k > 0.02:
            yy = y + dy - 60 * (1 - k)
            if col:
                fn(p, x + dx, yy, 0.9 * k, col)
            else:
                fn(p, x + dx, yy, 0.9 * k)
    lay = Pen(cv)
    pts = [(x - 330, y - 40), (x + 340, y - 40), (x + 290, y + 170), (x - 280, y + 170)]
    lay.line(pts + [pts[0]], METAL, 12)
    for k in range(1, 8):
        u = k / 8
        lay.line([(lerp(x - 330, x + 340, u), y - 40), (lerp(x - 280, x + 290, u), y + 170)], METAL, 5)
    for k in range(1, 3):
        v = k / 3
        lay.line([(lerp(x - 330, x - 280, v), lerp(y - 40, y + 170, v)),
                  (lerp(x + 340, x + 290, v), lerp(y - 40, y + 170, v))], METAL, 5)
    lay.line([(x - 330, y - 40), (x - 400, y - 140)], METAL, 12)
    lay.rrect((x - 440, y - 160, x - 370, y - 130), 14, RED)
    lay.line([(x - 260, y + 170), (x - 240, y + 260), (x + 250, y + 260), (x + 270, y + 170)], METAL, 10)
    for wx in (-220, 230):
        lay.circle(x + wx, y + 290, 30, "#2a2f3a", METAL, 6)


def floor(p):
    p.rrect((-20, 1600, 1100, 1960), 0, "#22303a")
    for x in range(-100, 1200, 160):
        p.line([(x, 1600), (x - 120, 1960)], "#2c3c48", 4, caps=False)


# ------------------------------------------------------------ Szenen
def hook_frame(t, items=None):
    cv = canvas(BG)
    p = Pen(cv)
    floor(p)
    n = items if items is not None else 8 * ease_in_out(prog(t, 0.4, 1.9))
    cart(cv, p, 560, 1250, n, t)
    return cv, p


def s1_hook(t):
    cv, p = hook_frame(t)
    if t < 0.5:
        pill(cv, "nur Milch", 790, 1000, WHITE, scale=ease_out_back(prog(t, 0.0, 0.25)), size=46)
    do_stamp(cv, t, 2.2, 540, 850, "ABSICHT!", RED)
    return punch(cv, t, 0.4, 1.12, 10 * (1 - prog(t, 2.2, 2.7)) if t > 2.2 else 0)


PATH = [(170, 1820), (170, 1500), (430, 1500), (430, 1000), (650, 1000), (650, 1500), (880, 1500), (880, 860),
        (540, 760)]


def s2_karte(t):
    cv = canvas(BG)
    p = Pen(cv)
    p.rrect((60, 680, 1020, 1880), 30, "#e9eef2")
    p.rrect((100, 700, 980, 790), 16, "#bfe0ff")
    place(cv, text_sprite("MILCH", 46, color=INK, stroke=0), 540, 745)
    for x in (300, 540, 770):
        p.rrect((x - 50, 880, x + 50, 1430), 14, "#9aa8b8")
    p.rrect((100, 1700, 330, 1870), 14, "#2ecc71")
    place(cv, text_sprite("Eingang", 40, color=WHITE, stroke=0), 215, 1785)
    f = ease_in_out(prog(t, 0.3, 2.6))
    lens = [math.dist(a, b) for a, b in zip(PATH, PATH[1:])]
    goal = sum(lens) * f
    pts = [PATH[0]]
    for (a, b), L in zip(zip(PATH, PATH[1:]), lens):
        if goal <= L:
            u = goal / L
            pts.append((lerp(a[0], b[0], u), lerp(a[1], b[1], u)))
            break
        goal -= L
        pts.append(b)
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        n = max(1, int(math.dist(a, b) / 40))
        for k in range(n):
            u = k / n
            p.circle(lerp(a[0], b[0], u), lerp(a[1], b[1], u), 9, RED)
    p.circle(*pts[-1], 24, RED, WHITE, 5)
    if t > 2.7:
        pill(cv, "ganz hinten!", 540, 640, GOLD, scale=ease_out_back(prog(t, 2.7, 3.0)), size=50)
    return punch(cv, t)


def shelf_row(p, y, fns, s=1.15):
    p.rrect((60, y + 100, 1020, y + 124), 6, "#8a6444")
    for i, (fn, col) in enumerate(fns):
        x = 170 + i * 185
        if col:
            fn(p, x, y, s, col)
        else:
            fn(p, x, y, s)


def price(cv, x, y, text, col, k=1.0):
    pill(cv, text, x, y, col, scale=k, size=40, fg=WHITE if col != GOLD else INK)


def s3_regal(t):
    cv = canvas(BG)
    p = Pen(cv)
    p.rrect((40, 720, 1040, 1900), 20, "#2a3540")
    rows = [(860, [(cereal, "#9aa8b8"), (chips, "#9aa8b8"), (cereal, "#9aa8b8"), (chips, "#9aa8b8"), (cereal, "#9aa8b8")]),
            (1230, [(cereal, "#ff9f3d"), (chips, "#ff4d6d"), (cereal, "#4fa3ff"), (chips, "#ff6bd6"), (cereal, "#2ecc71")]),
            (1640, [(cereal, "#c8b89a"), (chips, "#c8b89a"), (cereal, "#c8b89a"), (chips, "#c8b89a"), (cereal, "#c8b89a")])]
    for y, fns in rows:
        shelf_row(p, y, fns)
    k = ease_out_back(prog(t, 0.3, 0.6))
    if k > 0.02:
        p.rrect((50, 1110, 1030, 1370), 24, None, GOLD, 10)
        place(cv, text_sprite("Augenhöhe", 46, color=GOLD), 220, 1080, k)
        price(cv, 830, 1080, "3,49 €", RED, k)
    k2 = ease_out_back(prog(t, 1.9, 2.2))
    if k2 > 0.02:
        p.rrect((50, 1520, 1030, 1780), 24, None, GREEN, 10)
        price(cv, 830, 1500, "1,29 €", GREEN, k2)
        p.arrow(540, 1390, 540, 1500, GREEN, 14, 40)
    return punch(cv, t)


def kid(p, x, y, reach=0.0, s=1.8):
    p.rrect((x - 34 * s, y - 40 * s, x + 34 * s, y + 70 * s), 24 * s, "#ff6bd6")
    p.line([(x + 26 * s, y - 20 * s), (x + (26 + 70 * reach) * s, y - (60 + 40 * reach) * s)], "#ff6bd6", 16 * s)
    p.circle(x, y - 80 * s, 38 * s, "#f6c9a8")
    p.d.chord([(x - 38 * s) * S, (y - 120 * s) * S, (x + 38 * s) * S, (y - 70 * s) * S], 180, 360, fill=(122, 59, 30, 255))
    p.circle(x - 12 * s, y - 84 * s, 5 * s, INK)
    p.circle(x + 14 * s, y - 84 * s, 5 * s, INK)
    p.circle(x + 2 * s, y - 62 * s, 7 * s, INK)


def s4_kasse(t):
    cv = canvas(BG)
    p = Pen(cv)
    floor(p)
    p.rrect((520, 980, 1000, 1620), 20, "#2a3540")
    for r in range(4):
        y = 1050 + r * 150
        p.rrect((530, y + 70, 990, y + 84), 4, "#8a6444")
        for c in range(4):
            fn = choco if (r + c) % 2 else chips
            col = None if fn is choco else ["#ff4d6d", "#4fa3ff", "#ff9f3d", "#2ecc71"][c]
            x = 600 + c * 110
            if col:
                fn(p, x, y + 20, 0.5, col)
            else:
                fn(p, x, y + 30, 0.5)
    reach = 0.5 + 0.5 * math.sin(t * 6) if t > 0.8 else 0
    kid(p, 330, 1640, reach)
    if t > 0.8:
        place(cv, text_sprite("*Mama, bitte!*", 70, hl=GOLD), 300, 1260, ease_out_back(prog(t, 0.8, 1.1)))
    pill(cv, "Quengel-Zone", 760, 900, ORANGE, scale=ease_out_back(prog(t, 1.4, 1.7)), size=50, fg=WHITE)
    return punch(cv, t)


def s5_tipp(t):
    cv = canvas(BG)
    p = Pen(cv)
    p.rrect((220, 760, 860, 1600), 20, "#fffdf2")
    p.rrect((220, 760, 860, 860), 20, GOLD)
    place(cv, text_sprite("Einkaufszettel", 50, color=INK, stroke=0), 540, 812)
    items = ["Milch", "Brot", "Äpfel", "Käse"]
    for i, it in enumerate(items):
        y = 950 + i * 150
        p.rrect((280, y - 30, 340, y + 30), 10, None, INK, 5)
        place(cv, text_sprite(it, 54, color=INK, stroke=0), 520, y)
        check(p, 310, y, 34, ease_out_back(prog(t, 0.3 + i * 0.25, 0.55 + i * 0.25)))
    if t > 1.8:
        p.arrow(540, 1640, 540, 1780, GREEN, 16, 46)
        pill(cv, "unten = oft günstiger", 540, 1840, GREEN, scale=ease_out_back(prog(t, 1.8, 2.1)), size=48, fg=WHITE)
    return punch(cv, t)


def s6_ende(t):
    if t > 2.1:
        cv, p = hook_frame(0.0)
        return cv
    cv, p = hook_frame(t, items=8)
    pill(cv, "Speicher dir das!", 540, 850, GOLD, scale=ease_out_back(prog(t, 0.2, 0.5)), size=60)
    return punch(cv, t)


SCENES = [
    (3.0, s1_hook, [(0.0, "Du willst nur Milch kaufen – und kommst mit vollem Wagen raus. Das ist Absicht!")]),
    (3.6, s2_karte, [(0.1, "Die Milch steht meist ganz hinten. So läufst du an allem anderen vorbei.")]),
    (3.8, s3_regal, [(0.1, "Teure Marken stehen auf Augenhöhe. Die günstigen findest du oft ganz unten.")]),
    (3.2, s4_kasse, [(0.1, "Und an der Kasse warten Süßigkeiten – genau dort, wo Kinder quengeln.")]),
    (3.2, s5_tipp, [(0.1, "Mein Tipp: Mit Einkaufszettel gehen – und mal nach unten schauen!")]),
    (2.4, s6_ende, [(0.1, "Speicher dir das! Und folge für mehr.")]),
]


def _sfx():
    st = [sum(d for d, _, _ in SCENES[:i]) for i in range(len(SCENES))]
    out = [(s, "whoosh", 0.3) for s in st[1:]]
    out += [(st[0] + 0.6, "pop", 0.4), (st[0] + 1.1, "pop", 0.4), (st[0] + 1.6, "pop", 0.4),
            (st[0] + 2.2, "stamp", 0.7),
            (st[2] + 0.3, "pop", 0.4), (st[2] + 1.9, "ding", 0.5),
            (st[3] + 1.4, "pop", 0.4),
            (st[4] + 0.3, "pop", 0.3), (st[4] + 0.8, "pop", 0.3), (st[4] + 1.8, "ding", 0.5)]
    return out


VIDEO = Video(SCENES, sfx=_sfx())
VIDEO.overlay = word_captions(VIDEO, y=520)

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=2.4)
