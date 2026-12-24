"""Warum eigentlich? – Folge 50: Warum zeigen Uhren in der Werbung immer 10:10?  (9:16, ~25 s)

Rendern:   python3 videos/50_uhr_1010.py
Vorschau:  python3 videos/50_uhr_1010.py --stills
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

BG = ((0, "#0b1f24"), (0.55, "#0f2c33"), (1, "#143a40"))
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


def watch(cv, x, y, r, h, m, mood=0.0, face="#f7f3ea", rim=GOLD, logo=True, strap=1.9):
    """Armbanduhr. h/m = Stunde/Minute (float). mood>0: Lächeln, <0: traurig (Gesicht dazuzeichnen)."""
    p = Pen(cv)
    # Armband
    p.rrect((x - r * 0.55, y - r * strap, x + r * 0.55, y + r * strap), r * 0.2, "#3b2a20")
    p.circle(x, y, r * 1.08, rim)
    p.circle(x, y, r, face)
    for i in range(12):
        a = math.radians(i * 30)
        l = 0.16 if i % 3 == 0 else 0.08
        p.line([(x + math.sin(a) * r * (0.9 - l), y - math.cos(a) * r * (0.9 - l)),
                (x + math.sin(a) * r * 0.9, y - math.cos(a) * r * 0.9)], INK, r * (0.05 if i % 3 == 0 else 0.03))
    if logo:
        place(cv, text_sprite("LOGO", int(r * 0.2), color=INK, stroke=0), x, y - r * 0.45)
    if mood:
        k = abs(mood)
        p.circle(x - r * 0.3, y + r * 0.22, r * 0.06 * k, INK)
        p.circle(x + r * 0.3, y + r * 0.22, r * 0.06 * k, INK)
        yy = y + r * (0.55 if mood > 0 else 0.68)
        st, en = (20, 160) if mood > 0 else (200, 340)
        p.d.arc([(x - r * 0.28) * S, (yy - r * 0.18) * S, (x + r * 0.28) * S, (yy + r * 0.18) * S],
                st, en, fill=rgba(INK), width=int(r * 0.05 * S))
    am = math.radians(m * 6)
    ah = math.radians((h % 12) * 30 + m * 0.5)
    p.line([(x, y), (x + math.sin(ah) * r * 0.5, y - math.cos(ah) * r * 0.5)], INK, r * 0.085)
    p.line([(x, y), (x + math.sin(am) * r * 0.78, y - math.cos(am) * r * 0.78)], INK, r * 0.055)
    p.circle(x, y, r * 0.07, RED)


WATCHES = [(275, 920, 0.0), (805, 920, 0.7), (275, 1480, 1.4), (805, 1480, 2.1)]


def hook_frame(t):
    cv = canvas(BG)
    for x, y, ph in WATCHES:
        bob = 10 * math.sin(t * 3 + ph)
        watch(cv, x, y + bob, 200, 10, 10, strap=1.25, rim=[GOLD, "#c0c6d0", "#e0a060", "#c0c6d0"][int(ph / 0.7)])
    return cv


def s1_hook(t):
    cv = hook_frame(t)
    if t > 0.9:
        for i, (x, y, _) in enumerate(WATCHES):
            k = ease_out_back(prog(t, 0.9 + i * 0.15, 1.2 + i * 0.15))
            pill(cv, "10:10", x, y + 210, GOLD, scale=k, size=46)
    if t > 2.2:
        place(cv, text_sprite("?", 260, color=GOLD), 540, 1200, ease_out_back(prog(t, 2.2, 2.5)))
    return punch(cv, t, 0.4, 1.15, 0)


def s2_logo(t):
    cv = canvas(BG)
    k = ease_in_out(prog(t, 0.3, 1.4))
    h = lerp(12, 10, k)
    m = lerp(0, 10, k) if k < 1 else 10
    # Zeiger drehen von 12:00 (verdeckt Logo) auf 10:10
    watch(cv, 540, 1200, 360, 12 - 2 * k + (10 / 60) * k, 10 * k)
    p = Pen(cv)
    if t < 1.0:
        cross(p, 860, 830, 55)
    else:
        check(p, 860, 830, 60, ease_out_back(prog(t, 1.4, 1.7)))
        p.circle(540, 1200 - 160, 150, None, GOLD, 8)
    pill(cv, "Logo bleibt frei", 540, 1700, GOLD, scale=ease_out_back(prog(t, 1.5, 1.8)), size=52)
    return punch(cv, t)


def s3_smile(t):
    cv = canvas(BG)
    mood = ease_out(prog(t, 0.6, 1.2))
    watch(cv, 540, 1200, 360, 10 + 10 / 60, 10, mood=mood, logo=False)
    if t > 1.0:
        place(cv, glow(420, GOLD, 0.25), 540, 1100)
    if t > 1.9:
        pill(cv, "wie ein Lächeln", 540, 1700, GOLD, scale=ease_out_back(prog(t, 1.9, 2.2)), size=52)
    return punch(cv, t)


def s4_sad(t):
    cv = canvas(((0, "#0d1626"), (0.55, "#122036"), (1, "#16294a")))
    k = ease_in_out(prog(t, 0.2, 1.0))
    h = lerp(10 + 10 / 60, 8 + 20 / 60, k)
    m = lerp(10, 20, k)
    watch(cv, 540, 1200, 360, h, m, mood=-ease_out(prog(t, 0.9, 1.4)), logo=False, rim="#8fa0b8")
    p = Pen(cv)
    if t > 1.3:
        pill(cv, "8:20", 540, 1700, "#8fa0b8", scale=ease_out_back(prog(t, 1.3, 1.6)), size=56)
        ty = 1300 + 120 * ((t * 1.1) % 1)
        p.circle(648, ty, 18, "#6fb7ff")
        p.poly([(632, ty - 6), (664, ty - 6), (648, ty - 40)], "#6fb7ff")
    if t > 1.8:
        do_stamp(cv, t, 1.9, 540, 760, "TRAURIG", RED)
    return punch(cv, t)


def s5_studie(t):
    cv = canvas(BG)
    watch(cv, 300, 1130, 200, 10 + 10 / 60, 10, mood=1, logo=False, strap=1.4)
    watch(cv, 780, 1130, 200, 8 + 20 / 60, 20, mood=-1, logo=False, rim="#8fa0b8", strap=1.4)
    p = Pen(cv)
    pill(cv, "Studie", 540, 800, WHITE, scale=ease_out_back(prog(t, 0.2, 0.5)), size=52)
    # Balken: wirkt fröhlich
    for i, (x, v, col) in enumerate([(300, 0.9, GREEN), (780, 0.35, "#8fa0b8")]):
        hh = 260 * v * ease_out(prog(t, 0.8 + i * 0.2, 1.6 + i * 0.2))
        p.rrect((x - 90, 1780 - hh, x + 90, 1780), 18, col)
    p.line([(140, 1782), (940, 1782)], WHITE, 6)
    if t > 1.9:
        check(p, 300, 1480, 50, ease_out_back(prog(t, 1.9, 2.2)))
    return punch(cv, t)


def s6_ende(t):
    if t > 2.3:
        return hook_frame(0.0)
    cv = hook_frame(t)
    pill(cv, "Hättest du's gewusst?", 540, 1200, GOLD, scale=ease_out_back(prog(t, 0.2, 0.5)), size=58)
    return punch(cv, t)


SCENES = [
    (3.2, s1_hook, [(0.0, "Schau mal: Fast jede Uhr in der Werbung zeigt zehn nach zehn. Warum eigentlich?")]),
    (3.0, s2_logo, [(0.1, "Erstens: So verdecken die Zeiger nicht das Logo oben.")]),
    (3.0, s3_smile, [(0.1, "Zweitens: Die Zeiger sehen aus wie ein Lächeln.")]),
    (3.4, s4_sad, [(0.1, "Um zwanzig nach acht hängen sie runter – die Uhr guckt traurig.")]),
    (3.6, s5_studie, [(0.1, "Forscher haben getestet: Uhren mit zehn nach zehn wirken auf uns fröhlicher.")]),
    (2.6, s6_ende, [(0.1, "Hättest du's gewusst? Folge für mehr!")]),
]


def _sfx():
    st = [sum(d for d, _, _ in SCENES[:i]) for i in range(len(SCENES))]
    out = [(s, "whoosh", 0.3) for s in st[1:]]
    out += [(st[0] + 0.9, "pop", 0.4), (st[0] + 2.2, "pop", 0.5),
            (st[1] + 0.3, "tick", 0.5), (st[1] + 1.4, "ding", 0.5),
            (st[2] + 1.9, "pop", 0.5),
            (st[3] + 1.9, "stamp", 0.5),
            (st[4] + 1.9, "ding", 0.5)]
    return out


VIDEO = Video(SCENES, sfx=_sfx())
VIDEO.overlay = word_captions(VIDEO, y=520)

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=2.4)
