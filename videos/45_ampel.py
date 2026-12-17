"""Warum eigentlich? – Folge 45: Warum ist bei der Ampel Rot immer oben?  (9:16, ~28 s)

Rendern:   python3 videos/45_ampel.py
Vorschau:  python3 videos/45_ampel.py --stills
"""
import math
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from PIL import Image  # noqa: E402

from ev import tts  # noqa: E402
from ev.engine import (S, Pen, Video, canvas, cli, ease_in_out, ease_out,  # noqa: E402
                       ease_out_back, glow, lerp, mix, place, prog, text_sprite)
from ev.shorts import word_captions  # noqa: E402

tts.TEMPO = 1.12
tts.VOICE_SETTINGS = {"stability": 0.3, "similarity_boost": 0.8, "style": 0.5, "use_speaker_boost": True}

BG = ((0, "#0e1a2b"), (0.55, "#14253a"), (1, "#1b3049"))
RED = "#ff3b3b"
AMBER = "#ffb020"
GRN = "#2ee86a"
GREEN = "#2ecc71"
GOLD = "#FFD23F"
WHITE = "#ffffff"
INK = "#14213d"
LAMP = {"r": RED, "y": AMBER, "g": GRN}
CBL = {"r": "#b5a23e", "y": "#e3cf52", "g": "#c4b56e"}  # so etwa bei Rot-Grün-Schwäche

# Rot-Grün-Schwäche (Deuteranopie, vereinfachte Näherung)
CB = np.array([[0.625, 0.375, 0.0], [0.70, 0.30, 0.0], [0.0, 0.30, 0.70]])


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


def colorblind(img, amount):
    if amount <= 0.01:
        return img
    a = np.asarray(img).astype(np.float32)
    rgb = a[..., :3]
    sim = rgb @ CB.T
    a[..., :3] = rgb + (sim - rgb) * amount
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def ampel(cv, x, y, s=1.0, lit="r", rot=0.0, pole=True, cb=0.0):
    """Ampel, (x, y) = Mitte des Gehäuses."""
    W, H = 260, 640
    img = Image.new("RGBA", (int(W * s * S), int(H * s * S)), (0, 0, 0, 0))
    ip = Pen(img)
    ip.rrect((20 * s, 10 * s, 240 * s, 630 * s), 50 * s, "#22262e", "#3a404c", 6 * s)
    for i, k in enumerate("ryg"):
        cy = (120 + i * 200) * s
        on = k in lit
        ip.circle(130 * s, cy, 78 * s, "#14161b")
        ip.circle(130 * s, cy, 66 * s, mix(LAMP[k], CBL[k], cb) if on else "#3a3e48")
        if on:
            ip.circle(108 * s, cy - 22 * s, 16 * s, "#ffffff88")
    if rot:
        img = img.rotate(rot, expand=True, resample=Image.BICUBIC)
    if pole:
        Pen(cv).rrect((x - 18 * s, y + 300 * s, x + 18 * s, 1960), 10 * s, "#5a6270")
    for i, k in enumerate("ryg"):
        if k in lit:
            dy = (-200 + i * 200) * s * math.cos(math.radians(rot))
            place(cv, glow(150 * s, mix(LAMP[k], CBL[k], cb), 0.45), x, y + dy)
    place(cv, img, x, y)


def man(p, x, y, col, s=1.0):
    p.circle(x, y - 70 * s, 26 * s, col)
    p.rrect((x - 30 * s, y - 38 * s, x + 30 * s, y + 50 * s), 24 * s, col)


# ------------------------------------------------------------ Szenen
def hook_frame(t):
    cv = canvas(BG)
    rot = 180 * ease_in_out(prog(t, 1.5, 2.1))
    ampel(cv, 540, 1180, 1.35, "r", rot)
    return cv


def s1_hook(t):
    cv = hook_frame(t)
    if t > 2.1:
        place(cv, text_sprite("?", 260, color=GOLD), 860, 1000, ease_out_back(prog(t, 2.1, 2.4)))
    return punch(cv, t, 0.4, 1.12, 14 * (1 - prog(t, 1.5, 2.3)) if t > 1.5 else 0)


def s2_blind(t):
    cv = canvas(BG)
    u = ease_in_out(prog(t, 1.0, 2.2))
    ampel(cv, 290, 1150, 1.05, "r", cb=u)
    ampel(cv, 790, 1150, 1.05, "g", cb=u)
    pill(cv, "mit Rot-Grün-Schwäche" if u > 0.5 else "normal", 540, 1750, GOLD if u > 0.5 else WHITE,
         scale=ease_out_back(prog(t, 0.2, 0.5)), size=50)
    return punch(cv, t)


