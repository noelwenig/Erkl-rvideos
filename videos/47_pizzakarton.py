"""Warum eigentlich? – Folge 47: Die Pizza ist rund – warum ist der Karton eckig?  (9:16, ~26 s)

Rendern:   python3 videos/47_pizzakarton.py
Vorschau:  python3 videos/47_pizzakarton.py --stills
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
                       ease_out_back, glow, lerp, place, prog, text_sprite)
from ev.shorts import word_captions  # noqa: E402

tts.TEMPO = 1.12
tts.VOICE_SETTINGS = {"stability": 0.3, "similarity_boost": 0.8, "style": 0.5, "use_speaker_boost": True}

BG = ((0, "#2a1410"), (0.55, "#3a1c14"), (1, "#4a2418"))
RED = "#ff3b3b"
GREEN = "#2ecc71"
GOLD = "#FFD23F"
WHITE = "#ffffff"
INK = "#14213d"
CARD = "#c89a62"
CARD2 = "#a87c48"

rng = random.Random(47)
PEP = [(rng.uniform(0, 6.28), rng.uniform(0.15, 0.72)) for _ in range(9)]
BASIL = [(rng.uniform(0, 6.28), rng.uniform(0.2, 0.7), rng.uniform(0, 3)) for _ in range(5)]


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


def cross(p, x, y, r):
    p.circle(x, y, r, RED)
    p.line([(x - r * 0.45, y - r * 0.45), (x + r * 0.45, y + r * 0.45)], WHITE, r * 0.22)
    p.line([(x - r * 0.45, y + r * 0.45), (x + r * 0.45, y - r * 0.45)], WHITE, r * 0.22)


def pizza(p, x, y, r):
    p.circle(x, y, r, "#e0a050")
    p.circle(x, y, r * 0.86, "#d0402a")
    p.circle(x, y, r * 0.8, "#ffd36b")
    for a, d in PEP:
        p.circle(x + math.cos(a) * d * r, y + math.sin(a) * d * r, r * 0.11, "#c0302a")
    for a, d, rot in BASIL:
        cx, cy = x + math.cos(a) * d * r, y + math.sin(a) * d * r
        p.ellipse((cx - r * 0.06, cy - r * 0.035, cx + r * 0.06, cy + r * 0.035), "#3a9a4a")


def box(p, x, y, w):
    p.rrect((x - w / 2, y - w / 2, x + w / 2, y + w / 2), 14, CARD, CARD2, 10)
    p.rrect((x - w / 2 + 26, y - w / 2 + 26, x + w / 2 - 26, y + w / 2 - 26), 8, "#d9ad74")


def corners(p, x, y, w, r, k, t):
    if k <= 0.02:
        return
    a = 0.5 + 0.5 * math.sin(t * 8)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = x + sx * (w / 2 - 26), y + sy * (w / 2 - 26)
            m = (x + sx * r * 0.72, y + sy * r * 0.72)
            p.poly([(cx, cy), (cx - sx * 140 * k, cy), m, (cx, cy - sy * 140 * k)],
                   "#FFD23F" + format(int(120 + 100 * a), "02x"))


def hook_frame(t):
    cv = canvas(BG)
    p = Pen(cv)
    x, y, w = 540, 1230, 820
    box(p, x, y, w)
    f = ease_in_out(prog(t, 0.1, 0.8))
    r = lerp(470, 360, f)
    corners(p, x, y, w, 360, ease_out_back(prog(t, 1.4, 1.8)), t)
    pizza(p, x, lerp(1100, y, f), r)
    return cv, p


def s1_hook(t):
    cv, p = hook_frame(t)
    if t > 1.9:
        place(cv, text_sprite("?", 220, color=GOLD), 540, 760, ease_out_back(prog(t, 1.9, 2.2)))
    return punch(cv, t, 0.4, 1.12, 10 * (1 - prog(t, 0.8, 1.3)) if t > 0.8 else 0)


def s2_falten(t):
    cv = canvas(BG)
    p = Pen(cv)
    x, y, c = 540, 1250, 300
    f = ease_in_out(prog(t, 1.2, 2.6))
    p.rrect((x - c, y - c, x + c, y + c), 6, CARD, CARD2, 8)
    L = 230 * (1 - f)
    col = CARD2 if f > 0.1 else CARD
    if L > 2:
        p.rrect((x - c, y - c - L, x + c, y - c), 6, col, CARD2, 6)
        p.rrect((x - c, y + c, x + c, y + c + L), 6, col, CARD2, 6)
        p.rrect((x - c - L, y - c, x - c, y + c), 6, col, CARD2, 6)
        p.rrect((x + c, y - c, x + c + L, y + c), 6, col, CARD2, 6)
    if f < 0.05:
        for (ax, ay, bx, by) in ((x - c, y - c, x + c, y - c), (x - c, y + c, x + c, y + c),
                                 (x - c, y - c, x - c, y + c), (x + c, y - c, x + c, y + c)):
            n = 12
            for k in range(n):
                if k % 2 == 0:
                    p.line([(lerp(ax, bx, k / n), lerp(ay, by, k / n)), (lerp(ax, bx, (k + 1) / n), lerp(ay, by, (k + 1) / n))],
                           "#6a4a28", 5, caps=False)
    pill(cv, "1 Stück Pappe", 540, 1780, GOLD, scale=ease_out_back(prog(t, 0.3, 0.6)), size=54)
    if f >= 1:
        check(p, 880, 880, 60, ease_out_back(prog(t, 2.6, 2.9)))
    return punch(cv, t)


def s3_rund(t):
    cv = canvas(BG)
    p = Pen(cv)
    x, y, r = 540, 1200, 330
    p.circle(x, y, r, CARD, CARD2, 8)
    n = 14
    for i in range(n):
        k = ease_out_back(prog(t, 0.2 + i * 0.08, 0.45 + i * 0.08))
        if k <= 0.02:
            continue
        a0 = i / n * 2 * math.pi
        a1 = (i + 0.85) / n * 2 * math.pi
        pts = [(x + math.cos(a0 + (a1 - a0) * u) * (r + 30 + 60 * (1 - k)), y + math.sin(a0 + (a1 - a0) * u) * (r + 30 + 60 * (1 - k)))
               for u in [j / 6 for j in range(7)]]
        p.line(pts, "#d9ad74", 34)
    if t > 1.6:
        pill(cv, "viele Teile = teurer", 540, 1780, RED, scale=ease_out_back(prog(t, 1.6, 1.9)), size=52, fg=WHITE)
        place(cv, text_sprite("*€€€*", 110, hl=RED), 540, 1200, ease_out_back(prog(t, 1.8, 2.1)))
    return punch(cv, t)


def flatbox(p, x, y, w, h=58, rot=0.0, round_=False):
    if rot:
        a = math.radians(rot)

        def R(dx, dy):
            return (x + dx * math.cos(a) + dy * math.sin(a), y - dx * math.sin(a) + dy * math.cos(a))
        p.poly([R(-w / 2, -h / 2), R(w / 2, -h / 2), R(w / 2, h / 2), R(-w / 2, h / 2)], CARD, CARD2, 6)
    else:
        p.rrect((x - w / 2, y - h / 2, x + w / 2, y + h / 2), h / 2 if round_ else 6, CARD, CARD2, 6)


def s4_stapel(t):
    cv = canvas(BG)
    p = Pen(cv)
    p.rrect((-20, 1700, 1100, 1960), 0, "#2a1410")
    for i in range(7):
        k = ease_out_back(prog(t, i * 0.1, 0.25 + i * 0.1))
        if k > 0.02:
            flatbox(p, 290, 1670 - i * 60 - 80 * (1 - k), 420)
    wob = ease_in_out(prog(t, 1.6, 2.6))
    for i in range(7):
        k = ease_out_back(prog(t, i * 0.1, 0.25 + i * 0.1))
        if k <= 0.02:
            continue
        dx = (i - 2) * 30 * wob * (1 if i % 2 else -0.5) + 6 * i * math.sin(t * 10) * (1 - wob)
        rot = (i - 2) * 6 * wob if i > 2 else 0
        flatbox(p, 790 + dx, 1670 - i * 60 - 80 * (1 - k) + 26 * wob * max(0, i - 3), 340, rot=rot, round_=True)
    check(p, 290, 1130, 60, ease_out_back(prog(t, 1.4, 1.7)))
    if t > 2.0:
        cross(p, 790, 1050, 60)
    pill(cv, "stapelt sich super", 290, 1790, GREEN, scale=ease_out_back(prog(t, 1.4, 1.7)), size=40, fg=WHITE)
    return punch(cv, t)


def s5_retter(t):
    cv = canvas(BG)
    p = Pen(cv)
    # Seitenansicht: Karton offen, Deckel klappt runter
    bx, by, bw = 540, 1500, 900
    p.rrect((bx - bw / 2, by, bx + bw / 2, by + 60), 8, CARD, CARD2, 6)
    p.rrect((bx - bw / 2 + 30, by - 26, bx + bw / 2 - 30, by + 4), 12, "#ffd36b")
    p.rrect((bx - bw / 2 + 30, by - 10, bx + bw / 2 - 30, by + 6), 6, "#e0a050")
    k = ease_out_back(prog(t, 0.3, 0.7))
    th = 170
    if k > 0.02:
        p.rrect((bx - 90 * k, by - 40 - th * k, bx + 90 * k, by - 20 - th * k), 8, WHITE)
        for dx in (-66, 0, 66):
            p.line([(bx + dx * k, by - 30 - th * k), (bx + dx * k, by - 22)], WHITE, 20 * k)
    close = ease_in_out(prog(t, 1.0, 1.8))
    a = math.radians(lerp(80, 0, close))
    hx, hy = bx - bw / 2, by - 40 - th - 18
    ex, ey = hx + bw * math.cos(a), hy - bw * math.sin(a)
    p.line([(hx, hy), (ex, ey)], CARD, 36)
    p.line([(hx, hy), (ex, ey)], CARD2, 10)
    if close >= 1:
        check(p, 920, 1100, 60, ease_out_back(prog(t, 1.8, 2.1)))
    place(cv, glow(110, GOLD, 0.4 * k), bx, by - 60)
    pill(cv, "Pizza-Retter", 540, 1720, GOLD, scale=ease_out_back(prog(t, 0.5, 0.8)), size=54)
    if t > 2.1:
        pill(cv, "Käse klebt nicht am Deckel", 540, 1840, WHITE, scale=ease_out_back(prog(t, 2.1, 2.4)), size=42)
    return punch(cv, t)


def s6_ende(t):
    if t > 2.3:
        cv, p = hook_frame(0.0)
        return cv
    cv, p = hook_frame(2.0)
    pill(cv, "Hättest du's gewusst?", 540, 760, GOLD, scale=ease_out_back(prog(t, 0.2, 0.5)), size=58)
    return punch(cv, t)


SCENES = [
    (3.0, s1_hook, [(0.0, "Deine Pizza ist rund. Der Karton ist eckig. Warum eigentlich?")]),
    (3.8, s2_falten, [(0.1, "Ein eckiger Karton wird aus einem einzigen flachen Stück Pappe gefaltet.")]),
    (3.6, s3_rund, [(0.1, "Ein runder bräuchte viele gebogene Teile – das ist teurer und langsamer.")]),
    (3.4, s4_stapel, [(0.1, "Außerdem lassen sich eckige Kartons super stapeln, ohne wegzurutschen.")]),
    (3.8, s5_retter, [(0.1, "Und das kleine Plastik-Tischchen in der Mitte? Damit der Käse nicht am Deckel klebt.")]),
    (2.6, s6_ende, [(0.1, "Hättest du's gewusst? Folge für mehr!")]),
]


def _sfx():
    st = [sum(d for d, _, _ in SCENES[:i]) for i in range(len(SCENES))]
    out = [(s, "whoosh", 0.3) for s in st[1:]]
    out += [(st[0] + 0.8, "pop", 0.5), (st[0] + 1.9, "pop", 0.5),
            (st[1] + 2.6, "ding", 0.5),
            (st[2] + 1.8, "wrong", 0.4),
            (st[3] + 1.4, "ding", 0.4),
            (st[4] + 0.3, "pop", 0.4), (st[4] + 1.8, "ding", 0.5)]
    return out


VIDEO = Video(SCENES, sfx=_sfx())
VIDEO.overlay = word_captions(VIDEO, y=520)

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=2.4)
