"""Folge 21: Warum hängen wir Kugeln an den Weihnachtsbaum?  (9:16, ~45 s)

Rendern:   python3 videos/21_christbaumkugeln.py            (ElevenLabs, Stimme Brian, ausdrucksstark, 12 % schneller)
Vorschau:  python3 videos/21_christbaumkugeln.py --stills

Hook: geschmückter Baum ab Bild 1, nach 1 s werden alle Kugeln mit „PLOPP!“ zu Äpfeln (Wackeln), einer kullert weg.
Ende: eingeblendete Kommentar-Frage, Loop zum geschmückten Baum.
"""
import math
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from PIL import Image  # noqa: E402

from ev import tts  # noqa: E402
from ev.engine import (S, Pen, Video, canvas, caption, cli, ease_in_out, ease_out,  # noqa: E402
                       ease_out_back, glow, lerp, mix, place, prog, rgba, text_sprite)

tts.TEMPO = 1.12
tts.VOICE_SETTINGS = {"stability": 0.3, "similarity_boost": 0.8, "style": 0.5, "use_speaker_boost": True}

ROOM = ((0, "#2a1410"), (0.55, "#4a2418"), (1, "#2a140c"))
SEPIA = ((0, "#3b2a1a"), (0.6, "#5a4128"), (1, "#2e2014"))
NIGHT = ((0, "#0b1430"), (0.6, "#1a2a5a"), (1, "#2a3a70"))
SEA = ((0, "#7fbaf2"), (0.45, "#cfe8ff"), (0.46, "#2a6fb8"), (1, "#123a70"))
TREE = "#1f7a3e"
TREE_D = "#17602f"
RED = "#d62828"
GOLD = "#FFD23F"
WHITE = "#ffffff"
SKIN = "#f6c9a8"
INK = "#1a0f08"
BAUBLE_COLS = [RED, GOLD, "#3a6fd8", "#c0c6d4", "#b03a8a", "#e8772e"]

rng = random.Random(21)
SNOW = [(rng.uniform(0, 1080), rng.uniform(0, 1), rng.uniform(3, 8), rng.uniform(0, 6.3)) for _ in range(90)]


def pill(cv, text, cx, cy, color, alpha=1.0, scale=1.0, size=42, fg=INK):
    spr = text_sprite(text, size, weight="bold", stroke=0, color=fg, max_w=900)
    w, h = spr.width / S + 52, spr.height / S + 24
    img = Image.new("RGBA", (int(w * S) + 4, int(h * S) + 4), (0, 0, 0, 0))
    Pen(img).rrect((0, 0, w, h), h / 2, color)
    place(img, spr, w / 2, h / 2)
    place(cv, img, cx, cy, scale, alpha)


def cam(cv, t, z0=1.0, zoom_dur=0.7, shake_at=None, shake_dur=0.6, amp=18):
    z = lerp(z0, 1.0, ease_out(prog(t, 0, zoom_dur)))
    a = 0.0
    if shake_at is not None and shake_at <= t < shake_at + shake_dur:
        a = amp * (1 - prog(t, shake_at, shake_at + shake_dur)) * S
    if z <= 1.001 and a < 0.5:
        return cv
    z = max(z, 1.0 + 2 * a / cv.width + 0.002)
    w, h = cv.size
    cw, ch = int(w / z), int(h / z)
    dx, dy = a * math.sin(t * 61), a * math.cos(t * 47)
    x0 = int(min(max(0, (w - cw) / 2 + dx), w - cw))
    y0 = int(min(max(0, (h - ch) / 2 + dy), h - ch))
    return cv.crop((x0, y0, x0 + cw, y0 + ch)).resize((w, h), Image.BILINEAR)


def room(t):
    cv = canvas(ROOM)
    p = Pen(cv)
    p.rrect((-10, 1680, 1090, 1930), 0, "#3a2010")
    for i in range(7):
        p.line([(0, 1700 + i * 40), (1080, 1700 + i * 40)], "#2e180c", 3, caps=False)
    place(cv, glow(420, "#ffb347", 0.18), 540, 1150)
    return cv