def s3_zahl(t):
    cv = canvas(BG)
    p = Pen(cv)
    if t > 1.0:
        place(cv, glow(120, GOLD, 0.45), 640, 1200)
    for i in range(12):
        x = 240 + (i % 4) * 200
        y = 950 + (i // 4) * 260
        k = ease_out_back(prog(t, 0.1 + i * 0.05, 0.4 + i * 0.05))
        if k > 0.02:
            man(p, x, y, GOLD if (i == 6 and t > 1.0) else "#4a5a78", k)
    place(cv, text_sprite("*1 von 12*", 120, hl=GOLD), 540, 760, ease_out_back(prog(t, 1.0, 1.3)))
    pill(cv, "Männern", 540, 1720, WHITE, scale=ease_out_back(prog(t, 1.2, 1.5)), size=50)
    return punch(cv, t)


def s4_frage(t):
    cv = canvas(BG)
    ampel(cv, 290, 1150, 1.05, "r", cb=1)
    ampel(cv, 790, 1150, 1.05, "g", cb=1)
    place(cv, text_sprite("=", 200, color=WHITE), 540, 1100, ease_out_back(prog(t, 0.4, 0.7)))
    if t > 1.8:
        place(cv, text_sprite("*Fahren oder Stopp?*", 80, hl=GOLD), 540, 1750, ease_out_back(prog(t, 1.8, 2.1)))
    return punch(cv, t)


def s5_position(t):
    cv = canvas(BG)
    ampel(cv, 340, 1150, 1.2, "r" if t < 2.0 else "g", cb=1)
    p = Pen(cv)
    k1 = ease_out_back(prog(t, 0.5, 0.8))
    k2 = ease_out_back(prog(t, 1.4, 1.7))
    if k1 > 0.02:
        p.arrow(800, 910, 520, 910, WHITE, 12, 40)
        pill(cv, "oben = STOPP", 800, 830, RED, scale=k1, size=44, fg=WHITE)
    if k2 > 0.02:
        p.arrow(800, 1390, 520, 1390, WHITE, 12, 40)
        pill(cv, "unten = FAHREN", 800, 1470, GREEN, scale=k2, size=44, fg=WHITE)
    if t > 2.6:
        pill(cv, "egal, welche Farbe", 540, 1780, GOLD, scale=ease_out_back(prog(t, 2.6, 2.9)), size=50)
    return punch(cv, t)


def s6_lkw(t):
    cv = canvas(BG)
    p = Pen(cv)
    p.rrect((-20, 1620, 1100, 1960), 0, "#2e3138")
    for x in range(0, 1100, 160):
        p.rrect((x, 1770, x + 80, 1786), 4, "#d8dbe2")
    ampel(cv, 560, 1120, 0.9, "r")
    # Lkw von hinten
    tx = lerp(-300, 540, ease_out(prog(t, 0.1, 0.9)))
    p.rrect((tx - 260, 1080, tx + 260, 1640), 24, "#e8eef6", "#9aa4b4", 6)
    p.rrect((tx - 240, 1100, tx + 240, 1560), 14, "#cfd6e2")
    p.line([(tx, 1100), (tx, 1560)], "#9aa4b4", 6)
    p.rrect((tx - 250, 1580, tx - 190, 1615), 8, RED)
    p.rrect((tx + 190, 1580, tx + 250, 1615), 8, RED)
    for wx in (-180, 180):
        p.rrect((tx + wx - 50, 1600, tx + wx + 50, 1680), 20, "#1a1a20")
    if t > 1.2:
        check(p, 760, 920, 55, ease_out_back(prog(t, 1.2, 1.5)))
        pill(cv, "oben sieht man's am besten", 540, 1830, GOLD, scale=ease_out_back(prog(t, 1.3, 1.6)), size=46)
    return punch(cv, t)


def s7_ende(t):
    if t > 2.3:
        return hook_frame(0.0)
    cv = canvas(BG)
    ampel(cv, 540, 1180, 1.35, "r")
    pill(cv, "Hättest du's gewusst?", 540, 1780, GOLD, scale=ease_out_back(prog(t, 0.2, 0.5)), size=56)
    return punch(cv, t)


SCENES = [
    (3.0, s1_hook, [(0.0, "Bei jeder Ampel ist Rot oben. Immer. Warum eigentlich?")]),
    (3.6, s2_blind, [(0.1, "Stell dir vor, du kannst Rot und Grün kaum unterscheiden.")]),
    (2.8, s3_zahl, [(0.1, "Das geht fast jedem zwölften Mann so.")]),
    (3.6, s4_frage, [(0.1, "Für sie sehen beide Lampen fast gleich aus. Woran erkennen sie, ob sie fahren dürfen?")]),
    (3.8, s5_position, [(0.1, "An der Position! Oben heißt Stopp, unten heißt Fahren – egal, welche Farbe.")]),
    (3.2, s6_lkw, [(0.1, "Und ganz oben sieht man Rot am besten – sogar über einen Lkw hinweg.")]),
    (2.6, s7_ende, [(0.1, "Hättest du's gewusst? Folge für mehr!")]),
]


def _sfx():
    st = [sum(d for d, _, _ in SCENES[:i]) for i in range(len(SCENES))]
    out = [(s, "whoosh", 0.3) for s in st[1:]]
    out += [(st[0] + 1.5, "whoosh", 0.5), (st[0] + 2.1, "pop", 0.5),
            (st[2] + 1.0, "ding", 0.5),
            (st[4] + 0.5, "pop", 0.4), (st[4] + 1.4, "pop", 0.4),
            (st[5] + 1.2, "ding", 0.5)]
    return out


VIDEO = Video(SCENES, sfx=_sfx())
VIDEO.overlay = word_captions(VIDEO, y=520)

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=2.5)
