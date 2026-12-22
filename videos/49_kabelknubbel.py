"""Warum eigentlich? – Folge 49: Warum haben manche Kabel so einen dicken Knubbel?  (9:16, ~26 s)

Rendern:   python3 videos/49_kabelknubbel.py
Vorschau:  python3 videos/49_kabelknubbel.py --stills
"""
import math
import os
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

BG = ((0, "#140f24"), (0.55, "#1c1636"), (1, "#241c46"))
RED = "#ff3b3b"
GREEN = "#2ecc71"
GOLD = "#FFD23F"
WHITE = "#ffffff"
INK = "#14213d"
CABLE = "#2b2f3a"
FERRIT = "#4a4f5c"
CY = 1200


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


def cable(cv, y=CY, open_=0.0, s=1.0, bx=600):
    """Kabel mit Ferrit-Knubbel. open_ = Knubbel durchsichtig (Röntgenblick)."""
    p = Pen(cv)
    p.line([(-40, y), (1120, y)], CABLE, 34 * s)
    p.line([(-40, y - 8 * s), (1120, y - 8 * s)], "#3c4150", 6 * s)
    # Stecker rechts
    p.rrect((880, y - 55 * s, 1000, y + 55 * s), 22 * s, "#e8eef6")
    p.rrect((1000, y - 30 * s, 1100, y + 30 * s), 8 * s, "#b8c0cc")
    w, h = 300 * s, 170 * s
    if open_ < 1:
        lay, lp = layer()
        a = int(255 * (1 - open_ * 0.8))
        lp.rrect((bx - w / 2, y - h / 2, bx + w / 2, y + h / 2), h / 2, (40, 44, 54, a))
        lp.rrect((bx - w / 2 + 20, y - h / 2 + 14, bx + w / 2 - 20, y - h / 2 + 34), 10, (90, 96, 110, a))
        cv.alpha_composite(lay)
    if open_ > 0:
        p.rrect((bx - w / 2 + 30, y - h / 2 + 10, bx + w / 2 - 30, y + h / 2 - 10), 50 * s, None,
                mix(FERRIT, GOLD, 0.25 * open_), int(26 * s * open_) + 1)
        p.line([(bx - w / 2, y), (bx + w / 2, y)], "#c87a3a", 14 * s)
        p.rrect((bx - w / 2, y - h / 2, bx + w / 2, y + h / 2), h / 2, None, "#8a90a0", 6)


def hook_frame(t):
    cv = canvas(BG)
    cable(cv, s=1.7, bx=470)
    return cv


def s1_hook(t):
    cv = hook_frame(t)
    p = Pen(cv)
    k = ease_out_back(prog(t, 0.2, 0.5))
    if k > 0.02:
        p.circle(470, CY, 320 * k, None, GOLD, 14)
        p.line([(470 + 226 * k, CY + 226 * k), (470 + 360 * k, CY + 360 * k)], GOLD, 32)
    if t > 1.9:
        place(cv, text_sprite("?", 240, color=GOLD), 860, 860, ease_out_back(prog(t, 1.9, 2.2)))
    if 0.9 < t < 1.9:
        cross(p, 820, 860, 55)
        place(cv, text_sprite("Griff?", 64, color=WHITE), 820, 960)
    return punch(cv, t, 0.4, 1.15, 0)


def s2_ferrit(t):
    cv = canvas(BG)
    o = ease_in_out(prog(t, 0.3, 1.2))
    cable(cv, open_=o, s=1.4, bx=540)
    if t > 1.3:
        place(cv, glow(200, GOLD, 0.3), 540, CY)
        pill(cv, "Ferrit-Ring", 540, 1460, GOLD, scale=ease_out_back(prog(t, 1.3, 1.6)), size=56)
        pill(cv, "magnetisches Material", 540, 1580, WHITE, scale=ease_out_back(prog(t, 1.8, 2.1)), size=44)
    return punch(cv, t)


def squiggle(p, x0, y0, x1, y1, t, col, amp=18, freq=0.12, width=7):
    n = int(math.dist((x0, y0), (x1, y1)) / 8) + 2
    pts = []
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L, dx / L
    for i in range(n):
        u = i / (n - 1)
        off = amp * math.sin(u * L * freq + t * 18)
        pts.append((x0 + dx * u + nx * off, y0 + dy * u + ny * off))
    p.line(pts, col, width)


def s3_antenne(t):
    cv = canvas(BG)
    p = Pen(cv)
    p.line([(-40, CY), (1120, CY)], CABLE, 34)
    # Störungen fliegen rein
    for i in range(4):
        u = (t * 0.8 + i / 4) % 1.0
        x = 160 + i * 240
        y0 = lerp(760, CY - 40, u)
        squiggle(p, x, y0 - 160, x, y0, t + i, RED, 26, 0.16, 9)
    # und strahlen raus
    k = ease_out(prog(t, 1.6, 2.6))
    if k > 0:
        for j in range(3):
            r = 120 + j * 110 + 40 * ((t * 2) % 1)
            p.d.arc([(540 - r) * S, (CY + 60 - r) * S, (540 + r) * S, (CY + 60 + r) * S], 20, 160,
                    fill=(255, 59, 59, int(200 * k)), width=int(8 * S))
    pill(cv, "Kabel = Antenne", 540, 1700, RED, scale=ease_out_back(prog(t, 0.4, 0.7)), size=52, fg=WHITE)
    return punch(cv, t)