# ------------------------------------------------------------ Baum, Kugeln, Äpfel
def bauble(p, x, y, r, col, shine=1.0):
    p.circle(x, y, r, col)
    p.circle(x + r * 0.15, y + r * 0.15, r * 0.82, mix(col, "#000000", 0.15))
    p.circle(x, y, r * 0.8, col)
    p.ellipse((x - r * 0.55, y - r * 0.6, x - r * 0.1, y - r * 0.25), mix(col, "#ffffff", 0.7 * shine))
    p.rrect((x - r * 0.25, y - r - r * 0.25, x + r * 0.25, y - r + r * 0.05), r * 0.08, GOLD)
    p.circle(x, y - r - r * 0.35, r * 0.15, None, GOLD, max(2, r * 0.06))


def apple(p, x, y, r):
    p.circle(x - r * 0.22, y, r * 0.85, "#c81e1e")
    p.circle(x + r * 0.22, y, r * 0.85, "#d62828")
    p.ellipse((x - r * 0.5, y - r * 0.55, x - r * 0.15, y - r * 0.25), "#ff8a8a")
    p.line([(x, y - r * 0.7), (x + r * 0.1, y - r * 1.15)], "#5a3a1a", max(2, r * 0.12))
    p.ellipse((x + r * 0.1, y - r * 1.15, x + r * 0.7, y - r * 0.85), "#3d9b5f")


def star(p, x, y, r, col=GOLD):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    p.poly(pts, col)


TX, TY = 540, 1640   # Fuß des Baumes
ORN = [(-60, -760), (70, -700), (-140, -560), (10, -600), (140, -520), (-200, -380), (-60, -420), (90, -380),
       (220, -330), (-260, -200), (-120, -240), (40, -220), (180, -170), (300, -130)]


def tree(p, cv, t, scale=1.0, cx=TX, cy=TY):
    s = scale
    p.rrect((cx - 40 * s, cy - 80 * s, cx + 40 * s, cy), 8 * s, "#6a4020")
    tiers = [(-940, 170, -640), (-760, 260, -440), (-560, 340, -230), (-360, 400, -60)]
    for top, half, bot in tiers:
        p.poly([(cx, cy + top * s), (cx + half * s, cy + bot * s), (cx - half * s, cy + bot * s)], TREE)
        p.poly([(cx, cy + top * s), (cx + half * 0.35 * s, cy + bot * s), (cx - half * 0.15 * s, cy + bot * s)],
               TREE_D)
    place(cv, glow(110 * s, GOLD, 0.6 + 0.2 * math.sin(t * 4)), cx, cy - 970 * s)
    star(p, cx, cy - 970 * s, 60 * s)


def ornaments(p, cv, t, mode="bauble", fall=None, scale=1.0, cx=TX, cy=TY, k=1.0):
    for i, (dx, dy) in enumerate(ORN):
        if fall is not None and i == 7:
            continue
        x, y = cx + dx * scale, cy + dy * scale + 4 * math.sin(t * 2 + i)
        r = 34 * scale * k
        if r <= 1:
            continue
        if mode == "bauble":
            bauble(p, x, y, r, BAUBLE_COLS[i % len(BAUBLE_COLS)])
        else:
            apple(p, x, y, r)


# ------------------------------------------------------------ 1 Einstieg (Hook)
def s1_einstieg(t):
    cv = room(t)
    p = Pen(cv)
    tree(p, cv, t)
    pop = 1.0
    if t < pop:
        ornaments(p, cv, t, "bauble")
    else:
        k = ease_out_back(prog(t, pop, pop + 0.3))
        ornaments(p, cv, t, "apple", fall=True, k=k)
        u = prog(t, pop + 0.5, 3.4)
        x0, y0 = TX + ORN[7][0], TY + ORN[7][1]
        fy = min(1.0, u * 2.2)
        ax = x0 + 520 * max(0.0, u - 0.45)
        ay = lerp(y0, 1650, fy * fy) - (abs(math.sin((u - 0.45) * 9)) * 40 * (1 - u) if u > 0.45 else 0)
        apple(p, ax, ay, 34)
        kk = 1 - prog(t, pop + 0.8, pop + 1.2)
        if kk > 0:
            place(cv, text_sprite("PLOPP!", 110, color=WHITE), 540, 820, ease_out_back(prog(t, pop, pop + 0.25)), kk)
    cv = cam(cv, t, z0=1.1, shake_at=pop, shake_dur=0.6)
    caption(cv, t, -1, 9, "Früher: *Äpfel* statt Kugeln!", 470, size=100)
    return cv


