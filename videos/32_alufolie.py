"""Folge 32: Warum hat Alufolie eine glänzende und eine matte Seite?  (9:16, ~35 s)

„Warum eigentlich?“-Alltagsrätsel im neuen Stil: Wort-für-Wort-Untertitel (ev/shorts.py), Soundeffekte, schnelle Schnitte.

Rendern:   python3 videos/32_alufolie.py
Vorschau:  python3 videos/32_alufolie.py --stills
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
                       ease_out_back, glow, lerp, mix, place, prog, text_sprite)
from ev.shorts import word_captions  # noqa: E402

tts.TEMPO = 1.12
tts.VOICE_SETTINGS = {"stability": 0.3, "similarity_boost": 0.8, "style": 0.5, "use_speaker_boost": True}

KITCHEN = ((0, "#0c2a2e"), (0.6, "#12393e"), (1, "#184a4e"))
FACTORY = ((0, "#141820"), (0.6, "#1e2430"), (1, "#283042"))
SHINY = "#e9eef5"
MATTE = "#a9afb8"
STEEL = "#7d8796"
GOLD = "#FFD23F"
RED = "#ff3b3b"
GREEN = "#2ecc71"
ORANGE = "#ff8a3d"
WHITE = "#ffffff"
INK = "#14213d"

rng = random.Random(32)
GRAIN = [(rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(1.5, 3.5)) for _ in range(140)]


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


def check(p, x, y, r, k=1.0, col=GREEN):
    if k <= 0.02:
        return
    p.circle(x, y, r * k, col)
    p.line([(x - r * 0.45, y), (x - r * 0.1, y + r * 0.35), (x + r * 0.5, y - r * 0.35)], WHITE, r * 0.2 * k)


def stamp(cv, x, y, scale, alpha, text, col):
    img = Image.new("RGBA", (700 * S, 220 * S), (0, 0, 0, 0))
    ip = Pen(img)
    ip.rrect((10, 10, 690, 210), 24, "#fff6eeee", col, 14)
    place(img, text_sprite(text, 120, color=col, stroke=0), 350, 110)
    img = img.rotate(8, expand=True, resample=Image.BILINEAR)
    place(cv, img, x, y, scale, alpha)


def foil(p, cv, cx, cy, w, h, t, flip=0.0, shine_side=True):
    """Folienblatt; `flip` 0..1 dreht es um die senkrechte Achse (glänzend → matt)."""
    c = math.cos(flip * math.pi)
    ww = w * abs(c)
    if ww < 4:
        return
    shiny = (c >= 0) == shine_side
    x0, y0, x1, y1 = cx - ww / 2, cy - h / 2, cx + ww / 2, cy + h / 2
    # leicht zerknitterte Kante
    pts = []
    for i in range(13):
        pts.append((lerp(x0, x1, i / 12), y0 + 8 * math.sin(i * 2.1)))
    for i in range(13):
        pts.append((x1 + 6 * math.sin(i * 1.7), lerp(y0, y1, i / 12)))
    for i in range(13):
        pts.append((lerp(x1, x0, i / 12), y1 + 8 * math.sin(i * 2.7)))
    for i in range(13):
        pts.append((x0 + 6 * math.sin(i * 1.3), lerp(y1, y0, i / 12)))
    p.poly(pts, SHINY if shiny else MATTE)
    if shiny:
        # wandernde Glanzstreifen
        for k in range(3):
            u = ((t * 0.5 + k / 3) % 1.0)
            sx = lerp(x0 - h * 0.5, x1, u)
            band = [(max(x0, min(x1, sx)), y0 + 10), (max(x0, min(x1, sx + 60 * abs(c))), y0 + 10),
                    (max(x0, min(x1, sx + 60 * abs(c) + h * 0.5)), y1 - 10), (max(x0, min(x1, sx + h * 0.5)), y1 - 10)]
            p.poly(band, WHITE)
        place(cv, glow(min(ww, h) * 0.35, WHITE, 0.35), cx, cy)
    else:
        for gx, gy, r in GRAIN:
            p.circle(lerp(x0, x1, gx), lerp(y0, y1, gy), r, "#9aa0aa")


def roller(p, x, y, r, t, spin=1.0):
    p.circle(x, y + 8, r, "#3a4252")
    p.circle(x, y, r, STEEL)
    p.circle(x, y, r * 0.86, "#a7b2c2")
    p.circle(x - r * 0.3, y - r * 0.3, r * 0.25, "#d6dee9")
    for i in range(6):
        a = t * 3 * spin + i * math.pi / 3
        p.line([(x + r * 0.2 * math.cos(a), y + r * 0.2 * math.sin(a)),
                (x + r * 0.7 * math.cos(a), y + r * 0.7 * math.sin(a))], "#8792a3", 6)
    p.circle(x, y, r * 0.15, "#5a6474")


# ------------------------------------------------------------ Szenen
def s1_hook(t):
    cv = canvas(KITCHEN)
    p = Pen(cv)
    flip = ease_in_out(prog(t, 0.5, 1.3))
    foil(p, cv, 540, 1250, 760, 820, t, flip)
    if flip > 0.9:
        pill(cv, "matt", 540, 1740, MATTE, scale=ease_out_back(prog(t, 1.3, 1.6)), size=56)
    else:
        pill(cv, "glänzend", 540, 1740, WHITE, scale=ease_out_back(prog(t, 0.0, 0.3)), size=56)
    if t > 1.9:
        place(cv, text_sprite("?", 240, color=GOLD), 880, 780, ease_out_back(prog(t, 1.9, 2.3)))
    return punch(cv, t, 0.6, 1.2, 10 * (1 - prog(t, 0.1, 0.7)))


def s2_mythos(t):
    cv = canvas(KITCHEN)
    p = Pen(cv)
    # Kartoffel in Folie, Glanzseite nach innen?
    p.ellipse((300, 1050, 780, 1450), "#c98a4a")
    wrap = 0.55 * ease_in_out(prog(t, 0.2, 1.2))
    p.d.pieslice([(260 * S), (1010 * S), (820 * S), (1490 * S)], 180 - 180 * wrap, 180 + 180 * wrap * 0.999,
                 fill=(233, 238, 245, 255)) if wrap > 0.01 else None
    for i in range(3):
        u = (t * 0.9 + i / 3) % 1.0
        xx = 440 + i * 100
        pts = [(xx + 14 * math.sin(v * 8 + t * 4), 980 - u * 160 - v * 70) for v in [j / 8 for j in range(9)]]
        p.line(pts, mix("#12393e", ORANGE, (1 - u)), 7)
    pill(cv, "Glanz nach innen = heißer?", 540, 1640, WHITE, scale=ease_out_back(prog(t, 0.8, 1.15)), size=46)
    return punch(cv, t)


def s3_walzen(t):
    cv = canvas(FACTORY)
    p = Pen(cv)
    cx, cy, r = 540, 1250, 170
    thick = 110
    thin = 22
    # Block kommt von links, wird dünn
    flow = (t * 160) % 120
    p.rrect((-40, cy - thick / 2, cx - 20, cy + thick / 2), 8, SHINY)
    for i in range(-1, 6):
        x = cx + 30 + i * 120 + flow
        p.rrect((x, cy - thin / 2, x + 116, cy + thin / 2), 4, SHINY)
    p.rrect((cx - 40, cy - thin / 2, cx + 60, cy + thin / 2), 4, SHINY)
    roller(p, cx, cy - r - thin / 2, r, t, 1)
    roller(p, cx, cy + r + thin / 2, r, t, -1)
    k = ease_out_back(prog(t, 0.8, 1.15))
    pill(cv, "immer dünner …", 540, 1700, WHITE, scale=k, size=52)
    return punch(cv, t)


def s4_zwei_lagen(t):
    cv = canvas(FACTORY)
    p = Pen(cv)
    cx, cy, r = 540, 1250, 170
    flow = (t * 160) % 120
    for dy, col in ((-14, "#d9e1ec"), (14, "#c4ccd8")):
        p.rrect((-40, cy + dy - 10, cx - 20, cy + dy + 10), 4, col)
        for i in range(-1, 6):
            x = cx + 30 + i * 120 + flow
            p.rrect((x, cy + dy / 2 - 6, x + 116, cy + dy / 2 + 6), 3, col)
    roller(p, cx, cy - r - 14, r, t, 1)
    roller(p, cx, cy + r + 14, r, t, -1)
    for i, (lab, y) in enumerate((("Lage 1", cy - 70), ("Lage 2", cy + 70))):
        pill(cv, lab, 170, y, GOLD, scale=ease_out_back(prog(t, 0.6 + i * 0.3, 0.9 + i * 0.3)), size=40)
    if t > 1.6:
        place(cv, text_sprite("*2×*", 150, hl=GOLD), 540, 780, ease_out_back(prog(t, 1.6, 1.95)))
    return punch(cv, t)


def layers(p, cv, t, top_k=0.0, mid_k=0.0):
    x0, x1 = 120, 960
    y = 1250
    p.rrect((x0, y - 130, x1, y - 6), 14, SHINY)
    p.rrect((x0, y + 6, x1, y + 130), 14, SHINY)
    # innen matt
    p.rrect((x0, y - 40, x1, y - 6), 6, MATTE)
    p.rrect((x0, y + 6, x1, y + 40), 6, MATTE)
    for gx, gy, r in GRAIN[:80]:
        p.circle(lerp(x0, x1, gx), y - 40 + gy * 34 if gx < 0.5 else y + 6 + gy * 34, r, "#8d939e")
    if top_k > 0:
        for i in range(6):
            sx = x0 + 70 + i * 140
            for yy in (y - 130, y + 130):
                place(cv, glow(46, WHITE, 0.9 * top_k), sx, yy)
                p.circle(sx, yy, 12 * top_k * (0.8 + 0.2 * math.sin(t * 9 + i)), WHITE)
    if mid_k > 0:
        place(cv, glow(200, ORANGE, 0.35 * mid_k), 540, y)
        p.line([(x0 - 20, y), (x1 + 20, y)], ORANGE, 8 * mid_k)


def s5_glanz(t):
    cv = canvas(FACTORY)
    p = Pen(cv)
    layers(p, cv, t, top_k=ease_out(prog(t, 0.4, 1.0)))
    roller(p, 540, 1250 - 130 - 160, 160, t, 1)
    roller(p, 540, 1250 + 130 + 160, 160, t, -1)
    pill(cv, "polierte Walze → glänzt", 540, 860, WHITE, scale=ease_out_back(prog(t, 0.9, 1.25)), size=46)
    return punch(cv, t)


def s6_matt(t):
    cv = canvas(FACTORY)
    p = Pen(cv)
    layers(p, cv, t, top_k=0.6, mid_k=ease_out(prog(t, 0.3, 0.9)))
    pill(cv, "Folie an Folie → matt", 540, 1640, MATTE, scale=ease_out_back(prog(t, 0.8, 1.15)), size=50)
    return punch(cv, t)


def s7_egal(t):
    cv = canvas(KITCHEN)
    p = Pen(cv)
    foil(p, cv, 300, 1300, 380, 480, t, 0.0)
    foil(p, cv, 780, 1300, 380, 480, t, 1.0)
    check(p, 300, 1620, 70, ease_out_back(prog(t, 1.4, 1.75)))
    check(p, 780, 1620, 70, ease_out_back(prog(t, 1.6, 1.95)))
    k = prog(t, 0.4, 0.6)
    if t > 0.3:
        stamp(cv, 540, 790, lerp(2.2, 1.0, ease_in_out(k)), min(1, 2 * k), "EGAL!", GREEN)
    return punch(cv, t, shake=10 * (1 - prog(t, 0.6, 1.1)) if t > 0.6 else 0)


def s8_ende(t):
    cv = canvas(KITCHEN)
    p = Pen(cv)
    foil(p, cv, 540, 1250, 760, 820, t, 0.0)
    pill(cv, "Welche Seite nimmst du?", 540, 1740, GOLD,
         scale=ease_out_back(prog(t, 0.3, 0.65)), size=46)
    return punch(cv, t)


SCENES = [
    (3.2, s1_hook, [(0.0, "Dreh mal deine Alufolie um: Eine Seite glänzt, eine ist matt. Warum?")]),
    (3.4, s2_mythos, [(0.1, "Viele glauben: Die glänzende Seite muss nach innen – damit es heißer wird.")]),
    (3.6, s3_walzen, [(0.1, "Die Wahrheit ist viel einfacher. Alufolie wird zwischen Walzen immer dünner gepresst.")]),
    (4.0, s4_zwei_lagen, [(0.1, "Am Ende ist sie so dünn, dass sie reißen würde. Deshalb walzt man zwei Lagen gleichzeitig.")]),
    (2.8, s5_glanz, [(0.1, "Die Seiten an den polierten Walzen werden glänzend.")]),
    (2.6, s6_matt, [(0.1, "Die Seiten, die aneinanderliegen, bleiben matt.")]),
    (3.6, s7_egal, [(0.1, "Und beim Kochen? Bei normaler Alufolie macht das praktisch keinen Unterschied.")]),
    (3.0, s8_ende, [(0.1, "Hättest du es gewusst? Folge für mehr: Warum eigentlich?")]),
]


def _sfx():
    starts = [sum(d for d, _, _ in SCENES[:i]) for i in range(len(SCENES))]
    out = [(s, "whoosh", 0.35) for s in starts[1:]]
    out += [(starts[0] + 0.5, "whoosh", 0.3), (starts[0] + 1.9, "pop", 0.5),
            (starts[1] + 0.8, "pop", 0.45),
            (starts[2] + 0.8, "pop", 0.4),
            (starts[3] + 1.6, "ding", 0.45),
            (starts[4] + 0.5, "ding", 0.4),
            (starts[5] + 0.8, "pop", 0.4),
            (starts[6] + 0.45, "stamp", 0.75),
            (starts[7] + 0.3, "pop", 0.5)]
    return out


VIDEO = Video(SCENES, sfx=_sfx())
VIDEO.overlay = word_captions(VIDEO, y=520)

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=0.3)