def s4_bremse(t):
    cv = canvas(BG)
    p = Pen(cv)
    cable(cv, open_=1.0, s=1.4, bx=540)
    # Strom (große ruhige Welle) kommt durch
    ph = t * 3
    pts = [(x, CY - 220 + 50 * math.sin(x / 90 - ph)) for x in range(20, 1060, 10)]
    p.line(pts, GREEN, 10)
    # Störung (schnell, zackig) wird am Ring gebremst
    end = 400
    pts2 = []
    for x in range(20, 1060, 6):
        a = 40 if x < end else 40 * math.exp(-(x - end) / 60)
        pts2.append((x, CY + 240 + a * math.sin(x / 9 + t * 25)))
    p.line(pts2, RED, 6)
    for i in range(5):
        u = (t * 1.2 + i / 5) % 1
        p.circle(470 + i * 30, CY + 150 - u * 120, 8 * (1 - u), "#ff9f3d")
    pill(cv, "Strom: kommt durch", 540, 820, GREEN, scale=ease_out_back(prog(t, 0.4, 0.7)), size=46, fg=WHITE)
    if t > 1.6:
        pill(cv, "Störung: gebremst", 540, 1660, RED, scale=ease_out_back(prog(t, 1.6, 1.9)), size=46, fg=WHITE)
        check(p, 900, 1660, 45, ease_out_back(prog(t, 1.9, 2.2)))
    return punch(cv, t)


def radio(p, x, y):
    p.rrect((x - 300, y - 200, x + 300, y + 200), 40, "#c86a3a")
    p.circle(x - 120, y, 130, "#3a2a20")
    for r in (100, 70, 40):
        p.circle(x - 120, y, r, None, "#5a4030", 6)
    p.rrect((x + 40, y - 120, x + 250, y - 40), 12, "#f4efe2")
    p.line([(x + 140, y - 120), (x + 140, y - 40)], RED, 5)
    p.circle(x + 100, y + 80, 34, "#3a2a20")
    p.circle(x + 200, y + 80, 34, "#3a2a20")
    p.line([(x + 200, y - 200), (x + 300, y - 380)], "#9aa0ad", 8)


def s5_radio(t):
    cv = canvas(BG)
    p = Pen(cv)
    radio(p, 540, 1250)
    if t < 1.6:
        sh = 6 * math.sin(t * 50)
        for i in range(3):
            squiggle(p, 150 + sh, 960 + i * 70, 420 + sh, 960 + i * 70, t + i, RED, 22, 0.2, 9)
        place(cv, text_sprite("*KRRSSCH!*", 100, hl=RED), 540, 820, ease_out_back(prog(t, 0.2, 0.5)))
    else:
        for i in range(3):
            u = (t * 0.6 + i / 3) % 1
            x, y = 220 + i * 70, 1000 - u * 180
            p.circle(x, y, 18, GOLD)
            p.line([(x + 16, y), (x + 16, y - 60)], GOLD, 6)
        check(p, 880, 860, 60, ease_out_back(prog(t, 1.6, 1.9)))
    return punch(cv, t, shake=6 if t < 1.6 else 0)


def s6_ende(t):
    if t > 2.3:
        return hook_frame(0.0)
    cv = canvas(BG)
    cable(cv, s=1.7, bx=470)
    pill(cv, "Hättest du's gewusst?", 540, 860, GOLD, scale=ease_out_back(prog(t, 0.2, 0.5)), size=58)
    return punch(cv, t)


SCENES = [
    (3.0, s1_hook, [(0.0, "Siehst du diesen Knubbel am Kabel? Ein Griff ist das nicht. Warum eigentlich?")]),
    (3.4, s2_ferrit, [(0.1, "Darin steckt ein Ring aus Ferrit – einem besonderen magnetischen Material.")]),
    (3.8, s3_antenne, [(0.1, "Kabel wirken wie kleine Antennen: Sie fangen Störungen ein – und senden selbst welche aus.")]),
    (3.6, s4_bremse, [(0.1, "Der Ferrit-Ring bremst diese schnellen Störsignale aus. Der Strom kommt trotzdem durch.")]),
    (3.0, s5_radio, [(0.1, "Sonst könnte es zum Beispiel im Radio rauschen oder knacken.")]),
    (2.6, s6_ende, [(0.1, "Hättest du's gewusst? Folge für mehr!")]),
]


def _sfx():
    st = [sum(d for d, _, _ in SCENES[:i]) for i in range(len(SCENES))]
    out = [(s, "whoosh", 0.3) for s in st[1:]]
    out += [(st[0] + 0.2, "pop", 0.5), (st[0] + 0.9, "wrong", 0.4), (st[0] + 1.9, "pop", 0.5),
            (st[1] + 1.3, "ding", 0.5),
            (st[2] + 0.4, "zap", 0.3),
            (st[3] + 1.9, "ding", 0.5),
            (st[4] + 0.2, "zap", 0.4), (st[4] + 1.6, "ding", 0.5)]
    return out


VIDEO = Video(SCENES, sfx=_sfx())
VIDEO.overlay = word_captions(VIDEO, y=520)

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=2.4)