# ------------------------------------------------------------ 2 Paradiesspiel
def figure(p, x, y, s, col, hair):
    p.circle(x, y - 160 * s, 40 * s, SKIN)
    p.d.pieslice([(x - 42 * s) * S, (y - 205 * s) * S, (x + 42 * s) * S, (y - 125 * s) * S], 180, 360,
                 fill=rgba(hair))
    p.rrect((x - 45 * s, y - 115 * s, x + 45 * s, y + 20 * s), 30 * s, col)
    p.line([(x - 20 * s, y + 20 * s), (x - 24 * s, y + 110 * s)], SKIN, 20 * s)
    p.line([(x + 20 * s, y + 20 * s), (x + 24 * s, y + 110 * s)], SKIN, 20 * s)


def s2_paradies(t):
    cv = canvas(SEPIA)
    p = Pen(cv)
    p.rrect((60, 1580, 1020, 1660), 10, "#6a4a2a")
    p.rrect((60, 640, 1020, 700), 10, "#7a1e2c")
    open_ = ease_in_out(prog(t, 0.2, 1.2))
    for side in (-1, 1):
        x_in = 540 + side * lerp(10, 440, open_)
        x_out = 540 + side * 520
        p.poly([(x_out, 700), (x_in, 700), (x_in + side * 30, 1580), (x_out, 1580)], "#9a2a38")
    if open_ > 0.3:
        # Paradiesbaum
        cx, cy = 540, 1580
        p.rrect((cx - 30, cy - 260, cx + 30, cy), 8, "#6a4020")
        p.circle(cx, cy - 420, 210, "#5a7a3a")
        for i, (dx, dy) in enumerate(((-120, -480), (60, -540), (130, -400), (-60, -360), (0, -470), (-150, -380))):
            apple(p, cx + dx, cy + dy, 26)
        figure(p, 330, 1470, 1.0, "#c9a46a", "#5a3a1a")
        figure(p, 750, 1470, 1.0, "#c9a46a", "#b8862f")
    place(cv, text_sprite("*Mittelalter*", 80, hl="#ffe0a0"), 540, 760, ease_out_back(prog(t, 1.2, 1.6)))
    caption(cv, t, 0.2, 9, "Adam & Eva – mit *Apfelbaum*", 470, size=100)
    return cv


# ------------------------------------------------------------ 3 Straßburg 1605
def scroll(p, cv, x, y, w, h, k):
    if k <= 0:
        return
    p.rrect((x - w / 2 * k, y - h / 2, x + w / 2 * k, y + h / 2), 10, "#efe0bc")
    p.circle(x - w / 2 * k, y, h / 2, "#d8c49a")
    p.circle(x + w / 2 * k, y, h / 2, "#d8c49a")


def rose(p, x, y, r):
    for i in range(5):
        a = i * 2 * math.pi / 5
        p.circle(x + r * 0.5 * math.cos(a), y + r * 0.5 * math.sin(a), r * 0.55, "#ff8fc7")
    p.circle(x, y, r * 0.45, "#ff5fa8")


