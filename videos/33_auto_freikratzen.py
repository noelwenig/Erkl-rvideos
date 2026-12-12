"""Reihe „Du machst das falsch!“: Du kratzt dein Auto falsch frei.  (9:16, ~36 s)

Rendern:   python3 videos/33_auto_freikratzen.py
Vorschau:  python3 videos/33_auto_freikratzen.py --stills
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

NIGHT = ((0, "#0a1330"), (0.6, "#14244a"), (1, "#1e3460"))
MORNING = ((0, "#1a2a5a"), (0.6, "#3a4f8a"), (1, "#f0a070"))
RED = "#ff3b3b"
GREEN = "#2ecc71"
GOLD = "#FFD23F"
ORANGE = "#ff8a3d"
BLUE = "#4fa3ff"
ICE = "#dbeeff"
WHITE = "#ffffff"
INK = "#14213d"
CAR = "#d8404a"
GLASS = "#1d2f52"

rng = random.Random(33)
CRYST = [(rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(6, 16), rng.uniform(0, 3)) for _ in range(60)]
SNOW = [(rng.uniform(0, 1080), rng.uniform(0, 1), rng.uniform(3, 7)) for _ in range(40)]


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


def snow(p, t):
    for x, ph, r in SNOW:
        y = ((t * 0.08 + ph) % 1.0) * 1920
        p.circle(x + 20 * math.sin(t + ph * 9), y, r, "#ffffff99")


def coin(cv, p, x, y, k, text="€"):
    if k <= 0.02:
        return
    p.circle(x, y, 90 * k, "#c99a1a")
    p.circle(x, y - 6 * k, 86 * k, GOLD)
    place(cv, text_sprite(text, int(100), color="#8a6a10", stroke=0), x, y - 6 * k, k)


def windshield(cx, cy, s):
    return [(cx - 290 * s, cy - 250 * s), (cx + 290 * s, cy - 250 * s), (cx + 380 * s, cy), (cx - 380 * s, cy)]


def car(cv, p, cx, cy, s=1.0, frost=1.0, holes=(), smoke=0.0, t=0.0, cover=0.0, shake=0.0):
    """Auto von vorne. (cx, cy) = Unterkante der Windschutzscheibe.
    holes: Liste von Ellipsen (x0, y0, x1, y1) bzw. Rechtecken ('r', …), die frei sind."""
    dx = shake * math.sin(t * 50)
    cx += dx
    # Dach + Säulen
    p.poly([(cx - 320 * s, cy - 270 * s), (cx + 320 * s, cy - 270 * s), (cx + 430 * s, cy + 10 * s),
            (cx - 430 * s, cy + 10 * s)], CAR)
    # Karosserie
    p.rrect((cx - 470 * s, cy - 10 * s, cx + 470 * s, cy + 330 * s), 70 * s, CAR)
    p.rrect((cx - 470 * s, cy + 200 * s, cx + 470 * s, cy + 330 * s), 50 * s, mix(CAR, "#000000", 0.25))
    # Räder
    for sx in (-1, 1):
        p.rrect((cx + sx * 380 * s - 70 * s, cy + 280 * s, cx + sx * 380 * s + 70 * s, cy + 420 * s), 30 * s, "#1a1a22")
        # Spiegel
        p.rrect((cx + sx * 470 * s - 50 * s, cy - 60 * s, cx + sx * 470 * s + 50 * s, cy), 18 * s, CAR)
        # Scheinwerfer
        p.rrect((cx + sx * 300 * s - 100 * s, cy + 70 * s, cx + sx * 300 * s + 100 * s, cy + 140 * s), 30 * s,
                "#f4f0d0")
    # Kühlergrill + Kennzeichen (ohne echtes Kennzeichen)
    p.rrect((cx - 160 * s, cy + 80 * s, cx + 160 * s, cy + 150 * s), 20 * s, "#2a2a34")
    p.rrect((cx - 150 * s, cy + 210 * s, cx + 150 * s, cy + 280 * s), 10 * s, WHITE, "#22222a", 4 * s)
    # Scheibe (klar)
    W = windshield(cx, cy, s)
    p.poly(W, GLASS)
    p.poly([(cx - 200 * s, cy - 240 * s), (cx - 120 * s, cy - 240 * s), (cx - 300 * s, cy - 10 * s),
            (cx - 380 * s, cy - 10 * s)], "#2d4470")
    # Frost als eigene Ebene
    if frost > 0:
        lay, lp = layer()
        a = int(235 * frost)
        lp.d.polygon([(x * S, y * S) for x, y in W], fill=(219, 238, 255, a))
        for u, v, r, rot in CRYST:
            x = lerp(cx - 330 * s, cx + 330 * s, u)
            y = lerp(cy - 240 * s, cy - 10 * s, v)
            for k in range(3):
                ang = rot + k * math.pi / 3
                lp.d.line([((x - r * math.cos(ang)) * S, (y - r * math.sin(ang)) * S),
                           ((x + r * math.cos(ang)) * S, (y + r * math.sin(ang)) * S)],
                          fill=(255, 255, 255, int(255 * frost)), width=int(3 * S))
        for h in holes:
            if h[0] == "r":
                _, x0, y0, x1, y1 = h
                lp.d.rectangle([x0 * S, y0 * S, x1 * S, y1 * S], fill=(0, 0, 0, 0))
            else:
                x0, y0, x1, y1 = h
                lp.d.ellipse([x0 * S, y0 * S, x1 * S, y1 * S], fill=(0, 0, 0, 0))
        cv.alpha_composite(lay)
    # Abdeckung
    if cover > 0:
        yb = lerp(cy - 260 * s, cy + 20 * s, cover)
        p.poly([(cx - 300 * s, cy - 260 * s), (cx + 300 * s, cy - 260 * s),
                (lerp(cx + 300 * s, cx + 395 * s, cover), yb), (lerp(cx - 300 * s, cx - 395 * s, cover), yb)],
               "#8a96a8")
        p.line([(cx - 300 * s, cy - 260 * s), (cx + 300 * s, cy - 260 * s)], "#6a7688", 8 * s)
    # Abgas
    if smoke > 0:
        for i in range(6):
            u = (t * 0.6 + i / 6) % 1.0
            p.circle(cx + 420 * s + u * 160, cy + 360 * s - u * 240, (20 + 60 * u) * s,
                     mix("#14244a", "#9aa6b8", (1 - u) * smoke))


def kettle(p, x, y, pour=0.0, t=0.0):
    p.rrect((x - 90, y - 120, x + 90, y + 60), 40, "#c9ced8")
    p.rrect((x - 60, y - 150, x + 60, y - 110), 16, "#a9b0bc")
    p.line([(x + 80, y - 90), (x + 140, y - 120), (x + 140, y + 10), (x + 80, y + 20)], "#a9b0bc", 18)
    p.poly([(x - 90, y - 40), (x - 170, y - 90), (x - 160, y - 60), (x - 90, y)], "#c9ced8")
    if pour > 0:
        for i in range(10):
            u = (t * 3 + i / 10) % 1.0
            p.circle(x - 170 - 40 * u, y - 80 + u * 260, 12, "#8fd0ff")
        for i in range(4):
            u = (t * 0.8 + i / 4) % 1.0
            p.line([(x - 230 + i * 30 + 10 * math.sin(t * 4 + i), y + 200 - u * 200 - v * 50)
                    for v in [j / 6 for j in range(7)]], mix("#14244a", WHITE, (1 - u) * 0.8), 6)


# ------------------------------------------------------------ Szenen
CX, CY = 540, 1300


def s1_hook(t):
    cv = canvas(NIGHT)
    p = Pen(cv)
    snow(p, t)
    car(cv, p, CX, CY, 1.0, frost=1.0)
    kx = lerp(1200, 820, ease_out(prog(t, 0.0, 0.4)))
    kettle(p, kx, 900, pour=1.0 if t > 0.35 else 0.0, t=t)
    slam = 0.6
    if t > slam - 0.12:
        k = prog(t, slam - 0.12, slam)
        stamp(cv, 470, 1080, lerp(2.4, 1.0, ease_in_out(k)), min(1, 2 * k))
    shake = 16 * (1 - prog(t, slam, slam + 0.6)) if t > slam else 0
    return punch(cv, t, 0.5, 1.12, shake)


CRACK = [[(540, 1180)] for _ in range(5)]
for i, c in enumerate(CRACK):
    a = -2.6 + i * 1.1
    x, y = c[0]
    for j in range(5):
        a += rng.uniform(-0.5, 0.5)
        x, y = x + 55 * math.cos(a), y + 40 * math.sin(a)
        c.append((x, y))


def s2_riss(t):
    cv = canvas(NIGHT)
    p = Pen(cv)
    car(cv, p, CX, CY, 1.0, frost=1.0 - 0.7 * prog(t, 0.1, 1.0), holes=[(360, 1080, 720, 1280)])
    for i in range(5):
        u = (t * 0.7 + i / 5) % 1.0
        p.line([(400 + i * 70 + 12 * math.sin(t * 4 + i), 1080 - u * 220 - v * 60) for v in [j / 6 for j in range(7)]],
               mix("#14244a", WHITE, (1 - u) * 0.7), 7)
    g = prog(t, 1.2, 2.2)
    if g > 0:
        n = 1 + int(g * 5)
        for c in CRACK:
            p.line(c[:n + 1], WHITE, 5)
        place(cv, text_sprite("KNACK!", 110, color=WHITE), 540, 870, ease_out_back(prog(t, 1.2, 1.45)))
    pill(cv, "Fehler 1", 180, 700, RED, scale=ease_out_back(prog(t, 0.1, 0.4)), fg=WHITE, size=46)
    shake = 12 * (1 - prog(t, 1.2, 1.8)) if t > 1.2 else 0
    return punch(cv, t, shake=shake)


def s3_wiederfrieren(t):
    cv = canvas(NIGHT)
    p = Pen(cv)
    snow(p, t)
    f = lerp(0.2, 1.0, ease_in_out(prog(t, 0.4, 2.0)))
    car(cv, p, CX, CY, 1.0, frost=f)
    place(cv, text_sprite("*−5 °C*", 120, hl=BLUE), 540, 850, ease_out_back(prog(t, 0.2, 0.5)))
    return punch(cv, t)


def s4_motor(t):
    cv = canvas(NIGHT)
    p = Pen(cv)
    snow(p, t)
    car(cv, p, CX, CY, 0.85, frost=1.0 - 0.3 * prog(t, 0, 3), smoke=1.0, t=t, shake=1.5)
    # Uhr
    cx, cy = 860, 830
    p.circle(cx, cy, 80, WHITE, INK, 6)
    a = t * 6
    p.line([(cx, cy), (cx + 55 * math.sin(a), cy - 55 * math.cos(a))], INK, 6)
    p.line([(cx, cy), (cx + 35 * math.sin(a / 12), cy - 35 * math.cos(a / 12))], INK, 8)
    if t > 1.8:
        pill(cv, "verboten!", 540, 1790, RED, scale=ease_out_back(prog(t, 1.8, 2.1)), fg=WHITE, size=56)
        coin(cv, p, 230, 850, ease_out_back(prog(t, 2.2, 2.5)))
    pill(cv, "Fehler 2", 180, 700, RED, scale=ease_out_back(prog(t, 0.1, 0.4)), fg=WHITE, size=46)
    return punch(cv, t)


def s5_guckloch(t):
    cv = canvas(NIGHT)
    p = Pen(cv)
    snow(p, t)
    r = 90 * ease_out(prog(t, 0.3, 1.0))
    holes = [(CX - 180 - r, CY - 140 - r * 0.7, CX - 180 + r, CY - 140 + r * 0.7)] if r > 1 else []
    car(cv, p, CX, CY, 1.0, frost=1.0, holes=holes)
    if t > 1.2:
        place(cv, glow(140, RED, 0.6), CX - 180, CY - 140)
        coin(cv, p, 860, 850, ease_out_back(prog(t, 1.4, 1.7)))
    pill(cv, "Fehler 3", 180, 700, RED, scale=ease_out_back(prog(t, 0.1, 0.4)), fg=WHITE, size=46)
    return punch(cv, t)


def s6_abdeckung(t):
    cv = canvas(MORNING if t > 1.4 else NIGHT)
    p = Pen(cv)
    if t < 1.4:
        cov = ease_out(prog(t, 0.1, 0.9))
        car(cv, p, CX, CY, 1.0, frost=0.0, cover=cov)
        if cov > 0.9:
            snow(p, t)
        place(cv, text_sprite("abends", 80, color=WHITE), 540, 800, ease_out_back(prog(t, 0.0, 0.3)))
    else:
        cov = 1 - ease_in_out(prog(t, 1.5, 2.2))
        car(cv, p, CX, CY, 1.0, frost=0.0, cover=cov)
        place(cv, text_sprite("*morgens*", 80, hl=GOLD), 540, 800, ease_out_back(prog(t, 1.4, 1.7)))
        check(p, 900, 1000, 70, ease_out_back(prog(t, 2.3, 2.65)))
    return punch(cv, t)


def s7_spray(t):
    cv = canvas(MORNING)
    p = Pen(cv)
    sweep = ease_in_out(prog(t, 1.0, 3.0))
    left = CX - 400
    xr = lerp(left, CX + 400, sweep)
    car(cv, p, CX, CY, 1.0, frost=1.0, holes=[("r", left, CY - 280, xr, CY + 20)] if sweep > 0 else [])
    if t < 1.2:
        sx, sy = 820, 900
        p.rrect((sx - 45, sy - 60, sx + 45, sy + 150), 20, "#3a9ad9")
        p.rrect((sx - 30, sy - 100, sx + 30, sy - 56), 10, WHITE)
        for i in range(12):
            u = (t * 2 + i / 12) % 1.0
            p.circle(sx - 40 - u * 260, sy - 80 + u * 200 + 30 * math.sin(i), 8 * (1 - u) + 2, "#bfe6ff")
    else:
        # Kratzer
        y = CY - 140
        p.rrect((xr - 20, y - 130, xr + 20, y + 130), 12, GOLD)
        p.rrect((xr + 10, y - 30, xr + 170, y + 30), 24, "#2a6ad9")
    if sweep >= 1:
        pill(cv, "alle Scheiben frei!", 540, 1790, GREEN, scale=ease_out_back(prog(t, 3.0, 3.3)), fg=WHITE, size=54)
    return punch(cv, t)


def s8_ende(t):
    cv = canvas(NIGHT)
    p = Pen(cv)
    snow(p, t)
    car(cv, p, CX, CY, 1.0, frost=1.0)
    k = ease_out_back(prog(t, 0.2, 0.5))
    if k > 0.02:
        bx, by = 860, 820
        s = k * (1 + 0.06 * math.sin(t * 8))
        p.poly([(bx - 80 * s, by - 110 * s), (bx + 80 * s, by - 110 * s), (bx + 80 * s, by + 110 * s),
                (bx, by + 50 * s), (bx - 80 * s, by + 110 * s)], GOLD)
        pill(cv, "Speichern nicht vergessen!", 380, 820, WHITE, scale=k, size=40)
    return punch(cv, t)


SCENES = [
    (2.2, s1_hook, [(0.0, "Stopp! Du kratzt dein Auto falsch frei!")]),
    (4.0, s2_riss, [(0.1, "Fehler eins: heißes Wasser auf die Scheibe. Der Temperaturschock kann das Glas reißen lassen.")]),
    (2.6, s3_wiederfrieren, [(0.1, "Und das Wasser friert sofort wieder fest.")]),
    (4.2, s4_motor, [(0.1, "Fehler zwei: Motor laufen lassen, bis alles warm ist. Das ist in Deutschland verboten und kann ein Bußgeld kosten.")]),
    (3.2, s5_guckloch, [(0.1, "Fehler drei: nur ein kleines Guckloch freikratzen. Auch das kann teuer werden.")]),
    (3.6, s6_abdeckung, [(0.1, "So geht's besser: Abends eine Abdeckung auf die Scheibe. Morgens einfach abziehen – fertig!")]),
    (4.0, s7_spray, [(0.1, "Oder: Enteiserspray drauf, kurz warten, dann abkratzen. Und zwar alle Scheiben komplett!")]),
    (2.4, s8_ende, [(0.1, "Speicher dir das! Und folge für mehr.")]),
]


def _sfx():
    starts = [sum(d for d, _, _ in SCENES[:i]) for i in range(len(SCENES))]
    out = [(s, "whoosh", 0.35) for s in starts[1:]]
    out += [(starts[0] + 0.48, "stamp", 0.7),
            (starts[1] + 1.2, "stamp", 0.6),
            (starts[2] + 0.2, "pop", 0.4),
            (starts[3] + 1.8, "wrong", 0.4), (starts[3] + 2.2, "pop", 0.45),
            (starts[4] + 1.4, "wrong", 0.4),
            (starts[5] + 2.3, "ding", 0.45),
            (starts[6] + 3.0, "ding", 0.45),
            (starts[7] + 0.2, "pop", 0.5)]
    return out


VIDEO = Video(SCENES, sfx=_sfx())
VIDEO.overlay = word_captions(VIDEO, y=520)

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=1.0)
