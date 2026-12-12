"""Folge 34: Eis ist durchsichtig – warum ist Schnee dann weiß?  (9:16, ~33 s)

„Warum eigentlich?“-Alltagsrätsel im neuen Stil: Wort-für-Wort-Untertitel (ev/shorts.py), Soundeffekte, schnelle Schnitte.

Rendern:   python3 videos/34_schnee_weiss.py
Vorschau:  python3 videos/34_schnee_weiss.py --stills
"""
import math
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from PIL import Image  # noqa: E402

from ev import tts  # noqa: E402
from ev.engine import (S, Pen, Video, canvas, cli, ease_in_out, ease_out,  # noqa: E402
                       ease_out_back, glow, layer, lerp, mix, place, prog, text_sprite)
from ev.shorts import word_captions  # noqa: E402

tts.TEMPO = 1.12
tts.VOICE_SETTINGS = {"stability": 0.3, "similarity_boost": 0.8, "style": 0.5, "use_speaker_boost": True}

WINTER = ((0, "#06142e"), (0.6, "#0c2550"), (1, "#16386e"))
SKY = ((0, "#1d6fd1"), (0.6, "#4a98e8"), (1, "#8cc4f4"))
GOLD = "#FFD23F"
WHITE = "#ffffff"
INK = "#14213d"
ICE = "#bfe6ff"
SNOWSH = "#c9dcf2"
RAINBOW = ["#ff4b4b", "#ff9f3d", "#ffe14d", "#4fdc6a", "#4fa3ff", "#9b6bff"]

rng = random.Random(34)
FLAKES = [(rng.uniform(0, 1080), rng.uniform(0, 1), rng.uniform(3, 7)) for _ in range(40)]
HEXES = [(rng.uniform(140, 940), rng.uniform(720, 1720), rng.uniform(40, 90), rng.uniform(0, 1)) for _ in range(34)]
CRUMBS = [(rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(14, 34), rng.uniform(0, 3)) for _ in range(40)]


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


def snowfall(p, t):
    for x, ph, r in FLAKES:
        y = ((t * 0.08 + ph) % 1.0) * 1920
        p.circle(x + 20 * math.sin(t + ph * 9), y, r, "#ffffffaa")


def ice_cube(cv, x, y, s, t=0.0, alpha=0.35):
    """Durchsichtiger Eiswürfel (halbtransparent, über eigene Ebene)."""
    lay, lp = layer()
    w = 160 * s
    a = int(255 * alpha)
    # Vorderseite, Oberseite, Seite
    lp.d.polygon([((x - w) * S, (y - w) * S), ((x + w) * S, (y - w) * S), ((x + w) * S, (y + w) * S),
                  ((x - w) * S, (y + w) * S)], fill=(191, 230, 255, a))
    lp.d.polygon([((x - w) * S, (y - w) * S), ((x - w * 0.5) * S, (y - w * 1.5) * S),
                  ((x + w * 1.5) * S, (y - w * 1.5) * S), ((x + w) * S, (y - w) * S)], fill=(220, 242, 255, a + 40))
    lp.d.polygon([((x + w) * S, (y - w) * S), ((x + w * 1.5) * S, (y - w * 1.5) * S),
                  ((x + w * 1.5) * S, (y + w * 0.5) * S), ((x + w) * S, (y + w) * S)], fill=(160, 210, 245, a + 20))
    cv.alpha_composite(lay)
    p = Pen(cv)
    for pts in ([(x - w, y - w), (x + w, y - w), (x + w, y + w), (x - w, y + w), (x - w, y - w)],
                [(x - w, y - w), (x - w * 0.5, y - w * 1.5), (x + w * 1.5, y - w * 1.5), (x + w, y - w)],
                [(x + w * 1.5, y - w * 1.5), (x + w * 1.5, y + w * 0.5), (x + w, y + w)]):
        p.line(pts, "#e8f6ff", 5 * s, caps=False)
    p.line([(x - w * 0.7, y - w * 0.6), (x - w * 0.7, y + w * 0.3)], WHITE, 10 * s)
    p.line([(x - w * 0.45, y - w * 0.7), (x - w * 0.45, y - w * 0.4)], WHITE, 8 * s)


def table(p):
    p.rrect((-20, 1380, 1100, 1480), 10, "#7a4a2a")
    p.rrect((-20, 1380, 1100, 1400), 6, "#a0683c")
    p.rrect((-20, 1480, 1100, 1530), 6, "#5a3418")


def snow_pile(p, x, y, s):
    for dx, r in ((-150, 120), (0, 170), (150, 130), (-70, 110), (90, 110)):
        p.circle(x + dx * s, y - r * 0.4 * s, r * s, SNOWSH)
    for dx, r in ((-150, 112), (0, 160), (150, 120), (-70, 100), (90, 100)):
        p.circle(x + dx * s - 6 * s, y - r * 0.45 * s - 8 * s, r * s, WHITE)
    p.rrect((x - 320 * s, y + 40 * s, x + 320 * s, y + 80 * s), 20 * s, SNOWSH)