def s3_strassburg(t):
    cv = room(t)
    p = Pen(cv)
    k = ease_out_back(prog(t, 0.2, 0.6))
    scroll(p, cv, 540, 760, 560, 130, k)
    if k > 0.8:
        place(cv, text_sprite("1605 · Straßburg", 54, color="#5a4128", stroke=0), 540, 760)
    tree(p, cv, t, 0.85, 540, 1700)
    items = ORN
    for i, (dx, dy) in enumerate(items):
        t0 = 1.2 + i * 0.25
        kk = ease_out_back(prog(t, t0, t0 + 0.3))
        if kk <= 0:
            continue
        x, y = 540 + dx * 0.85, 1700 + dy * 0.85
        kind = i % 3
        if kind == 0:
            apple(p, x, y, 30 * kk)
        elif kind == 1:
            rose(p, x, y, 30 * kk)
        else:
            p.rrect((x - 20 * kk, y - 20 * kk, x + 20 * kk, y + 20 * kk), 4, "#f8f8f8")
    caption(cv, t, 0.2, 9, "*Äpfel*, *Papierrosen* und *Zucker*", 470, size=94)
    return cv


# ------------------------------------------------------------ 4 Lauscha
GERMANY = [(0.42, 0.0), (0.62, 0.06), (0.66, 0.12), (0.82, 0.16), (0.9, 0.32), (0.86, 0.48), (0.96, 0.62),
           (0.84, 0.74), (0.88, 0.92), (0.66, 0.98), (0.44, 1.0), (0.3, 0.92), (0.16, 0.86), (0.12, 0.66),
           (0.04, 0.5), (0.12, 0.32), (0.2, 0.2), (0.32, 0.12)]
HOUSES = [(160, 1500, 1.0), (380, 1440, 1.2), (620, 1480, 1.0), (850, 1430, 1.25)]


def s4_lauscha(t):
    if t < 2.4:
        cv = canvas(NIGHT)
        p = Pen(cv)
        k = ease_out_back(prog(t, 0.2, 0.6))
        x0, y0, w, h = 540 - 300 * k, 1150 - 420 * k, 600 * k, 840 * k
        p.poly([(x0 + u * w, y0 + v * h) for u, v in GERMANY], "#3d6b4a")
        place(cv, text_sprite("Deutschland", 46, weight="bold", stroke=0, color="#cfe8d0"), x0 + 0.45 * w, y0 + 0.3 * h, k)
        tx, ty = x0 + 0.58 * w, y0 + 0.6 * h
        pul = 0.6 + 0.4 * math.sin(t * 7)
        place(cv, glow(90, GOLD, pul), tx, ty)
        p.circle(tx, ty, 16, GOLD)
        if t > 0.8:
            pill(cv, "Lauscha (Thüringen)", tx + 40, ty - 80, WHITE, scale=ease_out_back(prog(t, 0.8, 1.15)), size=44)
    else:
        cv = canvas(NIGHT)
        p = Pen(cv)
        for x, ph, r, w in SNOW:
            y = (ph * 1920 + t * 80) % 1920
            p.circle(x, y, r, "#dfe8f5")
        p.poly([(0, 1150), (300, 950), (600, 1100), (850, 920), (1080, 1060), (1080, 1920), (0, 1920)], "#24345e")
        for x, y, s in HOUSES:
            p.rrect((x - 90 * s, y - 70 * s, x + 90 * s, y + 90 * s), 6, "#5a3a2a")
            p.poly([(x - 110 * s, y - 60 * s), (x, y - 160 * s), (x + 110 * s, y - 60 * s)], "#eef4fb")
            place(cv, glow(70 * s, "#ffb347", 0.6), x, y)
            p.rrect((x - 30 * s, y - 20 * s, x + 30 * s, y + 30 * s), 4, "#ffcf6b")
        p.poly([(0, 1580), (1080, 1580), (1080, 1920), (0, 1920)], "#eef4fb")
        pill(cv, "Dorf der Glasbläser", 540, 1700, GOLD, scale=ease_out_back(prog(t, 2.6, 2.95)), size=48)
    caption(cv, t, 0.2, 9, "Die Kugeln kommen aus *Lauscha*", 470, size=96)
    return cv


