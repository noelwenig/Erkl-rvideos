"""Reihe „Du machst das falsch!“ – Folge 3: Du kühlst Getränke falsch.  (9:16, ~33 s)

Rendern:   python3 videos/27_getraenke_kuehlen.py
Vorschau:  python3 videos/27_getraenke_kuehlen.py --stills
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

BG = ((0, "#101a3a"), (0.6, "#1a2a58"), (1, "#22346a"))
WARM = ((0, "#3a1a10"), (0.6, "#5a2a14"), (1, "#7a3a18"))
PARTY = ((0, "#0a0a24"), (0.6, "#1a1240"), (1, "#2a1a5a"))
RED = "#ff3b3b"
GREEN = "#2ecc71"
GOLD = "#FFD23F"
ORANGE = "#ff8a3d"
BLUE = "#4fa3ff"
ICE = "#dff3ff"
WATER = "#5fb0f0"
WHITE = "#ffffff"
INK = "#14213d"
BOTTLE = "#1f6b3a"

rng = random.Random(27)
SPARK = [(rng.uniform(0, 1080), rng.uniform(600, 1300), rng.choice([GOLD, "#ff6bd6", "#5fe0ff", "#7ee081"]),
          rng.uniform(0, 1)) for _ in range(5)]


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
    if k <= 0:
        return
    p.circle(x, y, r * k, col)
    p.line([(x - r * 0.45, y), (x - r * 0.1, y + r * 0.35), (x + r * 0.5, y - r * 0.35)], WHITE, r * 0.2 * k)


def bottle(p, cv, x, y, s=1.0, cold=0.0, tilt=0.0, frost=0.0):
    """Sektflasche, Boden bei (x, y)."""
    col = mix(BOTTLE, "#2f8a6a", cold * 0.3)
    w = 70 * s
    p.rrect((x - w, y - 330 * s, x + w, y), 30 * s, col)
    p.poly([(x - w, y - 300 * s), (x - 24 * s, y - 430 * s), (x + 24 * s, y - 430 * s), (x + w, y - 300 * s)], col)
    p.rrect((x - 24 * s, y - 560 * s, x + 24 * s, y - 420 * s), 10 * s, col)
    p.rrect((x - 30 * s, y - 590 * s, x + 30 * s, y - 470 * s), 10 * s, GOLD)
    p.rrect((x - w + 10 * s, y - 230 * s, x + w - 10 * s, y - 110 * s), 10 * s, "#f3ead8")
    p.rrect((x - w + 24 * s, y - 200 * s, x + w - 24 * s, y - 180 * s), 4 * s, "#c9a46a")
    p.rrect((x - 40 * s, y - 320 * s, x - 22 * s, y - 40 * s), 9 * s, mix(col, WHITE, 0.25))
    if frost > 0:
        for i in range(14):
            fx = x - w + (i * 37 % 140) * s
            fy = y - 40 * s - (i * 53 % 280) * s
            p.circle(fx, fy, 5 * s * frost, ICE)


def heat(p, x, y, t, k=1.0, col=ORANGE, bg="#3a1a10"):
    for i in range(4):
        u = (t * 0.9 + i / 4) % 1.0
        xx = x - 90 + i * 60
        pts = [(xx + 12 * math.sin(v * 8 + t * 4), y - u * 160 - v * 80) for v in [j / 8 for j in range(9)]]
        p.line(pts, mix(bg, col, (1 - u) * k), 6)


def bowl(p, x, y, w, water=0.0, ice=12, salt=0.0, t=0.0, water_col=WATER):
    p.d.pieslice([(x - w) * S, (y - w * 0.8) * S, (x + w) * S, (y + w * 0.8) * S], 0, 180, fill=(220, 228, 240, 255))
    if water > 0:
        lvl = y + w * 0.8 * (1 - water * 0.9)
        pts = [(x + w * math.cos(a), y + w * 0.8 * math.sin(a)) for a in [math.pi * i / 30 for i in range(31)]]
        pts = [(px, max(py, lvl)) for px, py in pts]
        p.poly(pts, water_col)
    r = random.Random(4)
    for i in range(ice):
        ix = x + r.uniform(-w * 0.75, w * 0.75)
        iy = y + r.uniform(20, w * 0.55) - 10 * math.sin(t * 2 + i) * water
        p.rrect((ix - 34, iy - 34, ix + 34, iy + 34), 12, ICE, "#b9dcf5", 4)
    if salt > 0:
        for i in range(int(60 * salt)):
            sx = x + r.uniform(-w * 0.7, w * 0.7)
            sy = y + r.uniform(0, w * 0.5)
            p.rrect((sx - 4, sy - 4, sx + 4, sy + 4), 1, WHITE)
    p.rrect((x - w - 10, y - 14, x + w + 10, y + 6), 10, "#c9d2e3")


def thermo(p, cv, x, y, val, vmin=-15, vmax=25, h=420):
    p.rrect((x - 30, y - h, x + 30, y), 30, WHITE)
    p.circle(x, y + 20, 52, WHITE)
    u = (val - vmin) / (vmax - vmin)
    col = BLUE if val < 5 else (ORANGE if val > 15 else GOLD)
    p.rrect((x - 16, y - 20 - (h - 40) * u, x + 16, y), 16, col)
    p.circle(x, y + 20, 38, col)
    z = y - 20 - (h - 40) * (0 - vmin) / (vmax - vmin)
    p.line([(x - 50, z), (x + 50, z)], RED, 4)
    v = int(round(val))
    place(cv, text_sprite(f"{v if v else 0} °C", 54, color=WHITE), x, y - h - 50)


# ------------------------------------------------------------ Szenen
def s1_hook(t):
    cv = canvas(WARM)
    p = Pen(cv)
    bottle(p, cv, 540, 1620, 1.25)
    heat(p, 540, 840, t, 1.0)
    slam = 0.45
    if t > slam - 0.12:
        k = prog(t, slam - 0.12, slam)
        stamp(cv, 540, 1200, lerp(2.4, 1.0, ease_in_out(k)), min(1, 2 * k))
    shake = 16 * (1 - prog(t, slam, slam + 0.6)) if t > slam else 0
    return punch(cv, t, 0.5, 1.12, shake)


def s2_gefrierfach(t):
    cv = canvas(BG)
    p = Pen(cv)
    x0, y0, x1, y1 = 140, 760, 940, 1660
    p.rrect((x0, y0, x1, y1), 30, "#e8ecf4")
    p.rrect((x0 + 30, y0 + 30, x1 - 30, y1 - 30), 20, "#c9d6e6")
    for i in range(10):
        u = (t * 0.15 + i / 10) % 1.0
        p.circle(x0 + 60 + i * 80, lerp(y0 + 60, y1 - 60, u), 8, "#ffffff")
    bottle(p, cv, 380, 1600, 1.0, cold=prog(t, 0, 4))
    cx, cy = 760, 1050
    p.circle(cx, cy, 110, WHITE, INK, 6)
    a = t * 8
    p.line([(cx, cy), (cx + 70 * math.sin(a), cy - 70 * math.cos(a))], INK, 6)
    p.line([(cx, cy), (cx + 45 * math.sin(a / 12), cy - 45 * math.cos(a / 12))], INK, 8)
    pill(cv, "dauert ewig …", cx, cy + 170, WHITE, scale=ease_out_back(prog(t, 1.2, 1.5)), size=40)
    pill(cv, "Fehler 1", 180, 700, RED, scale=ease_out_back(prog(t, 0.1, 0.4)), fg=WHITE, size=46)
    return punch(cv, t)


SHARDS = [(rng.uniform(-1, 1), rng.uniform(-1, 0.3), rng.uniform(10, 26)) for _ in range(26)]


def s3_platzen(t):
    cv = canvas(BG)
    p = Pen(cv)
    boom = 1.4
    if t < boom:
        bottle(p, cv, 540, 1620, 1.2, cold=1.0, frost=prog(t, 0, boom))
        for i in range(5):
            if t > 0.3 + i * 0.2:
                y = 1500 - i * 70
                p.line([(470 + i * 10, y), (520 + i * 12, y - 40), (560, y - 20)], WHITE, 5)
    else:
        u = ease_out(prog(t, boom, boom + 0.8))
        for dx, dy, r in SHARDS:
            x, y = 540 + dx * 520 * u, 1300 + dy * 600 * u + 300 * u * u
            p.poly([(x, y - r), (x + r, y), (x, y + r * 0.6)], mix(BOTTLE, ICE, 0.5))
        place(cv, text_sprite("KNALL!", 150, color=WHITE), 540, 1150, ease_out_back(prog(t, boom, boom + 0.25)),
              1 - prog(t, boom + 1.4, boom + 1.9))
    shake = 22 * (1 - prog(t, boom, boom + 0.7)) if t > boom else 0
    return punch(cv, t, shake=shake)


def s4_nur_eis(t):
    cv = canvas(BG)
    p = Pen(cv)
    bowl(p, 540, 1400, 380, water=0.0, ice=10, t=t)
    bottle(p, cv, 540, 1560, 1.0)
    for i, (x, y) in enumerate(((470, 1480), (620, 1500), (500, 1540))):
        k = ease_out_back(prog(t, 1.0 + i * 0.3, 1.3 + i * 0.3))
        if k > 0:
            place(cv, glow(40, RED, 0.8), x, y)
            p.circle(x, y, 12 * k, RED)
    pill(cv, "nur ein paar Kontaktstellen", 540, 1780, WHITE, scale=ease_out_back(prog(t, 1.8, 2.15)), size=40)
    pill(cv, "Fehler 2", 180, 700, RED, scale=ease_out_back(prog(t, 0.1, 0.4)), fg=WHITE, size=46)
    return punch(cv, t)


def s5_rezept(t):
    cv = canvas(BG)
    p = Pen(cv)
    water = ease_in_out(prog(t, 0.6, 1.6))
    salt = ease_out(prog(t, 1.8, 2.6))
    bowl(p, 540, 1400, 380, water=water, ice=10, salt=salt, t=t)
    # Kanne + Salzstreuer
    if 0.4 < t < 1.8:
        p.rrect((700, 900, 860, 1080), 30, "#c9d6e6")
        p.line([(700, 960), (630, 1010)], "#c9d6e6", 30)
        for i in range(6):
            u = (t * 3 + i / 6) % 1.0
            p.circle(lerp(630, 600, u), lerp(1010, 1300, u), 10, WATER)
    if t > 1.6:
        sx, sy = 420 + 10 * math.sin(t * 20), 1000
        p.rrect((sx - 50, sy - 70, sx + 50, sy + 80), 20, WHITE)
        p.rrect((sx - 46, sy - 110, sx + 46, sy - 66), 16, "#b9c7d6")
        for i in range(10):
            u = (t * 2 + i / 10) % 1.0
            p.rrect((sx - 20 + i * 4, sy + 80 + u * 220, sx - 14 + i * 4, sy + 86 + u * 220), 1, WHITE)
    for i, (lab, x) in enumerate((("Eis", 260), ("Wasser", 540), ("Salz", 820))):
        k = ease_out_back(prog(t, 0.1 + i * 0.6, 0.4 + i * 0.6))
        pill(cv, lab, x, 780, [ICE, WATER, WHITE][i], scale=k, size=50)
    return punch(cv, t)


def s6_minus(t):
    cv = canvas(BG)
    p = Pen(cv)
    bowl(p, 420, 1450, 320, water=1.0, ice=8, salt=1.0, t=t, water_col="#3f8fd6")
    val = lerp(0, -10, ease_in_out(prog(t, 0.6, 3.0)))
    thermo(p, cv, 860, 1500, val)
    if val < -5:
        pill(cv, "kälter als 0 °C!", 540, 800, BLUE, scale=ease_out_back(prog(t, 2.4, 2.75)), fg=WHITE, size=54)
    return punch(cv, t)


def s7_schnell(t):
    cv = canvas(BG)
    p = Pen(cv)
    cold = ease_in_out(prog(t, 0.8, 3.6))
    bowl(p, 540, 1460, 380, water=1.0, ice=8, salt=0.6, t=t, water_col="#3f8fd6")
    bottle(p, cv, 540, 1600, 1.0, cold=cold, frost=cold)
    for i in range(8):
        a = 2 * math.pi * i / 8 + t
        r0 = 220
        p.arrow(540 + r0 * 1.3 * math.cos(a), 1360 + r0 * 0.35 * math.sin(a), 540 + 120 * math.cos(a),
                1360 + 100 * math.sin(a) * 0.35, BLUE, 6, 18)
    tx = int(lerp(20, 6, cold))
    place(cv, text_sprite(f"*{tx} °C*", 110, hl=BLUE if tx < 10 else ORANGE), 540, 800)
    pill(cv, "Wasser leitet Wärme viel besser als Luft", 540, 940, WHITE, scale=ease_out_back(prog(t, 0.3, 0.6)),
         size=36)
    return punch(cv, t)


def s8_silvester(t):
    cv = canvas(PARTY)
    p = Pen(cv)
    for x, y, col, ph in SPARK:
        u = (t * 0.7 + ph) % 1.0
        for k in range(14):
            a = 2 * math.pi * k / 14
            r = 160 * ease_out(u)
            p.circle(x + r * math.cos(a), y + r * math.sin(a) + 40 * u * u, 7 * (1 - u), col)
    bowl(p, 540, 1500, 340, water=1.0, ice=8, salt=0.5, t=t, water_col="#3f8fd6")
    rot = math.sin(t * 6) * 0.15
    bottle(p, cv, 540 + 30 * rot, 1640, 1.0, cold=1.0, frost=1.0)
    p.d.arc([(400) * S, (1100) * S, (680) * S, (1180) * S], 200, 340, fill=(255, 210, 63, 255), width=int(10 * S))
    p.poly([(410, 1130), (440, 1100), (448, 1150)], GOLD)
    place(cv, text_sprite("*Silvester!*", 110, hl=GOLD), 540, 800, ease_out_back(prog(t, 1.4, 1.8)))
    return punch(cv, t)


def s9_ende(t):
    cv = canvas(BG)
    p = Pen(cv)
    bowl(p, 540, 1560, 320, water=1.0, ice=8, salt=0.5, t=t, water_col="#3f8fd6")
    bottle(p, cv, 540, 1700, 0.9, cold=1.0, frost=1.0)
    k = ease_out_back(prog(t, 0.2, 0.5))
    bx, by = 860, 820
    s = k * (1 + 0.06 * math.sin(t * 8))
    p.poly([(bx - 80 * s, by - 110 * s), (bx + 80 * s, by - 110 * s), (bx + 80 * s, by + 110 * s), (bx, by + 50 * s),
            (bx - 80 * s, by + 110 * s)], GOLD)
    pill(cv, "Speichern nicht vergessen!", 380, 820, WHITE, scale=k, size=40)
    return punch(cv, t)


SCENES = [
    (2.0, s1_hook, [(0.0, "Du kühlst Getränke falsch!")]),
    (4.2, s2_gefrierfach, [(0.1, "Fehler eins: ab ins Gefrierfach. Das dauert ewig – denn Luft nimmt Wärme nur langsam auf.")]),
    (3.6, s3_platzen, [(0.1, "Und vergisst du die Flasche, kann sie platzen. Gefrierendes Wasser dehnt sich aus.")]),
    (3.6, s4_nur_eis, [(0.1, "Fehler zwei: nur Eiswürfel. Die berühren die Flasche bloß an ein paar Stellen.")]),
    (3.0, s5_rezept, [(0.1, "So geht's besser: Eis, Wasser – und eine Handvoll Salz.")]),
    (3.8, s6_minus, [(0.1, "Das Salz bringt das Eis zum Schmelzen. Dabei wird das Wasser sogar kälter als null Grad.")]),
    (4.2, s7_schnell, [(0.1, "Und weil Wasser Wärme viel besser aufnimmt als Luft, ist dein Getränk in wenigen Minuten eiskalt.")]),
    (3.0, s8_silvester, [(0.1, "Tipp: Flasche ab und zu drehen. Perfekt für Silvester!")]),
    (2.4, s9_ende, [(0.1, "Speicher dir das! Und folge für mehr.")]),
]


def _sfx():
    starts = [sum(d for d, _, _ in SCENES[:i]) for i in range(len(SCENES))]
    out = [(s, "whoosh", 0.35) for s in starts[1:]]
    out += [(starts[0] + 0.33, "stamp", 0.7),
            (starts[2] + 1.4, "stamp", 0.8),
            (starts[3] + 1.0, "wrong", 0.35),
            (starts[4] + 0.1, "pop", 0.45), (starts[4] + 0.7, "pop", 0.45), (starts[4] + 1.3, "pop", 0.45),
            (starts[5] + 2.4, "ding", 0.45),
            (starts[7] + 1.4, "ding", 0.45),
            (starts[8] + 0.2, "pop", 0.5)]
    return out


VIDEO = Video(SCENES, sfx=_sfx())
VIDEO.overlay = word_captions(VIDEO, y=520)

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=0.9)