def flake(p, x, y, r, col=WHITE, w=10, rot=0.0):
    for k in range(6):
        a = rot + k * math.pi / 3
        ex, ey = x + r * math.cos(a), y + r * math.sin(a)
        p.line([(x, y), (ex, ey)], col, w)
        for f in (0.45, 0.72):
            bx, by = x + r * f * math.cos(a), y + r * f * math.sin(a)
            for sgn in (-1, 1):
                b = a + sgn * 0.8
                p.line([(bx, by), (bx + r * 0.22 * math.cos(b), by + r * 0.22 * math.sin(b))], col, w * 0.7)


def hexagon(p, x, y, r, rot, fill=None, outline=WHITE, width=5):
    pts = [(x + r * math.cos(rot + k * math.pi / 3), y + r * math.sin(rot + k * math.pi / 3)) for k in range(6)]
    p.poly(pts, fill, outline, width)


# ------------------------------------------------------------ Szenen
def s1_hook(t):
    cv = canvas(WINTER)
    p = Pen(cv)
    snowfall(p, t)
    table(p)
    ice_cube(cv, 300, 1300, 1.0, t, alpha=0.25)
    snow_pile(p, 790, 1400, 0.9)
    pill(cv, "durchsichtig", 300, 1600, ICE, scale=ease_out_back(prog(t, 0.2, 0.5)), size=44)
    pill(cv, "weiß", 790, 1600, WHITE, scale=ease_out_back(prog(t, 0.8, 1.1)), size=44)
    if t > 1.6:
        place(cv, text_sprite("?", 240, color=GOLD), 540, 850, ease_out_back(prog(t, 1.6, 2.0)))
    return punch(cv, t, 0.6, 1.2, 10 * (1 - prog(t, 0.1, 0.7)))


def s2_gleich(t):
    cv = canvas(WINTER)
    p = Pen(cv)
    snowfall(p, t)
    k1 = ease_out_back(prog(t, 0.1, 0.45))
    if k1 > 0.02:
        flake(p, 270, 1250, 150 * k1, rot=t * 0.5)
    place(cv, text_sprite("=", 160, color=GOLD), 540, 1250, ease_out_back(prog(t, 0.5, 0.8)))
    if t > 0.8:
        ice_cube(cv, 790, 1290, 0.8 * ease_out_back(prog(t, 0.8, 1.15)) + 0.001, t)
    pill(cv, "gefrorenes Wasser", 540, 1640, WHITE, scale=ease_out_back(prog(t, 1.3, 1.65)), size=50)
    return punch(cv, t)


def s3_kristalle(t):
    cv = canvas(WINTER)
    p = Pen(cv)
    z = ease_in_out(prog(t, 0.0, 1.2))
    if z < 1:
        flake(p, 540, 1250, lerp(200, 900, z), rot=0.2, w=lerp(12, 40, z))
    n = int(len(HEXES) * prog(t, 0.8, 2.2))
    for i, (x, y, r, rot) in enumerate(HEXES[:n]):
        hexagon(p, x, y, r * ease_out_back(prog(t, 0.8 + i * 0.04, 1.1 + i * 0.04)) + 0.1, rot,
                "#dbeeff33", WHITE, 4)
    if t > 2.0:
        pill(cv, "unzählige Kanten", 540, 1800, GOLD, scale=ease_out_back(prog(t, 2.0, 2.35)), size=52)
    return punch(cv, t)


PATH = [(-20, 900), (330, 1080), (210, 1320), (560, 1180), (450, 1500), (760, 1360), (620, 1640), (900, 1560),
        (720, 1300), (1100, 1000)]


def s4_licht(t):
    cv = canvas(WINTER)
    p = Pen(cv)
    for x, y, r, rot in HEXES:
        hexagon(p, x, y, r, rot, "#dbeeff22", "#ffffff88", 3)
    u = prog(t, 0.2, 3.2) * (len(PATH) - 1)
    n = int(u)
    pts = PATH[:n + 1]
    if n < len(PATH) - 1:
        a, b = PATH[n], PATH[n + 1]
        f = u - n
        pts = pts + [(lerp(a[0], b[0], f), lerp(a[1], b[1], f))]
    if len(pts) > 1:
        p.line(pts, GOLD, 12)
        place(cv, glow(60, GOLD, 0.9), *pts[-1])
    for (x, y) in PATH[1:n + 1]:
        place(cv, glow(40, WHITE, 0.8), x, y)
    return punch(cv, t)


def s5_weiss(t):
    cv = canvas(WINTER)
    p = Pen(cv)
    k = ease_in_out(prog(t, 0.3, 1.8))
    cx, cy = 540, 1250
    for i, col in enumerate(RAINBOW):
        a = -math.pi / 2 + (i - 2.5) * 0.45
        sx, sy = cx + 600 * math.cos(a + math.pi), cy + 600 * math.sin(a + math.pi) * -1 + 300
        ex, ey = lerp(sx, cx, k), lerp(sy, cy, k)
        p.line([(sx, sy), (ex, ey)], col, 22)
    if k > 0.95:
        g = ease_out_back(prog(t, 1.8, 2.3))
        place(cv, glow(320, WHITE, 0.9), cx, cy, g)
        p.circle(cx, cy, 150 * g, WHITE)
        place(cv, text_sprite("WEISS", 70, color=INK, stroke=0), cx, cy, g)
    pill(cv, "alle Farben gemischt", 540, 1800, WHITE, scale=ease_out_back(prog(t, 0.4, 0.75)), size=50)
    return punch(cv, t)