# ------------------------------------------------------------ 5 Glasbläser
def s5_glasblaeser(t):
    cv = room(t)
    p = Pen(cv)
    # Ofen
    p.rrect((20, 1250, 200, 1680), 20, "#4a3a3a")
    place(cv, glow(120, "#ff7a2a", 0.8 + 0.2 * math.sin(t * 9)), 110, 1420)
    p.rrect((50, 1360, 170, 1480), 50, "#ff8a3d")
    # Glasbläser
    gx, gy = 360, 1500
    p.rrect((gx - 80, gy - 220, gx + 80, gy + 60), 50, "#3a6fd8")
    p.circle(gx, gy - 290, 66, SKIN)
    p.circle(gx + 30, gy - 300, 7, INK)
    puff = 1 + 0.25 * math.sin(t * 6)
    p.circle(gx + 62, gy - 268, 20 * puff, "#f5a6a0")
    p.line([(gx + 66, gy - 270), (gx + 320, gy - 270)], "#6a6f80", 12)
    grow = ease_in_out(prog(t, 0.6, 3.4))
    r = lerp(18, 120, grow)
    bx, by = gx + 320 + r, gy - 270
    if t < 3.6:
        place(cv, glow(r * 1.8, "#ff8a3d", 0.8), bx, by)
        p.circle(bx, by, r, mix("#ff7a2a", "#ffd27a", grow))
    else:
        k = ease_out_back(prog(t, 3.6, 4.0))
        p.circle(bx, by, r, mix("#ffd27a", "#cfe8ff", k))
        p.circle(bx, by, r * 0.85, mix("#ffd27a", "#e8f4ff", k))
        p.ellipse((bx - r * 0.5, by - r * 0.6, bx - r * 0.1, by - r * 0.25), WHITE)
        pill(cv, "Kugel aus Glas!", 540, 900, WHITE, scale=k, size=50)
    if t < 3.4:
        pill(cv, "zu arm für Äpfel …", 540, 900, "#e8d2a8", scale=ease_out_back(prog(t, 0.3, 0.65)), size=48)
    caption(cv, t, 0.2, 9, "Der Legende nach: Äpfel aus *Glas*", 470, size=94)
    return cv


# ------------------------------------------------------------ 6 Versilbert
SPARK = [(rng.uniform(0, 2 * math.pi), rng.uniform(1.05, 1.5), rng.uniform(0, 6.3)) for _ in range(14)]


def s6_silber(t):
    cv = canvas(NIGHT)
    p = Pen(cv)
    cx, cy, r = 540, 1180, 260
    k = ease_in_out(prog(t, 0.6, 2.4))
    place(cv, glow(r * 1.6, "#cfe0ff", 0.25 + 0.35 * k), cx, cy)
    p.circle(cx, cy, r, mix("#cfe8ff", "#9aa3b6", k))
    p.circle(cx + 30, cy + 30, r * 0.85, mix("#e8f4ff", "#7c8498", k))
    p.circle(cx, cy, r * 0.8, mix("#e8f4ff", "#c0c6d4", k))
    p.ellipse((cx - r * 0.55, cy - r * 0.6, cx - r * 0.1, cy - r * 0.25), WHITE)
    p.rrect((cx - 60, cy - r - 60, cx + 60, cy - r + 10), 10, GOLD)
    for a, d, ph in SPARK:
        sk = k * (0.5 + 0.5 * math.sin(t * 6 + ph))
        if sk > 0.1:
            x, y = cx + r * d * math.cos(a), cy + r * d * math.sin(a)
            star(p, x, y, 24 * sk, "#ffffff")
    place(cv, text_sprite("*um 1850*", 90, hl=GOLD), 540, 760, ease_out_back(prog(t, 0.2, 0.6)))
    pill(cv, "innen versilbert", 540, 1600, "#c0c6d4", scale=ease_out_back(prog(t, 1.2, 1.55)), size=50)
    caption(cv, t, 0.2, 9, "Innen *versilbert* – damit sie glänzen", 470, size=92)
    return cv


