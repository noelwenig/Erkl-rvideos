"""Reihe „Du machst das falsch!“: Du lagerst dein Brot falsch.  (9:16, ~35 s)

Rendern:   python3 videos/35_brot.py
Vorschau:  python3 videos/35_brot.py --stills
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

BAKERY = ((0, "#2a160a"), (0.6, "#3e2210"), (1, "#523018"))
COLD = ((0, "#0e1e3a"), (0.6, "#16305a"), (1, "#204070"))
RED = "#ff3b3b"
GREEN = "#2ecc71"
GOLD = "#FFD23F"
ORANGE = "#ff8a3d"
BLUE = "#4fa3ff"
WHITE = "#ffffff"
INK = "#14213d"
CRUST = "#b5682a"
CRUST_D = "#8a4a1a"
CRUMB = "#f1d9a8"
MOLD = "#5fae5a"
WOOD = "#c08a52"

rng = random.Random(35)
HOLES = [(rng.uniform(-0.8, 0.8), rng.uniform(-0.7, 0.7), rng.uniform(4, 10)) for _ in range(26)]
MOLDS = [(rng.uniform(-0.8, 0.8), rng.uniform(-0.6, 0.2), rng.uniform(14, 34), rng.uniform(0, 1)) for _ in range(12)]
STARCH = [(rng.uniform(160, 920), rng.uniform(760, 1680), rng.uniform(0, 6.28)) for _ in range(70)]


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


def loaf(p, x, y, s=1.0, stale=0.0, mold=0.0, cut=False):
    """Brotlaib von der Seite; (x, y) = Mitte unten."""
    crust = mix(CRUST, "#9a8a7a", stale * 0.6)
    w, h = 300 * s, 210 * s
    p.ellipse((x - w, y - h * 1.6, x + w, y + h * 0.15), crust)
    p.rrect((x - w, y - h * 0.8, x + w, y), 40 * s, crust)
    for i in range(4):
        sx = x - w * 0.55 + i * w * 0.36
        p.line([(sx - 40 * s, y - h * 1.15), (sx + 40 * s, y - h * 1.35)], mix(CRUMB, crust, 0.35), 16 * s)
    if cut:
        p.ellipse((x + w - 60 * s, y - h * 1.35, x + w + 40 * s, y - 4 * s), mix(CRUMB, "#c8c0b0", stale * 0.6))
    if stale > 0.05:
        for i in range(5):
            cx = x - w * 0.6 + i * w * 0.3
            p.line([(cx, y - h * 0.9), (cx + 20 * s, y - h * 0.6), (cx - 10 * s, y - h * 0.35)],
                   mix(crust, "#3a2a1a", stale), 5 * s)
    if mold > 0:
        for mx, my, r, ph in MOLDS:
            k = prog(mold, ph * 0.5, ph * 0.5 + 0.5)
            if k > 0:
                cx, cy = x + mx * w, y - h * 0.7 + my * h
                p.circle(cx, cy, r * s * k, MOLD)
                p.circle(cx + 4 * s, cy - 4 * s, r * s * k * 0.55, "#8fd08a")


def slice_(p, x, y, s=1.0, rot=0.0, col=CRUMB):
    w, h = 120 * s, 130 * s
    p.rrect((x - w, y - h, x + w, y + h), 50 * s, CRUST)
    p.rrect((x - w + 14 * s, y - h + 14 * s, x + w - 14 * s, y + h - 14 * s), 40 * s, col)
    for hx, hy, r in HOLES[:10]:
        p.circle(x + hx * w * 0.7, y + hy * h * 0.7, r * s, mix(col, CRUST, 0.25))


def fridge(p, x0, y0, x1, y1, t, door=0.0):
    p.rrect((x0, y0, x1, y1), 30, "#e8ecf4")
    p.rrect((x0 + 30, y0 + 30, x1 - 30, y1 - 30), 20, "#c9d6e6")
    p.rrect((x0 + 30, (y0 + y1) / 2 + 120, x1 - 30, (y0 + y1) / 2 + 136), 6, "#e8ecf4")
    for i in range(8):
        u = (t * 0.15 + i / 8) % 1.0
        p.circle(x0 + 70 + i * ((x1 - x0 - 140) / 7), lerp(y0 + 60, y1 - 60, u), 7, WHITE)


def thermo_badge(cv, p, x, y, text, col=BLUE, k=1.0):
    if k <= 0.02:
        return
    p.circle(x, y, 90 * k, col)
    place(cv, text_sprite(text, 60, color=WHITE, stroke=0), x, y, k)


# ------------------------------------------------------------ Szenen
def s1_hook(t):
    cv = canvas(COLD)
    p = Pen(cv)
    fridge(p, 140, 760, 940, 1760, t)
    loaf(p, 540, 1320, 0.95)
    slam = 0.45
    if t > slam - 0.12:
        k = prog(t, slam - 0.12, slam)
        stamp(cv, 540, 1080, lerp(2.4, 1.0, ease_in_out(k)), min(1, 2 * k))
    shake = 16 * (1 - prog(t, slam, slam + 0.6)) if t > slam else 0
    return punch(cv, t, 0.5, 1.12, shake)


def s2_kuehlschrank(t):
    cv = canvas(COLD)
    p = Pen(cv)
    fridge(p, 140, 760, 940, 1760, t)
    st = ease_in_out(prog(t, 1.0, 3.0))
    loaf(p, 540, 1320, 0.95, stale=st)
    thermo_badge(cv, p, 800, 880, "4 °C", BLUE, ease_out_back(prog(t, 0.3, 0.6)))
    if st > 0.6:
        pill(cv, "schneller altbacken!", 540, 1600, RED, scale=ease_out_back(prog(t, 2.2, 2.55)), fg=WHITE, size=52)
    pill(cv, "Fehler 1", 180, 700, RED, scale=ease_out_back(prog(t, 0.1, 0.4)), fg=WHITE, size=46)
    return punch(cv, t)


def s3_staerke(t):
    cv = canvas(COLD)
    p = Pen(cv)
    order = ease_in_out(prog(t, 0.6, 2.4))
    for i, (x, y, a) in enumerate(STARCH):
        gx = 220 + (i % 10) * 72
        gy = 860 + (i // 10) * 110
        xx, yy = lerp(x, gx, order), lerp(y, gy, order)
        aa = lerp(a, 0, order)
        p.line([(xx - 26 * math.cos(aa), yy - 26 * math.sin(aa)), (xx + 26 * math.cos(aa), yy + 26 * math.sin(aa))],
               mix(CRUMB, WHITE, order), 12)
    pill(cv, "Stärke wird hart", 540, 1760, WHITE, scale=ease_out_back(prog(t, 1.6, 1.95)), size=52)
    return punch(cv, t)


def s4_tuete(t):
    cv = canvas(BAKERY)
    p = Pen(cv)
    mold = ease_in_out(prog(t, 1.6, 3.4))
    loaf(p, 540, 1400, 0.95, mold=mold)
    lay, lp = layer()
    lp.d.rounded_rectangle([170 * S, 900 * S, 910 * S, 1460 * S], radius=int(60 * S), fill=(230, 240, 255, 70),
                           outline=(255, 255, 255, 160), width=int(5 * S))
    for i in range(18):
        dx = 220 + (i * 97) % 650
        dy = 940 + (i * 61) % 440
        lp.d.ellipse([(dx - 7) * S, (dy - 10) * S, (dx + 7) * S, (dy + 10) * S], fill=(255, 255, 255, 170))
    cv.alpha_composite(lay)
    p.poly([(500, 900), (580, 900), (620, 820), (460, 820)], "#e6eef8")
    if mold > 0.5:
        pill(cv, "Schimmel!", 540, 1650, MOLD, scale=ease_out_back(prog(t, 2.6, 2.95)), fg=WHITE, size=56)
    pill(cv, "Fehler 2", 180, 700, RED, scale=ease_out_back(prog(t, 0.1, 0.4)), fg=WHITE, size=46)
    return punch(cv, t)


def s5_kasten(t):
    cv = canvas(BAKERY)
    p = Pen(cv)
    loaf(p, 540, 1460, 0.85)
    lid = ease_in_out(prog(t, 0.4, 1.3))
    p.rrect((150, 1240, 930, 1520), 30, "#e9dcc4")
    for i in range(5):
        p.circle(300 + i * 120, 1460, 12, "#b9a888")
    ly = lerp(820, 1100, lid)
    p.rrect((140, ly, 940, ly + 170), 60, "#f3e8d4")
    p.rrect((470, ly + 30, 610, ly + 60), 15, WOOD)
    check(p, 880, 800, 70, ease_out_back(prog(t, 1.4, 1.75)))
    pill(cv, "Brotkasten", 540, 1700, GREEN, scale=ease_out_back(prog(t, 0.2, 0.55)), fg=WHITE, size=56)
    return punch(cv, t)


def s6_anschnitt(t):
    cv = canvas(BAKERY)
    p = Pen(cv)
    p.rrect((120, 1430, 960, 1530), 24, WOOD)
    p.rrect((120, 1430, 960, 1450), 10, "#d9a670")
    rot = ease_in_out(prog(t, 0.4, 1.4))
    # halber Laib von der Seite: Schnittfläche rechts, dreht nach unten
    img = Image.new("RGBA", (700 * S, 700 * S), (0, 0, 0, 0))
    ip = Pen(img)
    ip.ellipse((80, 170, 620, 520), CRUST)
    ip.rrect((80, 330, 620, 470), 40, CRUST)
    ip.d.rectangle([350 * S, 0, 700 * S, 700 * S], fill=(0, 0, 0, 0))
    ip.rrect((326, 176, 354, 466), 10, CRUMB)
    for i in range(3):
        sx = 150 + i * 70
        ip.line([(sx - 30, 230), (sx + 30, 205)], mix(CRUMB, CRUST, 0.35), 14)
    img = img.rotate(-90 * rot, resample=Image.BICUBIC)
    y_rest = 1430 - 5 + 0  # Brett-Oberkante
    cy = lerp(1110, y_rest - 0, rot)
    place(cv, img, lerp(540, 540, rot), cy)
    if rot > 0.95:
        p.arrow(860, 1200, 760, 1380, GOLD, 12, 36)
        pill(cv, "Schnittfläche nach unten", 540, 1700, GOLD, scale=ease_out_back(prog(t, 1.5, 1.85)), size=48)
    return punch(cv, t)


def s7_einfrieren(t):
    cv = canvas(COLD)
    p = Pen(cv)
    if t < 1.7:
        p.rrect((200, 900, 880, 1700), 30, "#e8ecf4")
        p.rrect((230, 930, 850, 1670), 20, "#bcd0e6")
        for i in range(3):
            k = ease_out(prog(t, 0.2 + i * 0.2, 0.6 + i * 0.2))
            slice_(p, 380 + i * 160, lerp(700, 1300, k), 0.7, col=mix(CRUMB, "#dfeeff", k * 0.5))
        thermo_badge(cv, p, 820, 820, "−18°", BLUE, ease_out_back(prog(t, 0.6, 0.9)))
    else:
        u = prog(t, 1.7, 3.4)
        # Toaster
        p.rrect((260, 1250, 820, 1650), 80, "#c9ced8")
        p.rrect((330, 1230, 500, 1290), 20, "#2a2a34")
        p.rrect((580, 1230, 750, 1290), 20, "#2a2a34")
        p.rrect((830, 1380, 870, 1480), 10, "#2a2a34")
        pop = ease_out_back(prog(u, 0.4, 0.6))
        for x in (415, 665):
            slice_(p, x, lerp(1250, 1060, pop), 0.6, col=mix(CRUMB, "#d9a060", pop))
        if pop > 0.2:
            for i in range(3):
                v = (t * 0.8 + i / 3) % 1.0
                p.line([(440 + i * 100 + 10 * math.sin(t * 4 + i), 900 - v * 140 - w * 50) for w in [j / 6 for j in range(7)]],
                       mix("#16305a", WHITE, (1 - v) * 0.7), 6)
            check(p, 900, 1000, 60, ease_out_back(prog(u, 0.6, 0.8)))
    return punch(cv, t)


def s8_ende(t):
    cv = canvas(COLD)
    p = Pen(cv)
    fridge(p, 140, 760, 940, 1760, t)
    loaf(p, 540, 1320, 0.95)
    k = ease_out_back(prog(t, 0.2, 0.5))
    if k > 0.02:
        bx, by = 860, 870
        s = k * (1 + 0.06 * math.sin(t * 8))
        p.poly([(bx - 80 * s, by - 110 * s), (bx + 80 * s, by - 110 * s), (bx + 80 * s, by + 110 * s),
                (bx, by + 50 * s), (bx - 80 * s, by + 110 * s)], GOLD)
        pill(cv, "Speichern nicht vergessen!", 400, 870, WHITE, scale=k, size=40)
    return punch(cv, t)


SCENES = [
    (2.0, s1_hook, [(0.0, "Stopp! Du lagerst dein Brot falsch!")]),
    (4.0, s2_kuehlschrank, [(0.1, "Fehler eins: ab in den Kühlschrank. Klingt frisch – aber dort wird Brot sogar schneller altbacken.")]),
    (3.4, s3_staerke, [(0.1, "Denn bei Kühlschrank-Temperatur wird die Stärke im Brot besonders schnell hart.")]),
    (4.0, s4_tuete, [(0.1, "Fehler zwei: die Plastiktüte. Die Feuchtigkeit kann nicht raus – und Schimmel hat leichtes Spiel.")]),
    (2.6, s5_kasten, [(0.1, "So geht's besser: ab in einen Brotkasten.")]),
    (3.4, s6_anschnitt, [(0.1, "Und die Schnittfläche einfach nach unten aufs Brett – dann trocknet sie nicht aus.")]),
    (3.6, s7_einfrieren, [(0.1, "Für länger: in Scheiben einfrieren. Und direkt aus dem Gefrierfach in den Toaster.")]),
    (2.4, s8_ende, [(0.1, "Speicher dir das! Und folge für mehr.")]),
]


def _sfx():
    starts = [sum(d for d, _, _ in SCENES[:i]) for i in range(len(SCENES))]
    out = [(s, "whoosh", 0.35) for s in starts[1:]]
    out += [(starts[0] + 0.33, "stamp", 0.7),
            (starts[1] + 2.2, "wrong", 0.4),
            (starts[2] + 1.6, "pop", 0.4),
            (starts[3] + 2.6, "wrong", 0.4),
            (starts[4] + 1.4, "ding", 0.45),
            (starts[5] + 1.5, "pop", 0.45),
            (starts[6] + 2.4, "pop", 0.5), (starts[6] + 2.8, "ding", 0.45),
            (starts[7] + 0.2, "pop", 0.5)]
    return out


VIDEO = Video(SCENES, sfx=_sfx())
VIDEO.overlay = word_captions(VIDEO, y=520)

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=0.9)
