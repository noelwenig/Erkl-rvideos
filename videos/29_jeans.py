"""Folge 29: Warum hat deine Jeans diese winzige Tasche?  (9:16, ~42 s)

„Warum eigentlich?“-Alltagsrätsel im neuen Stil: Wort-für-Wort-Untertitel (ev/shorts.py), Soundeffekte, schnelle Schnitte.
Keine Markenlogos.

Rendern:   python3 videos/29_jeans.py
Vorschau:  python3 videos/29_jeans.py --stills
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

DENIM = ((0, "#1c3a66"), (0.6, "#234878"), (1, "#1a3460"))
SEPIA = ((0, "#3b2a1a"), (0.5, "#6a4a28"), (1, "#c9a46a"))
DARK = ((0, "#121a30"), (0.6, "#1a2440"), (1, "#202c4e"))
STITCH = "#e8a33d"
COPPER = "#c87533"
GOLD = "#FFD23F"
RED = "#ff3b3b"
GREEN = "#2ecc71"
WHITE = "#ffffff"
INK = "#14213d"

rng = random.Random(29)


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
    if k <= 0:
        return
    p.circle(x, y, r * k, col)
    p.line([(x - r * 0.45, y), (x - r * 0.1, y + r * 0.35), (x + r * 0.5, y - r * 0.35)], WHITE, r * 0.2 * k)


def cross(p, x, y, r, k=1.0):
    if k <= 0:
        return
    p.circle(x, y, r * k, RED)
    p.line([(x - r * 0.4, y - r * 0.4), (x + r * 0.4, y + r * 0.4)], WHITE, r * 0.2 * k)
    p.line([(x - r * 0.4, y + r * 0.4), (x + r * 0.4, y - r * 0.4)], WHITE, r * 0.2 * k)


def denim(t, stops=DENIM):
    cv = canvas(stops)
    p = Pen(cv)
    for i in range(-40, 60):
        x = i * 30
        p.line([(x, 0), (x + 900, 1920)], mix(stops[1][1], "#ffffff", 0.05), 3, caps=False)
    return cv, p


def dashed(p, pts, col=STITCH, w=5, dash=18, gap=12):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 1:
            continue
        n = int(L / (dash + gap)) + 1
        for i in range(n):
            a = i * (dash + gap) / L
            b = min(1.0, (i * (dash + gap) + dash) / L)
            if a >= 1:
                break
            p.line([(lerp(x0, x1, a), lerp(y0, y1, a)), (lerp(x0, x1, b), lerp(y0, y1, b))], col, w)


# Große Vordertasche (Nahaufnahme), Mini-Tasche darin
POCKET = [(120, 760), (560, 760), (600, 900), (700, 1080), (900, 1180), (960, 1180), (960, 1800), (120, 1800)]
MINI = (560, 1180, 860, 1460)          # Mini-Tasche x0, y0, x1, y1
RIVETS = [(560, 770), (940, 1190)]


def pocket_closeup(p, cv, t, glow_mini=0.0, rivet_glow=0.0, mini_items=None):
    p.poly(POCKET, "#3d70b8")
    dashed(p, [(120, 740), (560, 740), (620, 890), (720, 1060), (960, 1160)], STITCH, 6)
    dashed(p, [(120, 720), (960, 720)], STITCH, 5)
    x0, y0, x1, y1 = MINI
    if glow_mini > 0:
        place(cv, glow(260, GOLD, 0.5 * glow_mini), (x0 + x1) / 2, (y0 + y1) / 2)
    p.rrect((x0, y0, x1, y1), 12, "#5a8ed6")
    dashed(p, [(x0 + 14, y0 + 30), (x1 - 14, y0 + 30)], STITCH, 5)
    dashed(p, [(x0 + 14, y0 + 30), (x0 + 14, y1 - 14), (x1 - 14, y1 - 14), (x1 - 14, y0 + 30)], STITCH, 5)
    if mini_items:
        mini_items(p, cv)
    for rx, ry in RIVETS:
        if rivet_glow > 0:
            place(cv, glow(70, COPPER, 0.8 * rivet_glow), rx, ry)
        p.circle(rx, ry, 20, COPPER, "#8a4a1a", 4)
        p.circle(rx - 5, ry - 5, 6, "#f0b07a")


def pocket_watch(p, cv, x, y, r, rot=0.0, chain=True):
    if chain:
        pts = [(x + r * 0.2 + i * 22, y - r - 10 - 20 * math.sin(i * 0.6)) for i in range(12)]
        for px, py in pts:
            p.circle(px, py, 7, GOLD, "#b8862f", 2)
    p.circle(x, y, r, GOLD, "#b8862f", 6)
    p.circle(x, y, r * 0.82, "#fff6e0")
    for i in range(12):
        a = 2 * math.pi * i / 12
        p.line([(x + math.cos(a) * r * 0.65, y + math.sin(a) * r * 0.65),
                (x + math.cos(a) * r * 0.75, y + math.sin(a) * r * 0.75)], INK, 3)
    p.line([(x, y), (x + r * 0.5 * math.sin(rot), y - r * 0.5 * math.cos(rot))], INK, 5)
    p.line([(x, y), (x + r * 0.35 * math.sin(rot / 12), y - r * 0.35 * math.cos(rot / 12))], INK, 7)
    p.rrect((x - 10, y - r - 26, x + 10, y - r + 2), 4, GOLD)


# ------------------------------------------------------------ Szenen
def s1_hook(t):
    cv, p = denim(t)
    pocket_closeup(p, cv, t, glow_mini=0.6 + 0.4 * math.sin(t * 6))
    if t > 1.0:
        place(cv, text_sprite("?", 220, color=GOLD), 860, 920, ease_out_back(prog(t, 1.0, 1.4)))
    return punch(cv, t, 0.6, 1.2, 10 * (1 - prog(t, 0.2, 0.8)))


def s2_1873(t):
    cv = canvas(SEPIA)
    p = Pen(cv)
    p.poly([(0, 1300), (200, 1050), (380, 1220), (620, 980), (860, 1200), (1080, 1080), (1080, 1920), (0, 1920)],
           "#8a6a3a")
    p.poly([(0, 1500), (1080, 1450), (1080, 1920), (0, 1920)], "#a8844a")
    place(cv, text_sprite("*1873*", 150, hl=GOLD), 540, 780, ease_out_back(prog(t, 0.2, 0.6)))
    k = ease_out_back(prog(t, 1.0, 1.4))
    if k > 0:
        cx, cy = 340, 1580
        p.ellipse((cx - 170 * k, cy - 40 * k, cx + 170 * k, cy + 40 * k), "#5a5f6a")
        p.ellipse((cx - 140 * k, cy - 30 * k, cx + 140 * k, cy + 26 * k), "#7a808c")
        for i in range(5):
            p.circle(cx - 60 * k + i * 30 * k, cy - 4 * k + (i % 2) * 8 * k, 10 * k, GOLD)
    k2 = ease_out_back(prog(t, 1.8, 2.2))
    if k2 > 0:
        hx, hy = 760, 1560
        p.ellipse((hx - 190 * k2, hy - 30 * k2, hx + 190 * k2, hy + 30 * k2), "#6a4a2a")
        p.rrect((hx - 100 * k2, hy - 130 * k2, hx + 100 * k2, hy), 40 * k2, "#7a5a32")
        p.rrect((hx - 100 * k2, hy - 40 * k2, hx + 100 * k2, hy - 16 * k2), 4, "#3a2a1a")
    pill(cv, "Goldgräber & Cowboys", 540, 1180, "#f3ead8", scale=ease_out_back(prog(t, 2.4, 2.75)), size=48)
    return punch(cv, t)


def s3_taschenuhr(t):
    cv, p = denim(t, DARK)
    # Armbanduhr durchgestrichen
    k = ease_out_back(prog(t, 0.1, 0.4))
    if k > 0:
        x, y = 280, 1150
        p.rrect((x - 40 * k, y - 200 * k, x + 40 * k, y + 200 * k), 16 * k, "#3a3f4e")
        p.circle(x, y, 90 * k, "#c9ced8")
        p.circle(x, y, 74 * k, WHITE)
        cross(p, x + 90 * k, y - 140 * k, 44, ease_out_back(prog(t, 0.6, 0.9)))
    k2 = ease_out_back(prog(t, 0.9, 1.3))
    if k2 > 0:
        pocket_watch(p, cv, 760, 1180, 150 * k2, t * 4)
        check(p, 900, 980, 44, ease_out_back(prog(t, 1.4, 1.7)))
    return punch(cv, t)


def s4_eigene_tasche(t):
    cv, p = denim(t)
    if t < 2.6:
        # große Tasche: Uhr rutscht herum
        p.poly(POCKET, "#3d70b8")
        dashed(p, [(120, 740), (560, 740), (620, 890), (720, 1060), (960, 1160)], STITCH, 6)
        wx = 400 + 220 * math.sin(t * 3)
        wy = 1450 + 120 * math.sin(t * 4.3)
        pocket_watch(p, cv, wx, wy, 90, t * 4, chain=False)
        if t > 1.4:
            p.line([(wx - 40, wy - 20), (wx + 10, wy + 10), (wx - 10, wy + 40)], RED, 5)
            cross(p, 860, 1600, 50, ease_out_back(prog(t, 1.4, 1.7)))
    else:
        def items(pp, ccv):
            k = ease_out_back(prog(t, 2.8, 3.3))
            yy = lerp(MINI[1] - 300, (MINI[1] + MINI[3]) / 2 + 20, k)
            pocket_watch(pp, ccv, (MINI[0] + MINI[2]) / 2, yy, 110, t * 4, chain=False)
        pocket_closeup(p, cv, t, glow_mini=prog(t, 3.2, 3.6), mini_items=items)
        check(p, 900, 1560, 56, ease_out_back(prog(t, 3.4, 3.7)))
        pill(cv, "Uhrentasche", 360, 1600, GOLD, scale=ease_out_back(prog(t, 3.5, 3.85)), size=52)
    return punch(cv, t)


def s5_heute(t):
    cv, p = denim(t)
    pocket_closeup(p, cv, t)
    items = [("Kleingeld", "coin"), ("Feuerzeug", "lighter"), ("Plektrum", "pick")]
    for i, (lab, kind) in enumerate(items):
        k = ease_out_back(prog(t, 0.3 + i * 0.7, 0.6 + i * 0.7))
        if k <= 0:
            continue
        x, y = 220 + i * 320, 900 - 0 * k
        if kind == "coin":
            p.circle(x, y, 60 * k, GOLD, "#b8862f", 6)
            place(cv, text_sprite("€", int(50), color="#8a6a10", stroke=0), x, y, k)
        elif kind == "lighter":
            p.rrect((x - 40 * k, y - 70 * k, x + 40 * k, y + 70 * k), 14, RED)
            p.rrect((x - 30 * k, y - 100 * k, x + 30 * k, y - 66 * k), 6, "#c9ced8")
        else:
            p.poly([(x - 55 * k, y - 50 * k), (x + 55 * k, y - 50 * k), (x, y + 70 * k)], "#ff8fc7")
        place(cv, text_sprite(lab, 40, weight="bold", stroke=0, color=WHITE), x, y + 110, k)
    return punch(cv, t)


def s6_nieten(t):
    cv, p = denim(t)
    pocket_closeup(p, cv, t, rivet_glow=0.6 + 0.4 * math.sin(t * 7))
    for rx, ry in RIVETS:
        k = ease_out_back(prog(t, 0.6, 1.0))
        p.circle(rx, ry, 60 * k, None, GOLD, 6)
    pill(cv, "Nieten", 760, 900, COPPER, scale=ease_out_back(prog(t, 1.0, 1.35)), fg=WHITE, size=56)
    return punch(cv, t)


def s7_reissen(t):
    cv, p = denim(t)
    p.poly(POCKET, "#3d70b8")
    dashed(p, [(120, 740), (560, 740), (620, 890), (720, 1060), (960, 1160)], STITCH, 6)
    tear = ease_out(prog(t, 0.6, 1.8))
    fixed = t > 2.8
    if not fixed:
        pts = [(560 + 120 * u, 770 + 50 * u + 14 * math.sin(u * 20)) for u in [i / 20 for i in range(21)]]
        n = max(2, int(21 * tear))
        p.line(pts[:n], "#0b1a33", 14)
        p.line(pts[:n], RED, 4)
        if tear > 0.5:
            pill(cv, "reißt ab!", 760, 1000, RED, scale=ease_out_back(prog(t, 1.4, 1.7)), fg=WHITE, size=52)
    else:
        k = ease_out_back(prog(t, 2.8, 3.1))
        for rx, ry in RIVETS:
            place(cv, glow(80, COPPER, 0.9), rx, ry)
            p.circle(rx, ry, 20 * k + 10 * (1 - k), COPPER, "#8a4a1a", 4)
        # Hammer
        hx, hy = 640, lerp(560, 700, ease_in_out(prog(t, 2.5, 2.8)))
        if t < 3.4:
            p.line([(hx, hy), (hx + 180, hy - 180)], "#8a6a42", 22)
            p.rrect((hx - 60, hy - 30, hx + 60, hy + 30), 10, "#5a5f6a")
        pill(cv, "Kupfernieten: bombenfest!", 540, 1000, GREEN, scale=ease_out_back(prog(t, 3.2, 3.55)), fg=WHITE,
             size=48)
    shake = 14 * (1 - prog(t, 2.8, 3.3)) if t > 2.8 else 0
    return punch(cv, t, shake=shake)


def s8_jeans(t):
    cv, p = denim(t, DARK)
    cx = 540
    k = ease_out_back(prog(t, 0.1, 0.5))
    top, bot = 760, 1800
    p.rrect((cx - 300 * k, top, cx + 300 * k, top + 90), 12, "#2a5590")
    p.poly([(cx - 300 * k, top + 80), (cx + 300 * k, top + 80), (cx + 280 * k, bot), (cx + 40 * k, bot), (cx, top + 420),
            (cx - 40 * k, bot), (cx - 280 * k, bot)], "#2f5e9c")
    dashed(p, [(cx - 300 * k, top + 80), (cx + 300 * k, top + 80)], STITCH, 4)
    dashed(p, [(cx + 30 * k, top + 280), (cx + 180 * k, top + 280)], STITCH, 4)
    p.rrect((cx + 40 * k, top + 120, cx + 160 * k, top + 230), 8, "#3a6aaa")
    for rx, ry in ((cx - 250 * k, top + 110), (cx + 250 * k, top + 110), (cx + 170 * k, top + 120)):
        p.circle(rx, ry, 10, COPPER)
    place(cv, glow(120, GOLD, 0.5 + 0.3 * math.sin(t * 6)), cx + 100 * k, top + 175)
    return punch(cv, t)


def s9_ende(t):
    cv, p = denim(t)
    pocket_closeup(p, cv, t, glow_mini=0.6 + 0.4 * math.sin(t * 6))
    pill(cv, "Wusstest du das? Schreib's in die Kommentare!", 540, 760, GOLD, scale=ease_out_back(prog(t, 0.4, 0.75)),
         size=38)
    return punch(cv, t)


SCENES = [
    (3.2, s1_hook, [(0.0, "Diese winzige Tasche an deiner Jeans hat einen Grund – und der ist über 150 Jahre alt.")]),
    (4.6, s2_1873, [(0.1, "1873 entstanden die ersten Jeans – als robuste Arbeitshosen für Goldgräber und Cowboys.")]),
    (2.8, s3_taschenuhr, [(0.1, "Damals trug man keine Armbanduhr, sondern eine Taschenuhr.")]),
    (4.8, s4_eigene_tasche, [(0.1, "In einer großen Tasche wäre sie herumgerutscht und kaputtgegangen. Also bekam sie ihre eigene kleine Tasche.")]),
    (3.4, s5_heute, [(0.1, "Heute steckt da eher Kleingeld, ein Feuerzeug oder ein Plektrum drin.")]),
    (2.8, s6_nieten, [(0.1, "Und die kleinen Metallknöpfe an den Ecken? Das sind Nieten.")]),
    (5.0, s7_reissen, [(0.1, "Ein Schneider hatte damals ein Problem: Die Taschen rissen ständig ab. Mit Kupfernieten hielten sie plötzlich bombenfest.")]),
    (2.6, s8_jeans, [(0.1, "Daraus wurde die Jeans, wie wir sie heute kennen.")]),
    (3.0, s9_ende, [(0.1, "Hättest du es gewusst? Folge für mehr: Warum eigentlich?")]),
]


def _sfx():
    starts = [sum(d for d, _, _ in SCENES[:i]) for i in range(len(SCENES))]
    out = [(s, "whoosh", 0.35) for s in starts[1:]]
    out += [(starts[0] + 1.0, "pop", 0.5),
            (starts[2] + 0.6, "wrong", 0.35), (starts[2] + 1.4, "ding", 0.4),
            (starts[3] + 1.4, "wrong", 0.35), (starts[3] + 3.3, "ding", 0.45),
            (starts[4] + 0.3, "pop", 0.45), (starts[4] + 1.0, "pop", 0.45), (starts[4] + 1.7, "pop", 0.45),
            (starts[6] + 1.4, "wrong", 0.35), (starts[6] + 2.8, "stamp", 0.7), (starts[6] + 3.2, "ding", 0.45),
            (starts[8] + 0.4, "pop", 0.5)]
    return out


VIDEO = Video(SCENES, sfx=_sfx())
VIDEO.overlay = word_captions(VIDEO, y=520)

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=1.4)