# ------------------------------------------------------------ 7 Amerika + Apfel = Kugel
def s7_amerika(t):
    if t < 3.4:
        cv = canvas(SEA)
        p = Pen(cv)
        p.poly([(900, 870), (1080, 820), (1080, 900), (900, 900)], "#3d8b4f")
        place(cv, text_sprite("USA", 50, color=WHITE), 990, 780)
        p.poly([(0, 880), (160, 850), (160, 900), (0, 900)], "#3d8b4f")
        u = ease_in_out(prog(t, 0.2, 3.2))
        sx = lerp(180, 820, u)
        bob = 8 * math.sin(t * 3)
        p.poly([(sx - 150, 860 + bob), (sx + 150, 860 + bob), (sx + 110, 940 + bob), (sx - 110, 940 + bob)], "#6a4020")
        p.line([(sx, 860 + bob), (sx, 640 + bob)], "#5a3a1a", 8)
        p.poly([(sx + 6, 650 + bob), (sx + 120, 760 + bob), (sx + 6, 830 + bob)], "#f3ead8")
        for i in range(3):
            p.rrect((sx - 120 + i * 80, 800 + bob, sx - 50 + i * 80, 860 + bob), 6, "#c9a46a")
            bauble(p, sx - 85 + i * 80, 790 + bob, 18, BAUBLE_COLS[i])
        for i in range(8):
            x = (i * 160 + t * 60) % 1200 - 60
            p.line([(x, 1100 + i * 80), (x + 100, 1100 + i * 80)], "#5f9fdc", 6)
    else:
        cv = room(t)
        p = Pen(cv)
        k = ease_out_back(prog(t, 3.5, 3.9))
        bauble(p, 330, 1180, 150 * k, RED)
        apple(p, 760, 1200, 150 * k)
        if k > 0.5:
            place(cv, text_sprite("=", 160, color=WHITE), 545, 1180, k)
    caption(cv, t, 0.2, 3.4, "Bald bis nach *Amerika*", 470, size=100)
    caption(cv, t, 3.4, 9, "Die *rote Kugel* = der *Apfel*", 470, size=100)
    return cv


# ------------------------------------------------------------ 8 Ende (Loop + Kommentar-Frage)
def s8_ende(t):
    cv = room(t)
    p = Pen(cv)
    tree(p, cv, t)
    ornaments(p, cv, t, "bauble")
    caption(cv, t, 0.1, 9, "Hättest du's *gewusst*?", 430, size=100)
    caption(cv, t, 1.4, 9, "Folge für mehr *Warum eigentlich?*", 640, size=62)
    if t > 0.6:
        pill(cv, "Welche Farbe haben deine Kugeln? Schreib's in die Kommentare!", 540, 790, GOLD,
             scale=ease_out_back(prog(t, 0.6, 0.95)), size=36)
    return cv


VIDEO = Video([
    (3.4, s1_einstieg, [(0.0, "Früher hingen am Weihnachtsbaum keine Kugeln – sondern echte Äpfel!")]),
    (6.0, s2_paradies, [(0.2, "Im Mittelalter spielte man an Heiligabend die Geschichte von Adam und Eva – mit einem Baum voller Äpfel.")]),
    (6.4, s3_strassburg, [(0.2, "Daraus wurde vermutlich unser Weihnachtsbaum. Schon 1605 schrieb jemand in Straßburg von Tannen mit Äpfeln, Papierrosen und Zucker.")]),
    (4.8, s4_lauscha, [(0.2, "Und die Kugeln? Die kommen aus Lauscha in Thüringen, einem Dorf voller Glasbläser.")]),
    (5.6, s5_glasblaeser, [(0.2, "Der Legende nach war dort ein Glasbläser zu arm für Äpfel und Nüsse – also blies er sich welche aus Glas.")]),
    (4.4, s6_silber, [(0.2, "Um 1850 gab es die ersten Glaskugeln – innen versilbert, damit sie glänzen.")]),
    (6.4, s7_amerika, [(0.2, "Bald wurden sie bis nach Amerika verschickt."),
                       (3.4, "Und die rote Kugel erinnert bis heute an den Apfel.")]),
    (3.2, s8_ende, [(0.2, "Hättest du es gewusst?"),
                    (1.5, "Folge für mehr: Warum eigentlich?")]),
])

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=1.6)
