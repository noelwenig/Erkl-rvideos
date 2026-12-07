"""Reihe „Du machst das falsch!“ – Folge 1: Du lüftest im Winter falsch.  (9:16, ~35 s)

Neues Kurzformat: Wort-für-Wort-Untertitel (ev/shorts.py), Soundeffekte (ElevenLabs), Schnitte alle 2–4 s.

Rendern:   python3 videos/24_lueften.py
Vorschau:  python3 videos/24_lueften.py --stills      (Untertitel dann nur geschätzt getimt)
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

WALL = ((0, "#e9dcc7"), (0.6, "#f2e8d8"), (1, "#e0d2bc"))
COLDWALL = ((0, "#9fb8d6"), (0.6, "#c4d4e8"), (1, "#a9bcd4"))
DARK = ((0, "#101a33"), (0.6, "#1a2a50"), (1, "#22345e"))
RED = "#ff3b3b"
GREEN = "#2ecc71"
GOLD = "#FFD23F"
BLUE = "#4fa3ff"
HEAT = "#ff7a3d"
WHITE = "#ffffff"
INK = "#14213d"

rng = random.Random(24)
SNOW = [(rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(3, 7)) for _ in range(40)]


def pill(cv, text, cx, cy, color, alpha=1.0, scale=1.0, size=42, fg=INK):
    spr = text_sprite(text, size, weight="bold", stroke=0, color=fg, max_w=900)
    w, h = spr.width / S + 52, spr.height / S + 24
    img = Image.new("RGBA", (int(w * S) + 4, int(h * S) + 4), (0, 0, 0, 0))
    Pen(img).rrect((0, 0, w, h), h / 2, color)
    place(img, spr, w / 2, h / 2)
    place(cv, img, cx, cy, scale, alpha)


def faded(cv, alpha, draw):
    if alpha <= 0.01:
        return
    lay, lp = layer()
    draw(lp)
    if alpha < 0.999:
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
    cv.alpha_composite(lay)


def punch(cv, t, dur=0.35, z0=1.08, shake=0.0):
    """Kurzer Zoom am Szenenanfang (schneller Schnitt-Effekt) + optional Wackeln."""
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


# ------------------------------------------------------------ Fenster + Heizung
WX, WY, WW, WH = 540, 1060, 560, 620


def outside(p, t, x0, y0, x1, y1):
    if y1 - y0 < 2 or x1 - x0 < 2:
        return
    p.rrect((x0, y0, x1, y1), 4, "#bcd3ea")
    for u, v, r in SNOW:
        x = x0 + u * (x1 - x0)
        y = y0 + ((v * (y1 - y0) + t * 80) % (y1 - y0))
        p.circle(x, y, r, WHITE)


def window(p, cv, t, state="closed", k=1.0):
    x0, y0, x1, y1 = WX - WW / 2, WY - WH / 2, WX + WW / 2, WY + WH / 2
    p.rrect((x0 - 30, y0 - 30, x1 + 30, y1 + 30), 10, "#fafafa")
    if state == "open":
        outside(p, t, x0, y0, x1, y1)
        # linker Flügel geschlossen, rechter weit offen (schmal zur Seite gedreht)
        p.rrect((x0, y0, WX - 8, y1), 4, "#cfe2f5", "#ffffff", 14)
        sw = lerp(WW / 2, 60, k)
        p.poly([(WX + 8 + (WW / 2 - 8) * (1 - k), y0 + 30 * k), (WX + 8 + (WW / 2 - 8) * (1 - k) + sw, y0 - 10 * k),
                (WX + 8 + (WW / 2 - 8) * (1 - k) + sw, y1 + 10 * k), (WX + 8 + (WW / 2 - 8) * (1 - k), y1 - 30 * k)],
               "#e8f1fb")
        p.line([(WX + 8 + (WW / 2 - 8) * (1 - k), y0 + 30 * k), (WX + 8 + (WW / 2 - 8) * (1 - k), y1 - 30 * k)],
               WHITE, 12)
    else:
        p.rrect((x0, y0, x1, y1), 4, "#cfe2f5")
        p.rrect((x0 + 14, y0 + 14, WX - 14, y1 - 14), 4, "#dceaf8")
        p.rrect((WX + 14, y0 + 14, x1 - 14, y1 - 14), 4, "#dceaf8")
        p.line([(WX, y0), (WX, y1)], "#fafafa", 22, caps=False)
        if state == "tilt":
            gap = 34 * k
            outside(p, t, WX + 22, y0 + 6, x1 - 8, y0 + 6 + gap)
            p.poly([(WX + 14, y0 + 6 + gap), (x1 - 8, y0 + 6 + gap), (x1 - 8, y0 + 16 + gap),
                    (WX + 14, y0 + 16 + gap)], "#9fb3cc")
    p.rrect((WX - 8, WY - 40, WX + 8, WY + 40), 6, "#c9ced8")


def radiator(p, cv, t, hot=1.0, knob_angle=0.0, out=False):
    rx0, rx1, ry0, ry1 = WX - 260, WX + 260, 1460, 1640
    if hot > 0.05:
        place(cv, glow(260, HEAT, 0.25 * hot), WX, 1550)
    p.rrect((rx0, ry0, rx1, ry1), 16, "#f4f4f4", "#d8d8d8", 4)
    for i in range(12):
        x = rx0 + 24 + i * 40
        p.rrect((x, ry0 + 14, x + 22, ry1 - 14), 8, "#e6e6e6")
    kx, ky = rx1 + 40, ry0 + 40
    p.circle(kx, ky, 34, "#f4f4f4", "#c9ced8", 4)
    a = math.radians(-90 + knob_angle)
    p.line([(kx, ky), (kx + 24 * math.cos(a), ky + 24 * math.sin(a))], INK, 6)
    if hot > 0.05:
        for i in range(5):
            u = (t * 0.8 + i / 5) % 1.0
            x = rx0 + 60 + i * 100
            ty = ry0 - 20 - 260 * u
            pts = [(x + 14 * math.sin(v * 8 + t * 3), ty - v * 90) for v in [j / 8 for j in range(9)]]
            if out:
                pts = [(px + 220 * u, py - 140 * u) for px, py in pts]
            p.line(pts, mix("#f2e8d8", HEAT, hot * (1 - u)), 6)


def room(t, stops=WALL):
    cv = canvas(stops)
    p = Pen(cv)
    p.rrect((-10, 1680, 1090, 1930), 0, "#b08a62")
    return cv, p


# ------------------------------------------------------------ Szenen
def s1_hook(t):
    cv, p = room(t)
    window(p, cv, t, "tilt", 1.0)
    radiator(p, cv, t, hot=1.0)
    slam = 0.45
    if t > slam - 0.12:
        k = prog(t, slam - 0.12, slam)
        img = Image.new("RGBA", (560 * S, 220 * S), (0, 0, 0, 0))
        ip = Pen(img)
        ip.rrect((10, 10, 550, 210), 24, "#fff6eeee", RED, 14)
        place(img, text_sprite("FALSCH!", 130, color=RED, stroke=0), 280, 110)
        img = img.rotate(10, expand=True, resample=Image.BILINEAR)
        place(cv, img, 540, 1080, lerp(2.4, 1.0, ease_in_out(k)), min(1, 2 * k))
    shake = 16 * (1 - prog(t, slam, slam + 0.6)) if t > slam else 0
    return punch(cv, t, 0.5, 1.12, shake)


def s2_gekippt(t):
    cv, p = room(t)
    window(p, cv, t, "tilt", ease_out_back(prog(t, 0.1, 0.5)))
    radiator(p, cv, t, hot=1.0)
    cx, cy, r = 880, 760, 90
    p.circle(cx, cy, r, WHITE, INK, 6)
    a = t * 6
    p.line([(cx, cy), (cx + 60 * math.sin(a), cy - 60 * math.cos(a))], INK, 6)
    p.line([(cx, cy), (cx + 40 * math.sin(a / 12), cy - 40 * math.cos(a / 12))], INK, 8)
    pill(cv, "den ganzen Tag", cx, cy + 140, WHITE, scale=ease_out_back(prog(t, 0.6, 0.9)), size=40)
    return punch(cv, t)


MOLD = [(rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(8, 22)) for _ in range(40)]


def s3_schimmel(t):
    cold = ease_in_out(prog(t, 0.2, 1.4))
    cv = Image.blend(canvas(WALL), canvas(COLDWALL), cold * 0.8)
    p = Pen(cv)
    p.rrect((-10, 1680, 1090, 1930), 0, "#b08a62")
    faded(cv, 0.5 * cold, lambda lp: lp.rrect((WX - WW / 2 - 140, WY - WH / 2 - 140, WX + WW / 2 + 140,
                                              WY + WH / 2 + 140), 80, "#5f8fd6"))
    window(p, cv, t, "tilt", 1.0)
    # Tropfen
    for i in range(10):
        x = WX - WW / 2 - 60 + (i % 2) * (WW + 120)
        y = WY - WH / 2 + 40 + (i // 2) * 120 + ((t * 60 + i * 30) % 60) * prog(t, 1.4, 2.0)
        if t > 1.4:
            p.ellipse((x - 9, y - 14, x + 9, y + 14), "#7fb8ff")
    mk = prog(t, 2.2, 4.4)
    for dx, dy, r in MOLD:
        if mk <= 0:
            break
        corner = (WX + WW / 2 + 70, WY - WH / 2 - 60) if dx > 0 else (WX - WW / 2 - 70, WY + WH / 2 + 60)
        x, y = corner[0] + dx * 60, corner[1] + dy * 60
        p.circle(x, y, r * mk, "#2f4a2a")
    if mk > 0.3:
        pill(cv, "Schimmel!", 540, 1560, RED, scale=ease_out_back(prog(t, 2.8, 3.1)), fg=WHITE, size=56)
    return punch(cv, t)


COINS = [rng.uniform(0, 1) for _ in range(8)]


def s4_waerme(t):
    cv, p = room(t)
    window(p, cv, t, "tilt", 1.0)
    radiator(p, cv, t, hot=1.0, out=True)
    for i, ph in enumerate(COINS):
        u = (t * 0.7 + ph) % 1.0
        x = lerp(WX - 100 + i * 30, WX + 360, u)
        y = lerp(1420, WY - WH / 2 - 60, u)
        p.circle(x, y, 26, GOLD, "#c99a1a", 4)
        place(cv, text_sprite("€", 30, color="#8a6a10", stroke=0), x, y)
    return punch(cv, t)


def s5_langsam(t):
    cv, p = room(t)
    window(p, cv, t, "tilt", 1.0)
    for i in range(4):
        u = (t * 0.25 + i / 4) % 1.0
        p.arrow(WX + 120 + i * 30, WY - WH / 2 + 30, WX + 120 + i * 30, WY - WH / 2 + 30 + 120 * u, BLUE, 6, 16)
    cx, cy, r = 540, 1460, 150
    p.circle(cx, cy, r, "#13285c", WHITE, 8)
    u = ease_in_out(prog(t, 0.6, 3.4))
    pts = [(cx, cy)] + [(cx + math.sin(2 * math.pi * u * i / 40) * r * 0.8, cy - math.cos(2 * math.pi * u * i / 40) * r * 0.8)
                        for i in range(41)]
    if u > 0.01:
        p.poly(pts, GOLD)
    place(cv, text_sprite(f"{int(60 * u)} min", 70, color=WHITE), cx, cy + r + 70)
    return punch(cv, t)


def s6_feuchte(t):
    cv, p = room(t, DARK)
    p.rrect((-10, 1680, 1090, 1930), 0, "#2a3558")
    for i, (lab, x) in enumerate((("Atmen", 220), ("Duschen", 540), ("Kochen", 860))):
        k = ease_out_back(prog(t, 0.3 + i * 0.6, 0.6 + i * 0.6))
        if k <= 0:
            continue
        y = 1000
        p.circle(x, y, 110 * k, "#2a3a6a")
        if i == 0:
            p.circle(x, y, 40 * k, "#f6c9a8")
            for j in range(3):
                p.circle(x + 60 * k + j * 22, y - 20 - j * 18, 10 * k, "#cfe8ff")
        elif i == 1:
            p.rrect((x - 40 * k, y - 50 * k, x + 40 * k, y - 30 * k), 6, "#c9ced8")
            for j in range(6):
                p.line([(x - 30 * k + j * 12 * k, y - 25 * k), (x - 34 * k + j * 12 * k, y + 50 * k)], "#7fb8ff", 4)
        else:
            p.rrect((x - 60 * k, y - 10 * k, x + 60 * k, y + 50 * k), 10, "#c9ced8")
            for j in range(3):
                pts = [(x - 30 * k + j * 30 * k + 8 * math.sin(v * 6 + t * 4), y - 20 * k - v * 80 * k)
                       for v in [q / 6 for q in range(7)]]
                p.line(pts, "#cfe8ff", 5)
        place(cv, text_sprite(lab, 40, weight="bold", stroke=0, color=WHITE), x, y + 150)
    n = int(lerp(0, 10, ease_out(prog(t, 1.6, 3.4))))
    for j in range(n):
        x = 160 + j * 78
        p.rrect((x, 1400, x + 52, 1560), 14, "#7fb8ff")
        p.rrect((x + 14, 1380, x + 38, 1404), 6, "#4f8fe0")
    if n:
        place(cv, text_sprite("*viele Liter Wasser*", 64, hl=BLUE), 540, 1300)
    return punch(cv, t)


def s7_besser(t):
    cv, p = room(t)
    open_k = ease_in_out(prog(t, 1.0, 1.8))
    window(p, cv, t, "open" if open_k > 0 else "closed", open_k)
    knob = lerp(120, 0, ease_in_out(prog(t, 0.2, 0.9)))
    radiator(p, cv, t, hot=1 - prog(t, 0.2, 0.9), knob_angle=knob)
    for i in range(6):
        u = (t * 0.9 + i / 6) % 1.0
        if open_k > 0.5:
            y = WY - 200 + i * 70
            p.arrow(WX + 260, y, WX + 260 - 420 * u, y, BLUE, 8, 22)
    cx, cy = 880, 760
    p.circle(cx, cy, 90, WHITE, INK, 6)
    u = ease_in_out(prog(t, 1.8, 3.6))
    pts = [(cx, cy)] + [(cx + math.sin(2 * math.pi * u * i / 40) * 72, cy - math.cos(2 * math.pi * u * i / 40) * 72)
                        for i in range(41)]
    if u > 0.01:
        p.poly(pts, GREEN)
    pill(cv, "5 Minuten", cx, cy + 140, GREEN, scale=ease_out_back(prog(t, 1.8, 2.1)), fg=WHITE, size=44)
    pill(cv, "Heizung runter", 300, 1440, WHITE, scale=ease_out_back(prog(t, 0.3, 0.6)), size=40)
    return punch(cv, t)


def s8_mehrmals(t):
    cv, p = room(t)
    for i in range(4):
        k = ease_out_back(prog(t, 0.2 + i * 0.35, 0.45 + i * 0.35))
        x = 180 + i * 240
        y = 1100
        if k <= 0:
            continue
        p.circle(x, y, 90 * k, WHITE, INK, 6)
        a = i * 1.4
        p.line([(x, y), (x + 50 * k * math.sin(a), y - 50 * k * math.cos(a))], INK, 6)
        check(p, x + 70 * k, y - 70 * k, 34, k)
    place(cv, text_sprite("*3–4× am Tag*", 110, hl=GREEN), 540, 1400, ease_out_back(prog(t, 1.4, 1.8)))
    return punch(cv, t)


def s9_durchzug(t):
    cv, p = room(t)
    x0, y0, x1, y1 = 140, 820, 940, 1560
    p.rrect((x0, y0, x1, y1), 10, "#f7f1e6", "#6a5a4a", 18)
    p.rrect((x0 - 12, 1020, x0 + 12, 1260), 4, "#7fb8ff")
    p.rrect((x1 - 12, 1020, x1 + 12, 1260), 4, "#7fb8ff")
    for i in range(7):
        u = (t * 0.9 + i / 7) % 1.0
        y = 1060 + (i % 4) * 50 + 30 * math.sin(u * 6 + i)
        p.arrow(x0 - 60 + (x1 - x0 + 120) * u, y, x0 - 60 + (x1 - x0 + 120) * u + 70, y, BLUE, 8, 22)
    place(cv, text_sprite("*Durchzug!*", 110, hl=BLUE), 540, 1680 - 40, ease_out_back(prog(t, 0.6, 1.0)))
    return punch(cv, t)


def s10_vorteile(t):
    cv, p = room(t)
    items = (("Wände bleiben warm", HEAT), ("frische Luft", BLUE), ("Heizkosten sparen", GREEN))
    for i, (lab, col) in enumerate(items):
        k = ease_out_back(prog(t, 0.2 + i * 0.7, 0.5 + i * 0.7))
        y = 900 + i * 230
        check(p, 200, y, 60, k)
        if k > 0:
            pill(cv, lab, 600, y, col, scale=k, fg=WHITE, size=56)
    return punch(cv, t)


def s11_ende(t):
    cv, p = room(t)
    window(p, cv, t, "tilt", 1.0)
    radiator(p, cv, t, hot=1.0)
    k = ease_out_back(prog(t, 0.2, 0.5))
    bx, by = 540, 1080
    pulse = 1 + 0.06 * math.sin(t * 8)
    p.poly([(bx - 110 * k * pulse, by - 150 * k * pulse), (bx + 110 * k * pulse, by - 150 * k * pulse),
            (bx + 110 * k * pulse, by + 150 * k * pulse), (bx, by + 70 * k * pulse),
            (bx - 110 * k * pulse, by + 150 * k * pulse)], GOLD)
    pill(cv, "Speichern nicht vergessen!", 540, 1330, WHITE, scale=k, size=50)
    return punch(cv, t)


SCENES = [
    (2.4, s1_hook, [(0.0, "Du lüftest im Winter falsch!")]),
    (3.6, s2_gekippt, [(0.1, "Fast jeder macht diesen Fehler: das Fenster den ganzen Tag gekippt.")]),
    (4.8, s3_schimmel, [(0.1, "Dabei kühlt die Wand ums Fenster aus – dort sammelt sich Feuchtigkeit, und es kann schimmeln.")]),
    (2.4, s4_waerme, [(0.1, "Und deine Heizwärme fliegt raus.")]),
    (3.8, s5_langsam, [(0.1, "Frische Luft kommt kaum rein: Gekippt dauert ein kompletter Luftwechsel bis zu einer Stunde.")]),
    (4.6, s6_feuchte, [(0.1, "Und den brauchst du: Ein Haushalt gibt am Tag viele Liter Wasser an die Luft ab – durch Atmen, Duschen und Kochen.")]),
    (4.0, s7_besser, [(0.1, "So geht's besser: Heizung runterdrehen, Fenster ganz auf – fünf Minuten.")]),
    (2.6, s8_mehrmals, [(0.1, "Das Ganze drei- bis viermal am Tag.")]),
    (2.8, s9_durchzug, [(0.1, "Noch schneller: zwei Fenster gegenüber öffnen – Durchzug!")]),
    (3.4, s10_vorteile, [(0.1, "Die Wände bleiben warm, die Luft ist frisch, und du sparst Heizkosten.")]),
    (2.6, s11_ende, [(0.1, "Speicher dir das! Und folge für mehr.")]),
]


def _sfx():
    out, acc = [], 0.0
    for i, (d, _, _) in enumerate(SCENES):
        if i:
            out.append((acc, "whoosh", 0.35))
        acc += d
    starts = [sum(d for d, _, _ in SCENES[:i]) for i in range(len(SCENES))]
    out += [(starts[0] + 0.33, "stamp", 0.7),
            (starts[2] + 2.8, "wrong", 0.4),
            (starts[6] + 1.8, "pop", 0.5),
            (starts[7] + 1.4, "ding", 0.45),
            (starts[9] + 0.2, "pop", 0.45), (starts[9] + 0.9, "pop", 0.45), (starts[9] + 1.6, "ding", 0.45),
            (starts[10] + 0.2, "pop", 0.5)]
    return out


VIDEO = Video(SCENES, sfx=_sfx())
VIDEO.overlay = word_captions(VIDEO, y=520)

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=0.9)