def s6_crushed(t):
    cv = canvas(WINTER)
    p = Pen(cv)
    hit = 1.0
    if t < hit:
        ice_cube(cv, 540, 1350, 1.1, t)
        a = lerp(-1.2, 0.2, ease_in_out(prog(t, 0.2, hit)))
        hx, hy = 760, 1000
        ex, ey = hx + 380 * math.cos(a + math.pi), hy + 380 * math.sin(a + math.pi) * -1
        p.line([(hx, hy), (ex, ey)], "#8a5a3a", 30)
        p.rrect((ex - 70, ey - 45, ex + 70, ey + 45), 14, "#6a7384")
    else:
        u = ease_out(prog(t, hit, hit + 0.6))
        for dx, dy, r, rot in CRUMBS:
            x = 540 + dx * 300 * u
            y = 1450 + abs(dy) * -120 * (1 - u) + dy * 60
            hexagon(p, x, y, r * 1.6, rot, mix(ICE, WHITE, 0.7), WHITE, 3)
        place(cv, text_sprite("*plötzlich weiß!*", 90, hl=WHITE), 540, 900, ease_out_back(prog(t, hit + 0.5, hit + 0.9)))
    shake = 16 * (1 - prog(t, hit, hit + 0.5)) if t > hit else 0
    return punch(cv, t, shake=shake)


def cloud(p, x, y, s, col=WHITE):
    for dx, dy, r in ((-120, 20, 90), (-40, -30, 120), (70, -10, 110), (150, 30, 80), (20, 40, 100)):
        p.circle(x + dx * s, y + dy * s, r * s, col)


def s7_wolken(t):
    cv = canvas(SKY)
    p = Pen(cv)
    for i, (x, y, s) in enumerate(((300, 900, 1.2), (780, 1200, 1.0), (380, 1550, 1.4))):
        k = ease_out_back(prog(t, 0.1 + i * 0.2, 0.45 + i * 0.2))
        if k > 0.02:
            cloud(p, x + 30 * math.sin(t + i), y, s * k)
    return punch(cv, t)


def s8_ende(t):
    cv = canvas(WINTER)
    p = Pen(cv)
    snowfall(p, t)
    table(p)
    ice_cube(cv, 300, 1300, 1.0, t, alpha=0.25)
    snow_pile(p, 790, 1400, 0.9)
    pill(cv, "Wusstest du das?", 540, 1700, GOLD, scale=ease_out_back(prog(t, 0.3, 0.65)), size=52)
    return punch(cv, t)


SCENES = [
    (2.8, s1_hook, [(0.0, "Eis ist durchsichtig. Aber Schnee ist weiß. Wie geht das?")]),
    (3.2, s2_gleich, [(0.1, "Schneeflocken sind doch nur gefrorenes Wasser – genau wie ein Eiswürfel.")]),
    (3.8, s3_kristalle, [(0.1, "Der Trick: Eine Schneeflocke besteht aus winzigen Eiskristallen mit unzähligen Kanten.")]),
    (3.6, s4_licht, [(0.1, "Trifft Licht darauf, wird es an jeder Kante abgelenkt – hin und her, immer wieder.")]),
    (4.6, s5_weiss, [(0.1, "Am Ende kommt fast alles Licht zurück, alle Farben gemischt. Und alle Farben zusammen ergeben: Weiß.")]),
    (3.0, s6_crushed, [(0.1, "Zerstoß mal einen Eiswürfel – plötzlich ist er auch weiß.")]),
    (2.6, s7_wolken, [(0.1, "Übrigens: Wolken sind aus demselben Grund weiß.")]),
    (3.0, s8_ende, [(0.1, "Hättest du es gewusst? Folge für mehr: Warum eigentlich?")]),
]


def _sfx():
    starts = [sum(d for d, _, _ in SCENES[:i]) for i in range(len(SCENES))]
    out = [(s, "whoosh", 0.35) for s in starts[1:]]
    out += [(starts[0] + 1.6, "pop", 0.5),
            (starts[1] + 0.5, "pop", 0.45),
            (starts[2] + 2.0, "pop", 0.4),
            (starts[3] + 1.0, "ding", 0.3), (starts[3] + 2.2, "ding", 0.3),
            (starts[4] + 1.8, "ding", 0.5),
            (starts[5] + 1.0, "stamp", 0.7),
            (starts[6] + 0.3, "pop", 0.4),
            (starts[7] + 0.3, "pop", 0.5)]
    return out


VIDEO = Video(SCENES, sfx=_sfx())
VIDEO.overlay = word_captions(VIDEO, y=520)

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=2.2)
