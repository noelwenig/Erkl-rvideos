"""Reihe „Du machst das falsch!“: Dein Weihnachtsbaum nadelt – das machst du falsch.  (9:16, ~36 s)

Rendern:   python3 videos/37_weihnachtsbaum.py
Vorschau:  python3 videos/37_weihnachtsbaum.py --stills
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

XMAS = ((0, "#0c1a14"), (0.6, "#13281e"), (1, "#1c3a2a"))
WARMROOM = ((0, "#2a1010"), (0.6, "#3e1a14"), (1, "#52261a"))
RED = "#ff3b3b"
GREEN = "#2ecc71"
GOLD = "#FFD23F"
ORANGE = "#ff8a3d"
BLUE = "#4fa3ff"
WHITE = "#ffffff"
INK = "#14213d"
FIR = "#1f8a4a"
FIR_D = "#156a38"
DRY = "#9a7a3a"
BARK = "#6a4428"
WOOD = "#e8c690"

rng = random.Random(37)
BALLS = [(rng.uniform(-0.8, 0.8), rng.uniform(0.15, 0.95), rng.choice([RED, GOLD, "#4fa3ff", "#ff6bd6"]))
         for _ in range(14)]
LIGHTS = [(rng.uniform(-0.85, 0.85), rng.uniform(0.1, 0.95), rng.uniform(0, 6.28)) for _ in range(22)]
NEEDLES = [(rng.uniform(-1, 1), rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(0, 6.28)) for _ in range(70)]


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
    img = Image.new("RGBA", (560 * S, 220 * S), (0, 0, 0, 0))
    ip = Pen(img)
    ip.rrect((10, 10, 550, 210), 24, "#fff6eeee", col, 14)
    place(img, text_sprite(text, 130, color=col, stroke=0), 280, 110)
    img = img.rotate(10, expand=True, resample=Image.BILINEAR)
    place(cv, img, x, y, scale, alpha)


def check(p, x, y, r, k=1.0, col=GREEN):
    if k <= 0.02:
        return
    p.circle(x, y, r * k, col)
    p.line([(x - r * 0.45, y), (x - r * 0.1, y + r * 0.35), (x + r * 0.5, y - r * 0.35)], WHITE, r * 0.2 * k)


def star(p, x, y, r, col=GOLD):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    p.poly(pts, col)


def tree(cv, p, x, y_base, s=1.0, dry=0.0, t=0.0, lights=True, falling=0.0, stand=True):
    """Tannenbaum; y_base = Unterkante Ständer."""
    col = mix(FIR, DRY, dry)
    col_d = mix(FIR_D, mix(DRY, "#000000", 0.2), dry)
    if stand:
        p.rrect((x - 120 * s, y_base - 90 * s, x + 120 * s, y_base), 26 * s, "#7a1e1e")
    p.rrect((x - 30 * s, y_base - 200 * s, x + 30 * s, y_base - 60 * s), 8 * s, BARK)
    top = y_base - 1000 * s
    for i in range(4):
        yb = lerp(y_base - 170 * s, top + 260 * s, i / 3)
        w = lerp(360, 150, i / 3) * s
        p.poly([(x - w, yb), (x + w, yb), (x, yb - 340 * s)], col_d)
        p.poly([(x - w + 20 * s, yb - 20 * s), (x + w - 20 * s, yb - 20 * s), (x, yb - 330 * s)], col)
    h = 1000 * s - 200 * s
    for u, v, c in BALLS:
        yy = y_base - 200 * s - v * h * 0.9
        ww = lerp(330, 60, v) * s
        p.circle(x + u * ww * 0.9, yy, 22 * s, c)
        p.circle(x + u * ww * 0.9 - 7 * s, yy - 7 * s, 7 * s, WHITE)
    if lights and dry < 0.5:
        for u, v, ph in LIGHTS:
            yy = y_base - 200 * s - v * h * 0.9
            ww = lerp(330, 60, v) * s
            k = 0.5 + 0.5 * math.sin(t * 5 + ph)
            place(cv, glow(26 * s, GOLD, 0.8 * k), x + u * ww * 0.85, yy)
    star(p, x, top - 10 * s, 60 * s)
    if falling > 0:
        for u, v, sp, ph in NEEDLES:
            if v > falling:
                continue
            f = ((t * (0.4 + sp * 0.5) + ph) % 1.0)
            nx = x + u * 330 * s * (1 - f * 0.2) + 20 * math.sin(t * 3 + ph)
            ny = lerp(y_base - 900 * s + (1 - abs(u)) * 400 * s, y_base, f)
            a = ph + t * 2
            p.line([(nx - 12 * math.cos(a), ny - 12 * math.sin(a)), (nx + 12 * math.cos(a), ny + 12 * math.sin(a))],
                   DRY, 5)
        p.ellipse((x - 300 * s, y_base - 20 * s, x + 300 * s, y_base + 30 * s), mix(DRY, "#3a2a14", 0.3))


def trunk(p, x, y_cut, s=1.0, sealed=0.0, fresh=0.0, peel=0.0, veins=0.0):
    """Stamm-Nahaufnahme, senkrecht; y_cut = Schnittkante unten."""
    w = 110 * s
    p.rrect((x - w, 650, x + w, y_cut), 20 * s, BARK)
    if veins > 0:
        for i in range(5):
            vx = x - w + 20 * s + i * (2 * w - 40 * s) / 4
            p.line([(vx, 700), (vx, y_cut - 20)], mix(BARK, BLUE, veins), 10 * s)
    # Rinde-Struktur
    if peel < 1:
        for i in range(8):
            yy = 700 + i * (y_cut - 720) / 8
            p.line([(x - w + 20 * s, yy), (x - w + 60 * s, yy + 30 * s)], mix(BARK, "#000000", 0.3), 6 * s)
            p.line([(x + w - 60 * s, yy + 20 * s), (x + w - 20 * s, yy + 50 * s)], mix(BARK, "#000000", 0.3), 6 * s)
    if peel > 0:
        yp = lerp(y_cut, 700, peel)
        p.rrect((x - w, yp, x + w, y_cut), 20 * s, "#e8d29a")
        for i in range(5):
            vx = x - w + 20 * s + i * (2 * w - 40 * s) / 4
            p.line([(vx, yp + 10), (vx, y_cut - 20)], RED, 8 * s)
    # Schnittfläche (Ellipse unten)
    face = mix(mix("#d9b87a", "#5a3a1a", sealed), WOOD, fresh)
    p.ellipse((x - w, y_cut - 40 * s, x + w, y_cut + 40 * s), face)
    for r in (0.7, 0.45, 0.2):
        p.d.ellipse([(x - w * r) * S, (y_cut - 40 * s * r) * S, (x + w * r) * S, (y_cut + 40 * s * r) * S],
                    outline=(120, 80, 40, 200), width=int(3 * S))


# ------------------------------------------------------------ Szenen
def s1_hook(t):
    cv = canvas(XMAS)
    p = Pen(cv)
    tree(cv, p, 540, 1800, 0.93, dry=0.35 * prog(t, 0, 1.5), t=t, falling=0.4 + 0.6 * prog(t, 0, 1.5))
    slam = 0.55
    if t > slam - 0.12:
        k = prog(t, slam - 0.12, slam)
        stamp(cv, 540, 1150, lerp(2.4, 1.0, ease_in_out(k)), min(1, 2 * k))
    shake = 16 * (1 - prog(t, slam, slam + 0.6)) if t > slam else 0
    return punch(cv, t, 0.5, 1.12, shake)


def s2_zugetrocknet(t):
    cv = canvas(XMAS)
    p = Pen(cv)
    trunk(p, 540, 1420, 1.4, sealed=1.0)
    # Wasser kommt nicht rein
    p.rrect((260, 1480, 820, 1700), 30, "#2a6ad9")
    for i in range(4):
        u = (t * 1.2 + i / 4) % 1.0
        yy = lerp(1600, 1500, min(u * 2, 1))
        bx = 420 + i * 80
        if u < 0.5:
            p.arrow(bx, 1620, bx, yy, "#9fd6ff", 8, 22)
        else:
            p.circle(bx, 1500 + (u - 0.5) * 120, 10, "#9fd6ff")
    if t > 1.2:
        p.line([(380, 1430), (700, 1430)], RED, 12)
        pill(cv, "zugetrocknet!", 540, 820, RED, scale=ease_out_back(prog(t, 1.2, 1.55)), fg=WHITE, size=56)
    pill(cv, "Fehler 1", 180, 700, RED, scale=ease_out_back(prog(t, 0.1, 0.4)), fg=WHITE, size=46)
    return punch(cv, t)


def s3_absaegen(t):
    cv = canvas(XMAS)
    p = Pen(cv)
    cut = prog(t, 0.3, 1.5)
    fall = ease_in_out(prog(t, 1.5, 2.1))
    trunk(p, 540, 1400, 1.4, sealed=0.0 if fall > 0 else 1.0, fresh=fall)
    # abgesägte Scheibe
    if fall < 1:
        y = 1400 + 50 + 300 * fall * fall
        p.rrect((540 - 154, 1400 + 10, 540 + 154, y + 20), 14, BARK)
        p.ellipse((540 - 154, y - 36, 540 + 154, y + 36), "#5a3a1a")
    # Säge
    if fall <= 0:
        sx = 540 + 200 * math.sin(t * 14) * (1 if cut < 1 else 0) + lerp(300, 0, cut)
        p.rrect((sx - 260, 1395, sx + 120, 1425), 6, "#c9d2de")
        for i in range(12):
            p.poly([(sx - 250 + i * 30, 1425), (sx - 235 + i * 30, 1445), (sx - 220 + i * 30, 1425)], "#a9b2c0")
        p.rrect((sx + 100, 1370, sx + 220, 1450), 24, RED)
    if fall >= 1:
        place(cv, glow(160, GOLD, 0.6), 540, 1400)
        check(p, 860, 1300, 70, ease_out_back(prog(t, 2.1, 2.45)))
    pill(cv, "2–3 cm frisch absägen", 540, 820, GOLD, scale=ease_out_back(prog(t, 0.2, 0.55)), size=54)
    return punch(cv, t)


def s4_rinde(t):
    cv = canvas(XMAS)
    p = Pen(cv)
    peel = ease_in_out(prog(t, 0.3, 1.6))
    trunk(p, 540, 1650, 1.4, sealed=0.0, fresh=1.0, peel=peel * 0.55)
    if peel < 1:
        kx = 540 + 170
        ky = lerp(1650, 1650 - 0.55 * 950, peel)
        p.poly([(kx, ky), (kx + 40, ky - 10), (kx + 40, ky + 200), (kx, ky + 160)], "#c9d2de")
        p.rrect((kx, ky + 150, kx + 40, ky + 330), 14, "#3a3a44")
    if t > 1.7:
        place(cv, glow(180, RED, 0.5), 540, 1400)
        pill(cv, "hier fließt das Wasser!", 540, 1800, RED, scale=ease_out_back(prog(t, 1.7, 2.05)), fg=WHITE, size=52)
    pill(cv, "Fehler 2", 180, 700, RED, scale=ease_out_back(prog(t, 0.1, 0.4)), fg=WHITE, size=46)
    return punch(cv, t)


def s5_wasser(t):
    cv = canvas(XMAS)
    p = Pen(cv)
    # Ständer im Schnitt
    x, y = 420, 1500
    p.rrect((x - 260, y - 200, x + 260, y + 200), 40, "#7a1e1e")
    p.rrect((x - 220, y - 170, x + 220, y + 170), 30, "#3a0e0e")
    lvl = lerp(y - 140, y + 150, ease_in_out(prog(t, 0.4, 2.4)))
    p.rrect((x - 220, lvl, x + 220, y + 170), 30, "#2a6ad9")
    p.rrect((x - 40, 700, x + 40, y + 140), 10, BARK)
    # 2-Liter-Flasche
    k = ease_out_back(prog(t, 1.2, 1.55))
    if k > 0.02:
        bx, by = 840, 1330
        p.rrect((bx - 90 * k, by - 220 * k, bx + 90 * k, by + 220 * k), 40 * k, "#9fd6ff")
        p.rrect((bx - 34 * k, by - 290 * k, bx + 34 * k, by - 210 * k), 12 * k, "#2a6ad9")
        place(cv, text_sprite("2 L", 70, color=INK, stroke=0), bx, by, k)
    pill(cv, "bis zu 2 Liter am Tag!", 540, 1800, BLUE, scale=ease_out_back(prog(t, 1.6, 1.95)), fg=WHITE, size=52)
    pill(cv, "Fehler 3", 180, 700, RED, scale=ease_out_back(prog(t, 0.1, 0.4)), fg=WHITE, size=46)
    return punch(cv, t)


def heater(p, x, y, t):
    p.rrect((x - 150, y - 300, x + 150, y), 30, "#e9e4f4")
    for i in range(5):
        p.rrect((x - 130 + i * 55, y - 280, x - 95 + i * 55, y - 20), 16, "#d0c9e2")
    for i in range(3):
        u = (t * 0.8 + i / 3) % 1.0
        p.line([(x - 140 + 10 * math.sin(t * 4 + i) - u * 160 - v * 30, y - 150 - 60 * i + 20 * math.sin(v * 6 + t * 3))
                for v in [j / 6 for j in range(7)]], mix("#3e1a14", ORANGE, (1 - u)), 7)


def s6_heizung(t):
    cv = canvas(WARMROOM)
    p = Pen(cv)
    d = ease_in_out(prog(t, 0.6, 2.8))
    tree(cv, p, 420, 1780, 0.9, dry=d, t=t, falling=d)
    heater(p, 880, 1720, t)
    if d > 0.7:
        pill(cv, "trocknet aus!", 540, 820, RED, scale=ease_out_back(prog(t, 2.2, 2.55)), fg=WHITE, size=56)
    return punch(cv, t)


def s7_gruen(t):
    cv = canvas(XMAS)
    p = Pen(cv)
    tree(cv, p, 540, 1800, 0.93, dry=0.0, t=t)
    check(p, 880, 860, 70, ease_out_back(prog(t, 0.6, 0.95)))
    return punch(cv, t)


def s8_ende(t):
    cv = canvas(XMAS)
    p = Pen(cv)
    tree(cv, p, 540, 1800, 0.93, dry=0.2, t=t, falling=0.4)
    k = ease_out_back(prog(t, 0.2, 0.5))
    if k > 0.02:
        bx, by = 880, 820
        s = k * (1 + 0.06 * math.sin(t * 8))
        p.poly([(bx - 80 * s, by - 110 * s), (bx + 80 * s, by - 110 * s), (bx + 80 * s, by + 110 * s),
                (bx, by + 50 * s), (bx - 80 * s, by + 110 * s)], GOLD)
        pill(cv, "Speichern nicht vergessen!", 400, 820, WHITE, scale=k, size=40)
    return punch(cv, t)


SCENES = [
    (2.4, s1_hook, [(0.0, "Stopp! Dein Weihnachtsbaum nadelt – weil du das falsch machst!")]),
    (4.6, s2_zugetrocknet, [(0.1, "Fehler eins: Baum direkt in den Ständer. Doch der Stamm ist längst zugetrocknet – er kann kaum noch Wasser ziehen.")]),
    (2.8, s3_absaegen, [(0.1, "Also: unten zwei, drei Zentimeter frisch absägen.")]),
    (4.2, s4_rinde, [(0.1, "Fehler zwei: Rinde abschälen, damit er in den Ständer passt. Genau dort fließt das Wasser nach oben!")]),
    (4.0, s5_wasser, [(0.1, "Fehler drei: zu wenig Wasser. Ein frischer Baum trinkt am Anfang bis zu zwei Liter am Tag.")]),
    (3.4, s6_heizung, [(0.1, "Und bitte nicht direkt neben die Heizung – da trocknet er in Rekordzeit aus.")]),
    (2.2, s7_gruen, [(0.1, "So bleibt er bis Silvester grün!")]),
    (2.4, s8_ende, [(0.1, "Speicher dir das! Und folge für mehr.")]),
]


def _sfx():
    starts = [sum(d for d, _, _ in SCENES[:i]) for i in range(len(SCENES))]
    out = [(s, "whoosh", 0.35) for s in starts[1:]]
    out += [(starts[0] + 0.43, "stamp", 0.7),
            (starts[1] + 1.2, "wrong", 0.4),
            (starts[2] + 1.5, "pop", 0.45), (starts[2] + 2.1, "ding", 0.45),
            (starts[3] + 1.7, "wrong", 0.4),
            (starts[4] + 1.2, "pop", 0.45),
            (starts[5] + 2.2, "wrong", 0.4),
            (starts[6] + 0.6, "ding", 0.5),
            (starts[7] + 0.2, "pop", 0.5)]
    return out


VIDEO = Video(SCENES, sfx=_sfx())
VIDEO.overlay = word_captions(VIDEO, y=520)

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=1.0)
