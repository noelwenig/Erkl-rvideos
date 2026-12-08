"""Folge 26: Wenn du in den Sternenhimmel schaust, blickst du in die Vergangenheit.  (9:16, ~38 s)

„Warum eigentlich?“-Thema im neuen Stil: Wort-für-Wort-Untertitel (ev/shorts.py), Soundeffekte, schnelle Schnitte.

Rendern:   python3 videos/26_sternenlicht.py
Vorschau:  python3 videos/26_sternenlicht.py --stills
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

SKY = ((0, "#03040f"), (0.55, "#0a0f2e"), (1, "#1a1640"))
SEPIA = ((0, "#1a1208"), (0.6, "#2e2010"), (1, "#3b2a14"))
LIGHT = "#ffe27a"
GOLD = "#FFD23F"
RED = "#ff3b3b"
ORANGE = "#ff8a3d"
BLUE = "#4fa3ff"
WHITE = "#ffffff"
INK = "#0b1230"

rng = random.Random(26)
STARS = [(rng.uniform(0, 1080), rng.uniform(0, 1920), rng.uniform(1.2, 4.0), rng.uniform(0, 6.3)) for _ in range(220)]
GAL = []
for arm in range(2):
    for i in range(260):
        u = i / 260
        a = arm * math.pi + u * 4.2 * math.pi
        r = 20 + 300 * u
        GAL.append((a + rng.uniform(-0.25, 0.25), r + rng.uniform(-18, 18), rng.uniform(1.5, 4.5)))


def pill(cv, text, cx, cy, color, alpha=1.0, scale=1.0, size=42, fg=INK):
    spr = text_sprite(text, size, weight="bold", stroke=0, color=fg, max_w=900)
    w, h = spr.width / S + 52, spr.height / S + 24
    img = Image.new("RGBA", (int(w * S) + 4, int(h * S) + 4), (0, 0, 0, 0))
    Pen(img).rrect((0, 0, w, h), h / 2, color)
    place(img, spr, w / 2, h / 2)
    place(cv, img, cx, cy, scale, alpha)


def punch(cv, t, dur=0.35, z0=1.08, shake=0.0, zoom=1.0, cx=0.5, cy=0.5):
    z = lerp(z0, 1.0, ease_out(prog(t, 0, dur))) * zoom
    a = shake * S
    if z <= 1.001 and a < 0.5:
        return cv
    z = max(z, 1.0 + 2 * a / cv.width + 0.002)
    w, h = cv.size
    cw, ch = int(w / z), int(h / z)
    dx, dy = a * math.sin(t * 61), a * math.cos(t * 47)
    x0 = int(min(max(0, cx * w - cw / 2 + dx), w - cw))
    y0 = int(min(max(0, cy * h - ch / 2 + dy), h - ch))
    return cv.crop((x0, y0, x0 + cw, y0 + ch)).resize((w, h), Image.BILINEAR)


def starfield(t, stops=SKY, a=1.0):
    cv = canvas(stops)
    p = Pen(cv)
    for x, y, r, ph in STARS:
        k = (0.45 + 0.55 * (0.5 + 0.5 * math.sin(t * 2.3 + ph))) * a
        p.circle(x, y, r, mix(stops[1][1], WHITE, k))
    return cv, p


def sparkle(p, cv, x, y, r, col=WHITE, k=1.0):
    place(cv, glow(r * 4, col, 0.7 * k), x, y)
    p.poly([(x, y - r * 2.2), (x + r * 0.35, y - r * 0.35), (x + r * 2.2, y), (x + r * 0.35, y + r * 0.35),
            (x, y + r * 2.2), (x - r * 0.35, y + r * 0.35), (x - r * 2.2, y), (x - r * 0.35, y - r * 0.35)], col)


def stamp(cv, x, y, scale, alpha, text="MYTHOS!", col=ORANGE):
    img = Image.new("RGBA", (560 * S, 220 * S), (0, 0, 0, 0))
    ip = Pen(img)
    ip.rrect((10, 10, 550, 210), 24, "#fff6eeee", col, 14)
    place(img, text_sprite(text, 130, color=col, stroke=0), 280, 110)
    img = img.rotate(10, expand=True, resample=Image.BILINEAR)
    place(cv, img, x, y, scale, alpha)


def silhouette(p, x=420, y=1720, s=1.7):
    pts = [(xx, 1640 + 40 * math.sin(xx / 200) + 20 * math.sin(xx / 61)) for xx in range(0, 1101, 30)]
    p.poly(pts + [(1080, 1920), (0, 1920)], "#020308")
    c = "#020308"
    p.rrect((x - 32 * s, y - 200 * s, x + 32 * s, y - 60 * s), 26 * s, c)
    p.line([(x - 14 * s, y - 70 * s), (x - 18 * s, y - 2 * s)], c, 22 * s)
    p.line([(x + 14 * s, y - 70 * s), (x + 18 * s, y - 2 * s)], c, 22 * s)
    p.circle(x + 10 * s, y - 236 * s, 36 * s, c)
    p.line([(x + 22 * s, y - 180 * s), (x + 70 * s, y - 250 * s)], c, 16 * s)


def clock(p, cv, x, y, r, ang, k=1.0):
    if k <= 0.02:
        return
    r *= k
    p.circle(x, y, r, "#13285c", WHITE, 8)
    for i in range(12):
        a = 2 * math.pi * i / 12
        p.line([(x + math.cos(a) * r * 0.8, y + math.sin(a) * r * 0.8),
                (x + math.cos(a) * r * 0.92, y + math.sin(a) * r * 0.92)], WHITE, 4)
    p.line([(x, y), (x + math.sin(ang) * r * 0.7, y - math.cos(ang) * r * 0.7)], GOLD, 8)
    p.line([(x, y), (x + math.sin(ang / 12) * r * 0.45, y - math.cos(ang / 12) * r * 0.45)], WHITE, 10)
    p.circle(x, y, 10, WHITE)
    p.d.arc([(x - r - 26) * S, (y - r - 26) * S, (x + r + 26) * S, (y + r + 26) * S], 200, 320,
            fill=(255, 210, 63, 255), width=int(8 * S))
    p.poly([(x - r * 0.95 - 30, y - r * 0.2), (x - r * 0.95 + 2, y - r * 0.55), (x - r * 0.95 + 18, y - r * 0.1)], GOLD)


# ------------------------------------------------------------ Szenen
TARGET = (760, 820)


def s1_hook(t):
    cv, p = starfield(t)
    sparkle(p, cv, *TARGET, 9 + 2 * math.sin(t * 6))
    silhouette(p)
    clock(p, cv, 760, 1130, 110, -t * 9, ease_out_back(prog(t, 1.2, 1.6)))
    z = 1 + 0.6 * ease_in_out(prog(t, 0.7, 1.4))
    shake = 10 * (1 - prog(t, 1.2, 1.8)) if t > 1.2 else 0
    return punch(cv, t, 0.5, 1.1, shake, zoom=z, cx=lerp(0.5, TARGET[0] / 1080, prog(t, 0.7, 1.4)),
                 cy=lerp(0.5, TARGET[1] / 1920, prog(t, 0.7, 1.4)))


def s2_tempo(t):
    cv, p = starfield(t, a=0.6)
    zo = ease_in_out(prog(t, 2.6, 4.8))
    for i in range(3):
        u = ((t * 1.6) + i / 3) % 1.0
        y = 1050 + i * 120
        x = lerp(-200, 1280, u)
        place(cv, glow(60, LIGHT, 0.8), x, y)
        p.line([(x - 260, y), (x, y)], LIGHT, 10)
    place(cv, text_sprite("*300.000 km/s*", 100, hl=LIGHT), 540, 800, ease_out_back(prog(t, 0.4, 0.8)))
    s = lerp(1.0, 0.15, zo)
    for i, (dx, dy, r, col) in enumerate(((-300, 400, 60, "#2f6fd6"), (250, 520, 40, "#c9ccd4"),
                                          (0, 700, 120, "#ffd27a"))):
        if zo > 0:
            p.circle(540 + dx * s, 1200 + dy * s * 0.5, r * s, col)
    if zo > 0.5:
        pill(cv, "aber das All ist riesig", 540, 1650, WHITE, scale=ease_out_back(prog(t, 3.6, 3.95)), size=48)
    return punch(cv, t)


def s3_sonne(t):
    cv, p = starfield(t, a=0.5)
    sx, sy, ex, ey = 220, 1150, 880, 1150
    off = t > 0.9
    if not off:
        place(cv, glow(260, "#ffd27a", 0.9), sx, sy)
        p.circle(sx, sy, 110, "#ffd27a")
    else:
        p.circle(sx, sy, 110, "#1a1a2a", "#3a3a5a", 4)
    rem = 1 - prog(t, 0.9, 4.6)
    lit = rem > 0.01
    for i in range(6):
        u = (t * 0.5 + i / 6) % 1.0
        if off:
            front = lerp(sx + 110, ex - 60, 1 - rem)
            x = lerp(sx + 120, ex - 60, u)
            if x < front:
                continue
        else:
            x = lerp(sx + 120, ex - 60, u)
        p.line([(x - 50, sy - 60 + i * 24), (x, sy - 60 + i * 24)], LIGHT, 6)
    p.circle(ex, ey, 60, "#2f6fd6")
    if lit:
        p.d.pieslice([(ex - 60) * S, (ey - 60) * S, (ex + 60) * S, (ey + 60) * S], 90, 270, fill=(255, 226, 122, 120))
    secs = int(480 * rem)
    place(cv, text_sprite(f"*{secs // 60}:{secs % 60:02d}*", 120, hl=GOLD if lit else RED), 540, 820)
    pill(cv, "Licht unterwegs …" if lit else "jetzt erst dunkel!", 540, 1500, WHITE if lit else RED,
         fg=INK if lit else WHITE, size=48)
    return punch(cv, t)


def quill(p, x, y, s=1.0):
    p.poly([(x, y), (x + 40 * s, y - 220 * s), (x + 90 * s, y - 260 * s), (x + 60 * s, y - 140 * s)], "#f3ead8")
    p.line([(x, y), (x + 70 * s, y - 230 * s)], "#b8a27a", 4 * s)


def s4_polarstern(t):
    cv, p = starfield(t, a=0.7)
    px, py = 540, 700
    sparkle(p, cv, px, py, 14 + 3 * math.sin(t * 6), LIGHT)
    u = ease_out(prog(t, 0.3, 2.2))
    p.line([(px, py + 40), (px, lerp(py + 40, 1300, u))], LIGHT, 8)
    if u > 0.95:
        img = Image.new("RGBA", (700 * S, 520 * S), (0, 0, 0, 0))
        ip = Pen(img)
        ip.rrect((10, 10, 690, 510), 30, "#3b2a14", "#b8862f", 10)
        place(img, text_sprite("*um 1590*", 90, hl=GOLD), 350, 120)
        quill(ip, 240, 430, 1.2)
        ip.rrect((360, 220, 600, 440), 10, "#efe0bc")
        for i in range(4):
            ip.line([(390, 260 + i * 45), (570, 260 + i * 45)], "#b89a6a", 4, caps=False)
        place(cv, img, 540, 1460, ease_out_back(prog(t, 2.2, 2.6)))
    return punch(cv, t)


def s5_andromeda(t):
    cv, p = starfield(t, a=0.6)
    gx, gy = 540, 980
    rot = t * 0.15
    place(cv, glow(420, "#c9b8ff", 0.45), gx, gy)
    place(cv, glow(160, "#fff1c9", 0.9), gx, gy)
    for a, r, sz in GAL:
        aa = a + rot
        x, y = gx + r * math.cos(aa), gy + r * 0.45 * math.sin(aa)
        p.circle(x, y, sz, mix("#c9b8ff", WHITE, 0.6 if r < 120 else 0.2))
    n = int(2_500_000 * ease_out(prog(t, 0.4, 2.2)))
    place(cv, text_sprite(f"*{n:,} Jahre*".replace(",", "."), 84, hl=GOLD), 540, 1340)
    if t > 2.6:
        k = ease_out(prog(t, 2.6, 3.4))
        pts = [(x, 1920 - 260 * k + 60 * math.sin(x / 120) + 30 * math.sin(x / 47)) for x in range(0, 1101, 30)]
        p.poly(pts + [(1080, 1920), (0, 1920)], "#2a3a1a")
        pill(cv, "noch keine Menschen wie dich", 540, 1560, WHITE, scale=ease_out_back(prog(t, 3.0, 3.35)), size=44)
    return punch(cv, t)


def s6_mythos(t):
    cv, p = starfield(t, a=0.7)
    flick = 0.7 + 0.3 * math.sin(t * 9)
    sparkle(p, cv, 540, 1080, 26 * flick, "#ffd27a")
    pill(cv, "längst tot?", 540, 1320, WHITE, scale=ease_out_back(prog(t, 0.4, 0.75)), size=56)
    if t > 2.6:
        k = prog(t, 2.6, 2.8)
        stamp(cv, 540, 1100, lerp(2.2, 1.0, ease_in_out(k)), min(1, 2 * k))
    shake = 12 * (1 - prog(t, 2.8, 3.3)) if t > 2.8 else 0
    return punch(cv, t, shake=shake)


def s7_handy(t):
    cv, p = starfield(t, a=0.4)
    fx, fy = 300, 1150
    p.circle(fx, fy, 150, "#f6c9a8")
    p.poly([(fx + 140, fy - 10), (fx + 200, fy + 40), (fx + 140, fy + 60)], "#f6c9a8")
    p.circle(fx + 80, fy - 30, 14, INK)
    hx, hy = 780, 1100
    p.rrect((hx - 110, hy - 220, hx + 110, hy + 220), 36, "#0b0f1a", "#3a4560", 6)
    p.rrect((hx - 94, hy - 204, hx + 94, hy + 204), 28, "#4f9cf0")
    u = (t * 1.2) % 1.0
    x = lerp(hx - 120, fx + 100, u)
    place(cv, glow(30, LIGHT, 0.9), x, fy - 30)
    p.line([(x, fy - 30), (x + 60, fy - 30)], LIGHT, 6)
    place(cv, text_sprite("*0,000000001 s*", 84, hl=GOLD), 540, 1480, ease_out_back(prog(t, 0.6, 1.0)))
    return punch(cv, t)


def s8_ende(t):
    cv, p = starfield(t)
    sparkle(p, cv, *TARGET, 9 + 2 * math.sin(t * 6))
    silhouette(p)
    pill(cv, "Schau heute Nacht mal hoch!", 540, 820, GOLD, scale=ease_out_back(prog(t, 0.4, 0.75)), size=48)
    return punch(cv, t)


SCENES = [
    (3.6, s1_hook, [(0.0, "Jedes Mal, wenn du in den Sternenhimmel schaust, blickst du in die Vergangenheit.")]),
    (5.4, s2_tempo, [(0.1, "Denn Licht braucht Zeit. Es ist zwar unfassbar schnell – 300.000 Kilometer pro Sekunde – aber das All ist riesig.")]),
    (5.6, s3_sonne, [(0.1, "Das Licht der Sonne ist gut acht Minuten alt. Würde sie jetzt verschwinden, merkst du es erst acht Minuten später.")]),
    (3.8, s4_polarstern, [(0.1, "Der Polarstern? Sein Licht flog los, als Shakespeare noch lebte.")]),
    (5.2, s5_andromeda, [(0.1, "Und der verschwommene Fleck Andromeda: zweieinhalb Millionen Jahre. Damals gab es noch keine Menschen wie dich.")]),
    (5.2, s6_mythos, [(0.1, "Viele sagen, manche Sterne am Himmel sind längst tot. Bei denen, die du mit bloßem Auge siehst, ist das aber extrem unwahrscheinlich.")]),
    (4.4, s7_handy, [(0.1, "Und das Verrückteste: Sogar dein Handy siehst du eine Milliardstel Sekunde in der Vergangenheit.")]),
    (3.2, s8_ende, [(0.1, "Hättest du es gewusst? Folge für mehr: Warum eigentlich?")]),
]


def _sfx():
    starts = [sum(d for d, _, _ in SCENES[:i]) for i in range(len(SCENES))]
    out = [(s, "whoosh", 0.35) for s in starts[1:]]
    out += [(starts[0] + 0.8, "whoosh", 0.5),
            (starts[2] + 0.9, "wrong", 0.35),
            (starts[3] + 2.2, "pop", 0.5),
            (starts[4] + 2.2, "ding", 0.4),
            (starts[5] + 2.75, "stamp", 0.7),
            (starts[6] + 0.6, "pop", 0.45)]
    return out


VIDEO = Video(SCENES, sfx=_sfx())
VIDEO.overlay = word_captions(VIDEO, y=520)

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=1.0)
