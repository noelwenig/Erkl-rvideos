"""Warum eigentlich? – Folge 51: Warum klingt deine Stimme auf Aufnahmen so komisch?  (9:16, ~23 s)

Rendern:   python3 videos/51_stimme.py
Vorschau:  python3 videos/51_stimme.py --stills
"""
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from PIL import Image  # noqa: E402

from ev import tts  # noqa: E402
from ev.engine import (S, Pen, rgba, Video, canvas, cli, ease_in_out, ease_out,  # noqa: E402
                       ease_out_back, glow, layer, lerp, mix, place, prog, text_sprite)
from ev.shorts import word_captions  # noqa: E402

tts.TEMPO = 1.12
tts.VOICE_SETTINGS = {"stability": 0.3, "similarity_boost": 0.8, "style": 0.5, "use_speaker_boost": True}

BG = ((0, "#1f0f14"), (0.55, "#2c1520"), (1, "#3a1a2a"))
RED = "#ff3b3b"
GREEN = "#2ecc71"
GOLD = "#FFD23F"
WHITE = "#ffffff"
INK = "#14213d"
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


SKIN = "#f2c3a0"
SKIN2 = "#d99a78"
HAIR = "#3b2418"
BLUE = "#5ec8ff"
ORANGE = "#ff9f3d"
HX, HY = 430, 1220


def squiggle(p, x0, y0, x1, y1, t, col, amp=18, freq=0.12, width=7):
    n = int(math.dist((x0, y0), (x1, y1)) / 8) + 2
    pts = []
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L, dx / L
    for i in range(n):
        u = i / (n - 1)
        off = amp * math.sin(u * L * freq - t * 18)
        pts.append((x0 + dx * u + nx * off, y0 + dy * u + ny * off))
    p.line(pts, col, width)


def head(cv, x=HX, y=HY, talk=0.0, cringe=False, xray=0.0):
    p = Pen(cv)
    p.rrect((x - 90, y + 170, x + 70, y + 420), 40, SKIN2)
    p.circle(x, y - 40, 220, SKIN)
    p.poly([(x - 150, y + 60), (x + 200, y + 40), (x + 215, y + 140), (x + 175, y + 225),
            (x + 40, y + 262), (x - 110, y + 200)], SKIN)
    p.poly([(x + 200, y - 30), (x + 268, y + 60), (x + 205, y + 72)], SKIN)
    p.d.pieslice([(x - 232) * S, (y - 272) * S, (x + 232) * S, (y + 192) * S], 170, 330, fill=rgba(HAIR))
    if xray > 0:
        lay, lp = layer()
        a = int(150 * xray)
        lp.circle(x, y - 40, 190, (255, 255, 255, int(a * 0.35)))
        lp.d.arc([(x - 190) * S, (y - 230) * S, (x + 190) * S, (y + 150) * S], 150, 400,
                 fill=(255, 255, 255, a), width=int(14 * S))
        lp.poly([(x - 60, y + 120), (x + 170, y + 110), (x + 150, y + 200), (x + 30, y + 225), (x - 60, y + 170)],
                None, (255, 255, 255, a), 12)
        cv.alpha_composite(lay)
    p.ellipse((x - 25, y - 15, x + 40, y + 90), SKIN2)
    p.ellipse((x - 8, y + 10, x + 22, y + 62), "#b8775a")
    if cringe:
        p.line([(x + 120, y - 50), (x + 155, y - 32), (x + 120, y - 14)], INK, 9)
        p.line([(x + 105, y - 85), (x + 160, y - 70)], INK, 8)
    else:
        p.circle(x + 140, y - 30, 15, INK)
        p.line([(x + 110, y - 78), (x + 165, y - 72)], INK, 8)
    o = 8 + 26 * talk
    p.ellipse((x + 168, y + 128 - o / 2, x + 214, y + 128 + o / 2), "#7a2a2a")


EAR = (HX + 7, HY + 36)
MOUTH = (HX + 225, HY + 128)


