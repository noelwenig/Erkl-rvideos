"""Reihe „Du machst das falsch!“ – Folge 2: Du lädst dein Handy falsch.  (9:16, ~35 s)

Rendern:   python3 videos/25_handy_laden.py
Vorschau:  python3 videos/25_handy_laden.py --stills      (Untertitel dann nur geschätzt getimt)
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

BG = ((0, "#0e1a33"), (0.6, "#16264a"), (1, "#1d3060"))
NIGHT = ((0, "#070b1e"), (0.6, "#0f1736"), (1, "#18224a"))
HOT = ((0, "#3a1208"), (0.6, "#5a1e0c"), (1, "#7a2a10"))
RED = "#ff3b3b"
GREEN = "#2ecc71"
GOLD = "#FFD23F"
ORANGE = "#ff8a3d"
BLUE = "#4fa3ff"
WHITE = "#ffffff"
INK = "#14213d"

rng = random.Random(25)
STARS = [(rng.uniform(0, 1080), rng.uniform(0, 1100), rng.uniform(1.5, 3.5), rng.uniform(0, 6.3)) for _ in range(60)]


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


def stamp(cv, x, y, scale, alpha, text="FALSCH!", col=RED):
    img = Image.new("RGBA", (560 * S, 220 * S), (0, 0, 0, 0))
    ip = Pen(img)
    ip.rrect((10, 10, 550, 210), 24, "#fff6eeee", col, 14)
    place(img, text_sprite(text, 130, color=col, stroke=0), 280, 110)
    img = img.rotate(10, expand=True, resample=Image.BILINEAR)
    place(cv, img, x, y, scale, alpha)


def battery_color(lvl):
    if lvl < 0.2:
        return RED
    if lvl < 0.5:
        return GOLD
    return GREEN


def phone(p, cv, x, y, s=1.0, lvl=0.5, plugged=False, face=None, t=0.0):
    w, h = 230 * s, 460 * s
    p.rrect((x - w, y - h, x + w, y + h), 60 * s, "#0b0f1a", "#3a4560", 6 * s)
    p.rrect((x - w + 18 * s, y - h + 18 * s, x + w - 18 * s, y + h - 18 * s), 46 * s, "#16224a")
    p.rrect((x - 50 * s, y - h + 26 * s, x + 50 * s, y - h + 50 * s), 12 * s, "#0b0f1a")
    # großes Akku-Symbol
    bw, bh = 120 * s, 230 * s
    bx, by = x, y + 20 * s
    p.rrect((bx - 34 * s, by - bh - 26 * s, bx + 34 * s, by - bh + 4 * s), 8 * s, WHITE)
    p.rrect((bx - bw, by - bh, bx + bw, by + bh), 26 * s, None, WHITE, 12 * s)
    lv = max(0.0, min(1.0, lvl))
    if lv > 0.01:
        top = by + bh - 20 * s - (2 * bh - 40 * s) * lv
        p.rrect((bx - bw + 20 * s, top, bx + bw - 20 * s, by + bh - 20 * s), 14 * s, battery_color(lv))
    place(cv, text_sprite(f"{int(round(lv * 100))} %", int(64 * s), color=WHITE), bx, by + bh + 70 * s)
    if plugged:
        p.poly([(bx - 20 * s, by - 60 * s), (bx + 30 * s, by - 60 * s), (bx + 4 * s, by), (bx + 34 * s, by),
                (bx - 26 * s, by + 80 * s), (bx - 6 * s, by + 14 * s), (bx - 34 * s, by + 14 * s)], WHITE)
        p.line([(x, y + h), (x, y + h + 220 * s)], "#e8ecf4", 14 * s)
        p.rrect((x - 26 * s, y + h - 4 * s, x + 26 * s, y + h + 40 * s), 8 * s, "#c9ced8")
    if face == "sad":
        p.circle(bx - 40 * s, by - 40 * s, 10 * s, WHITE)
        p.circle(bx + 40 * s, by - 40 * s, 10 * s, WHITE)
        p.d.arc([(bx - 40 * s) * S, (by + 10 * s) * S, (bx + 40 * s) * S, (by + 70 * s) * S], 200, 340,
                fill=(255, 255, 255, 255), width=int(8 * s * S))


def health_bar(p, cv, x, y, w, v, label="Akku-Zustand"):
    p.rrect((x - w / 2, y - 22, x + w / 2, y + 22), 22, "#2a3558")
    p.rrect((x - w / 2, y - 22, x - w / 2 + w * v, y + 22), 22, battery_color(v))
    place(cv, text_sprite(f"{label}: {int(v * 100)} %", 40, weight="bold", stroke=0, color=WHITE), x, y - 60)


# ------------------------------------------------------------ Szenen
def s1_hook(t):
    cv = canvas(BG)
    p = Pen(cv)
    phone(p, cv, 540, 1180, 1.0, lvl=lerp(0.4, 1.0, prog(t, 0, 2.0)), plugged=True)
    slam = 0.45
    if t > slam - 0.12:
        k = prog(t, slam - 0.12, slam)
        stamp(cv, 540, 1100, lerp(2.4, 1.0, ease_in_out(k)), min(1, 2 * k))
    shake = 16 * (1 - prog(t, slam, slam + 0.6)) if t > slam else 0
    return punch(cv, t, 0.5, 1.12, shake)


def s2_leer(t):
    cv = canvas(BG)
    p = Pen(cv)
    lvl = lerp(0.35, 0.0, ease_in_out(prog(t, 0.1, 2.0)))
    phone(p, cv, 540, 1180, 0.95, lvl=lvl, face="sad" if lvl < 0.05 else None)
    if t > 2.4:
        stamp(cv, 540, 1180, ease_out_back(prog(t, 2.4, 2.7)), 1.0, "MYTHOS!", ORANGE)
    pill(cv, "Fehler 1", 180, 700, RED, scale=ease_out_back(prog(t, 0.1, 0.4)), fg=WHITE, size=46)
    return punch(cv, t)


def s3_nacht(t):
    cv = canvas(NIGHT)
    p = Pen(cv)
    for x, y, r, ph in STARS:
        p.circle(x, y, r, mix("#0f1736", WHITE, 0.4 + 0.4 * math.sin(t * 2 + ph)))
    place(cv, glow(120, "#fff4c9", 0.5), 880, 760)
    p.circle(880, 760, 60, "#fff4c9")
    p.circle(905, 745, 52, "#0f1736")
    phone(p, cv, 540, 1180, 0.85, lvl=1.0, plugged=True)
    h = lerp(1.0, 0.8, ease_in_out(prog(t, 1.0, 3.2)))
    health_bar(p, cv, 540, 1760, 700, h)
    pill(cv, "Fehler 2", 180, 700, RED, scale=ease_out_back(prog(t, 0.1, 0.4)), fg=WHITE, size=46)
    return punch(cv, t)


def s4_hitze(t):
    cv = canvas(HOT)
    p = Pen(cv)
    place(cv, glow(220, "#ffd27a", 0.7), 880, 760)
    p.circle(880, 760, 80, "#ffd27a")
    phone(p, cv, 470, 1180, 0.8, lvl=0.7, plugged=True)
    # Kissen
    pk = ease_out_back(prog(t, 0.3, 0.7))
    if pk > 0:
        p.rrect((150, 1050 - 60 * pk, 790, 1350 + 0 * pk), 120, "#e8dcf5")
    for i in range(5):
        u = (t * 0.9 + i / 5) % 1.0
        x = 250 + i * 110
        pts = [(x + 14 * math.sin(v * 8 + t * 4), 1000 - u * 200 - v * 90) for v in [j / 8 for j in range(9)]]
        p.line(pts, mix("#5a1e0c", ORANGE, 1 - u), 7)
    tx, ty = 900, 1250
    p.rrect((tx - 30, ty - 240, tx + 30, ty + 200), 30, WHITE)
    p.circle(tx, ty + 220, 52, WHITE)
    lv = lerp(ty + 160, ty - 200, ease_in_out(prog(t, 0.6, 2.4)))
    p.rrect((tx - 16, lv, tx + 16, ty + 200), 16, RED)
    p.circle(tx, ty + 220, 38, RED)
    pill(cv, "Fehler 3", 180, 700, RED, scale=ease_out_back(prog(t, 0.1, 0.4)), fg=WHITE, size=46)
    return punch(cv, t)


def s5_zone(t):
    cv = canvas(BG)
    p = Pen(cv)
    x0, x1, y = 120, 960, 1180
    p.rrect((x0, y - 60, x1, y + 60), 30, "#2a3558")
    k = ease_out(prog(t, 0.4, 1.4))
    z0, z1 = lerp(x0, x1, 0.2), lerp(x0, x1, 0.8)
    if k > 0:
        place(cv, glow(300, GREEN, 0.3 * k), (z0 + z1) / 2, y)
        p.rrect((z0, y - 60, lerp(z0, z1, k), y + 60), 20, GREEN)
    for v, lab in ((0.2, "20 %"), (0.8, "80 %")):
        x = lerp(x0, x1, v)
        p.line([(x, y - 90), (x, y + 90)], WHITE, 6)
        place(cv, text_sprite(lab, 64, color=WHITE), x, y + 160)
    pill(cv, "So geht's besser", 540, 760, GREEN, scale=ease_out_back(prog(t, 0.1, 0.4)), fg=WHITE, size=54)
    return punch(cv, t)


def s6_einstellung(t):
    cv = canvas(BG)
    p = Pen(cv)
    x0, y0, x1, y1 = 160, 820, 920, 1600
    p.rrect((x0, y0, x1, y1), 50, "#f4f6fb")
    place(cv, text_sprite("Einstellungen › Akku", 40, weight="bold", stroke=0, color=INK), 540, y0 + 70)
    for i, (lab, on) in enumerate((("Schonendes Laden", True), ("Energiesparmodus", False), ("Akku-Anzeige in %", None))):
        y = y0 + 220 + i * 160
        p.line([(x0 + 40, y + 70), (x1 - 40, y + 70)], "#d8dde8", 3, caps=False)
        place(cv, text_sprite(lab, 40, weight="bold", stroke=0, color=INK), x0 + 240, y)
        if on is None:
            continue
        k = ease_in_out(prog(t, 1.0, 1.4)) if on else 0.0
        col = mix("#c9ced8", GREEN, k)
        p.rrect((x1 - 200, y - 36, x1 - 60, y + 36), 36, col)
        p.circle(lerp(x1 - 164, x1 - 96, k), y, 30, WHITE)
        if on and k > 0.5:
            place(cv, glow(100, GREEN, 0.4), x1 - 130, y)
    pill(cv, "z. B. „Optimiertes Laden“ / „Akku schützen“", 540, 1700, WHITE,
         scale=ease_out_back(prog(t, 1.6, 1.95)), size=36)
    return punch(cv, t)


def s7_huelle(t):
    cv = canvas(BG)
    p = Pen(cv)
    off = ease_in_out(prog(t, 0.5, 1.4))
    phone(p, cv, 540, 1180, 0.8, lvl=0.6, plugged=True)
    cx = 540 + 600 * off
    p.rrect((cx - 210, 1180 - 400, cx + 210, 1180 + 400), 70, None, "#ff6b8a", 34)
    if off < 0.5:
        for i in range(4):
            u = (t * 0.9 + i / 4) % 1.0
            x = 420 + i * 80
            pts = [(x + 12 * math.sin(v * 8 + t * 4), 740 - u * 120 - v * 70) for v in [j / 8 for j in range(9)]]
            p.line(pts, mix("#16264a", ORANGE, 1 - u), 6)
    else:
        for i in range(3):
            u = (t * 0.6 + i / 3) % 1.0
            p.circle(420 + i * 120, 760 - 120 * u, 14, mix("#16264a", BLUE, 1 - u))
        check(p, 820, 760, 60, ease_out_back(prog(t, 1.6, 1.9)))
    return punch(cv, t)


def s8_ende(t):
    cv = canvas(BG)
    p = Pen(cv)
    phone(p, cv, 540, 1240, 0.75, lvl=0.8, plugged=True)
    k = ease_out_back(prog(t, 0.2, 0.5))
    bx, by = 860, 760
    pulse = 1 + 0.06 * math.sin(t * 8)
    s = k * pulse
    p.poly([(bx - 80 * s, by - 110 * s), (bx + 80 * s, by - 110 * s), (bx + 80 * s, by + 110 * s), (bx, by + 50 * s),
            (bx - 80 * s, by + 110 * s)], GOLD)
    pill(cv, "Speichern nicht vergessen!", 540, 1780, WHITE, scale=k, size=46)
    return punch(cv, t)


SCENES = [
    (2.2, s1_hook, [(0.0, "Du lädst dein Handy falsch!")]),
    (4.4, s2_leer, [(0.1, "Fehler eins: Du wartest, bis der Akku leer ist. Ein alter Mythos – heutigen Akkus schadet das sogar.")]),
    (3.8, s3_nacht, [(0.1, "Fehler zwei: jede Nacht auf hundert Prozent. Ein voller Akku altert schneller.")]),
    (3.8, s4_hitze, [(0.1, "Fehler drei: Hitze. Laden unterm Kissen oder in der Sonne setzt dem Akku richtig zu.")]),
    (3.4, s5_zone, [(0.1, "So geht's besser: Halte den Akku am besten zwischen zwanzig und achtzig Prozent.")]),
    (3.8, s6_einstellung, [(0.1, "Schalte das schonende Laden in den Einstellungen ein – dann stoppt dein Handy rechtzeitig.")]),
    (2.8, s7_huelle, [(0.1, "Und wird es beim Laden heiß: Hülle runter.")]),
    (2.4, s8_ende, [(0.1, "Speicher dir das! Und folge für mehr.")]),
]


def _sfx():
    starts = [sum(d for d, _, _ in SCENES[:i]) for i in range(len(SCENES))]
    out = [(s, "whoosh", 0.35) for s in starts[1:]]
    out += [(starts[0] + 0.33, "stamp", 0.7),
            (starts[1] + 2.4, "wrong", 0.4),
            (starts[2] + 2.0, "wrong", 0.3),
            (starts[4] + 1.4, "ding", 0.45),
            (starts[5] + 1.1, "pop", 0.5),
            (starts[6] + 1.6, "ding", 0.45),
            (starts[7] + 0.2, "pop", 0.5)]
    return out


VIDEO = Video(SCENES, sfx=_sfx())
VIDEO.overlay = word_captions(VIDEO, y=520)

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=0.9)