def bez(pts, u):
    while len(pts) > 1:
        pts = [(lerp(a[0], b[0], u), lerp(a[1], b[1], u)) for a, b in zip(pts, pts[1:])]
    return pts[0]


AIR = [MOUTH, (HX + 520, HY + 140), (HX + 460, HY - 520), (HX - 420, HY - 480), (HX - 320, HY + 60), EAR]


def air_path(cv, t, k=1.0, col=BLUE):
    p = Pen(cv)
    n = 40
    for i in range(int(n * k)):
        u = i / n
        x, y = bez(AIR, u)
        ph = (u * 6 - t * 2.5) % 1
        r = 7 + 9 * (ph < 0.25)
        p.circle(x, y, r, col)


def bone_path(cv, t, k=1.0, amp=14, freq=0.16, width=10):
    p = Pen(cv)
    x1 = lerp(MOUTH[0] - 20, EAR[0] + 20, k)
    y1 = lerp(MOUTH[1], EAR[1] + 10, k)
    squiggle(p, MOUTH[0] - 20, MOUTH[1], x1, y1, t, ORANGE, amp, freq, width)


def phone(cv, x, y, s, t, bars=1.0, col=BLUE, play=True):
    p = Pen(cv)
    w, h = 240 * s, 460 * s
    p.rrect((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 40 * s, "#1b1e28", "#9aa0ad", 6)
    p.rrect((x - w / 2 + 16 * s, y - h / 2 + 30 * s, x + w / 2 - 16 * s, y + h / 2 - 30 * s), 24 * s, "#0e1018")
    for i in range(11):
        bx = x - 95 * s + i * 19 * s
        hh = (20 + 60 * abs(math.sin(i * 1.7 + t * 7))) * s * bars
        p.rrect((bx - 6 * s, y - hh, bx + 6 * s, y + hh), 6 * s, col)
    if play:
        p.circle(x, y + 150 * s, 36 * s, RED)
        p.poly([(x - 10 * s, y + 132 * s), (x - 10 * s, y + 168 * s), (x + 18 * s, y + 150 * s)], WHITE)
    p.circle(x, y + h / 2 - 15 * s, 6 * s, "#5a5f6c")


def hook_frame(t):
    cv = canvas(BG)
    head(cv, cringe=True)
    phone(cv, 860, 900, 0.9, t)
    p = Pen(cv)
    for i in range(3):
        squiggle(p, 760 - i * 40, 1010 + i * 40, 700 - i * 40, 1070 + i * 40, t + i, BLUE, 8, 0.4, 6)
    return cv


def s1_hook(t):
    cv = hook_frame(t)
    if t > 0.7:
        place(cv, text_sprite("„Das bin *ICH*?!“", 74, hl=GOLD), 540, 1760, ease_out_back(prog(t, 0.7, 1.0)))
    if t > 2.3:
        place(cv, text_sprite("?", 220, color=GOLD), 160, 900, ease_out_back(prog(t, 2.3, 2.6)))
    return punch(cv, t, 0.4, 1.15, 3 if t < 0.6 else 0)


def s2_wege(t):
    cv = canvas(BG)
    talk = 0.5 + 0.5 * math.sin(t * 14)
    head(cv, talk=talk, xray=ease_out(prog(t, 1.4, 1.9)))
    air_path(cv, t, ease_out(prog(t, 0.2, 1.2)))
    if t > 1.6:
        bone_path(cv, t, ease_out(prog(t, 1.6, 2.2)))
    pill(cv, "Luft", 820, 700, BLUE, scale=ease_out_back(prog(t, 0.7, 1.0)), size=54)
    if t > 2.0:
        pill(cv, "Knochen", 760, 1680, ORANGE, scale=ease_out_back(prog(t, 2.0, 2.3)), size=54)
    return punch(cv, t)


def s3_tief(t):
    cv = canvas(BG)
    talk = 0.5 + 0.5 * math.sin(t * 14)
    head(cv, talk=talk, xray=1.0)
    air_path(cv, t, 1.0, mix(BLUE, BG[1][1], 0.55))
    bone_path(cv, t * 0.6, 1.0, amp=22, freq=0.07, width=16)
    p = Pen(cv)
    # tiefe, breite Welle unten
    pts = [(x, 1760 + 60 * math.sin(x / 70 - t * 4)) for x in range(80, 1000, 10)]
    p.line(pts, ORANGE, 12)
    if t > 1.2:
        pill(cv, "tiefer & voller", 540, 1600, ORANGE, scale=ease_out_back(prog(t, 1.2, 1.5)), size=56)
    return punch(cv, t)


def s4_handy(t):
    cv = canvas(BG)
    p = Pen(cv)
    phone(cv, 540, 1250, 1.3, t, bars=ease_out(prog(t, 0.6, 1.2)) + 0.05, play=False)
    for i in range(3):
        u = (t * 0.9 + i / 3) % 1
        x = lerp(80, 360, u)
        p.d.arc([(x - 90) * S, (1250 - 140) * S, (x + 90) * S, (1250 + 140) * S], -50, 50,
                fill=rgba(BLUE), width=int(10 * S))
    # Knochen-Welle kommt nicht an
    squiggle(p, 760, 1500, 980, 1500, t, ORANGE, 14, 0.16, 10)
    if t > 1.3:
        cross(p, 870, 1580, 50)
    pill(cv, "nur Luft", 540, 820, BLUE, scale=ease_out_back(prog(t, 0.4, 0.7)), size=56)
    return punch(cv, t)


def s5_echt(t):
    cv = canvas(BG)
    phone(cv, 540, 1200, 1.3, t)
    p = Pen(cv)
    for i, x in enumerate((170, 910)):
        y = 1300
        p.circle(x, y - 120, 60, SKIN)
        p.rrect((x - 80, y - 50, x + 80, y + 150), 60, ["#4a90d9", "#2ecc71"][i])
        p.circle(x + (18 if i == 0 else -18), y - 128, 8, INK)
    if t > 1.0:
        pill(cv, "deine echte Stimme", 540, 1700, GOLD, scale=ease_out_back(prog(t, 1.0, 1.3)), size=56)
        check(p, 540, 800, 70, ease_out_back(prog(t, 1.3, 1.6)))
    return punch(cv, t)


def s6_ende(t):
    if t > 2.3:
        return hook_frame(0.0)
    cv = hook_frame(t)
    pill(cv, "Hättest du's gewusst?", 540, 760, GOLD, scale=ease_out_back(prog(t, 0.2, 0.5)), size=58)
    return punch(cv, t)


SCENES = [
    (3.0, s1_hook, [(0.0, "Du hasst deine Stimme auf Aufnahmen? So klingst du wirklich! Warum eigentlich?")]),
    (3.6, s2_wege, [(0.1, "Wenn du sprichst, hörst du dich doppelt: über die Luft – und durch deine Knochen.")]),
    (3.4, s3_tief, [(0.1, "Die Knochen leiten vor allem tiefe Töne. Darum klingst du für dich voller.")]),
    (3.2, s4_handy, [(0.1, "Das Handy hört nur den Schall aus der Luft – so wie alle anderen dich hören.")]),
    (2.6, s5_echt, [(0.1, "Ungewohnt – aber genau das ist deine echte Stimme.")]),
    (2.6, s6_ende, [(0.1, "Hättest du's gewusst? Folge für mehr!")]),
]


def _sfx():
    st = [sum(d for d, _, _ in SCENES[:i]) for i in range(len(SCENES))]
    out = [(s, "whoosh", 0.3) for s in st[1:]]
    out += [(st[0] + 0.05, "wrong", 0.35), (st[0] + 0.7, "pop", 0.5), (st[0] + 2.3, "pop", 0.5),
            (st[1] + 0.7, "pop", 0.4), (st[1] + 2.0, "pop", 0.4),
            (st[2] + 1.2, "pop", 0.5),
            (st[3] + 1.3, "wrong", 0.4),
            (st[4] + 1.3, "ding", 0.5)]
    return out


VIDEO = Video(SCENES, sfx=_sfx())
VIDEO.overlay = word_captions(VIDEO, y=520)

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=2.4)
