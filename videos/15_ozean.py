"""Folge 15: Warum ist der Ozean so wenig erforscht?  (9:16, ~55 s)

Rendern:   python3 videos/15_ozean.py            (ElevenLabs, Stimme Brian, 12 % schneller)
Vorschau:  python3 videos/15_ozean.py --stills

Hook: Abtauchen ab Bild 1 (Tiefenmesser rast, Blau wird schwarz), dann Leuchtköder + Tiefseefisch-Maul mit Wackeln.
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
                       ease_out_back, glow, layer, lerp, mix, place, prog, text_sprite)

tts.TEMPO = 1.12

SHALLOW = ((0, "#1fb5c9"), (0.5, "#1585b3"), (1, "#0d5a8f"))
ABYSS = ((0, "#02060f"), (0.5, "#010409"), (1, "#000000"))
DEEP = ((0, "#0a2a55"), (0.5, "#061a38"), (1, "#020a1a"))
SPACE = ((0, "#050a1f"), (0.55, "#0b1640"), (1, "#14225a"))
CYAN = "#5ff3ff"
PINK = "#ff6bd6"
GOLD = "#FFD23F"
RED = "#ff4d5e"
GREEN = "#3ddc84"
SKIN = "#f6c9a8"
INK = "#06142a"

rng = random.Random(15)
SNOW = [(rng.uniform(0, 1080), rng.uniform(0, 1), rng.uniform(2, 6)) for _ in range(90)]
STARS = [(rng.uniform(0, 1080), rng.uniform(0, 1920), rng.uniform(1.5, 3.5)) for _ in range(70)]


def pill(cv, text, cx, cy, color, alpha=1.0, scale=1.0, size=42, fg=INK):
    spr = text_sprite(text, size, weight="bold", stroke=0, color=fg, max_w=900)
    w, h = spr.width / S + 52, spr.height / S + 24
    img = Image.new("RGBA", (int(w * S) + 4, int(h * S) + 4), (0, 0, 0, 0))
    Pen(img).rrect((0, 0, w, h), h / 2, color)
    place(img, spr, w / 2, h / 2)
    place(cv, img, cx, cy, scale, alpha)


def faded(cv, alpha, draw):
    if alpha <= 0.01:
        return
    lay, lp = layer()
    draw(lp)
    if alpha < 0.999:
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
    cv.alpha_composite(lay)


def cam(cv, t, z0=1.0, zoom_dur=0.7, shake_at=None, shake_dur=0.7, amp=18):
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


def water(d):
    """Hintergrund je nach Tiefe d (0 = Oberfläche, 1 = Tiefsee)."""
    a = canvas(SHALLOW)
    if d <= 0.01:
        return a
    return Image.blend(a, canvas(ABYSS), min(1.0, d))


def marine_snow(p, t, speed=380, col="#cfefff", a=1.0, bg="#000000"):
    for x, ph, r in SNOW:
        y = 1920 - ((ph * 1920 + t * speed) % 1920)
        p.circle(x, y, r, mix(bg, col, a * 0.8))


def rays(cv, t, a):
    def draw(lp):
        for i in range(5):
            x = 120 + i * 220 + 40 * math.sin(t + i)
            lp.poly([(x - 40, -20), (x + 40, -20), (x + 200, 1940), (x + 80, 1940)], "#ffffff")
    faded(cv, 0.09 * a, draw)


# ------------------------------------------------------------ 1 Einstieg (Hook)
def anglerfish(p, cv, x, y, s, a, t):
    if a <= 0.02:
        return
    body = mix("#000000", "#1d2a3a", a)
    p.ellipse((x - 330 * s, y - 230 * s, x + 260 * s, y + 230 * s), body)
    p.poly([(x + 200 * s, y), (x + 420 * s, y - 160 * s), (x + 420 * s, y + 160 * s)], body)
    # Maul mit Zähnen
    p.ellipse((x - 330 * s, y - 40 * s, x - 60 * s, y + 160 * s), mix("#000000", "#3a0a14", a))
    for i in range(7):
        tx = x - 310 * s + i * 38 * s
        p.poly([(tx, y - 10 * s), (tx + 16 * s, y + 50 * s), (tx + 32 * s, y - 10 * s)], mix("#000000", "#f2f2f2", a))
        p.poly([(tx + 10, y + 150 * s), (tx + 26 * s, y + 95 * s), (tx + 42 * s, y + 150 * s)],
               mix("#000000", "#f2f2f2", a))
    p.circle(x - 120 * s, y - 110 * s, 30 * s, mix("#000000", "#e8f4ff", a))
    p.circle(x - 116 * s, y - 110 * s, 13 * s, "#000000")
    # Angel mit Leuchtköder
    lx, ly = x - 420 * s, y - 330 * s
    p.line([(x - 120 * s, y - 220 * s), (x - 260 * s, y - 360 * s), (lx, ly)], mix("#000000", "#3a4a5a", a), 8 * s)


def s1_einstieg(t):
    d = ease_in_out(prog(t, 0.0, 2.3))
    cv = water(d)
    rays(cv, t, 1 - d)
    p = Pen(cv)
    marine_snow(p, t, 500 * (1 - 0.6 * d), a=0.4 + 0.6 * d, bg=mix(SHALLOW[1][1], "#000000", d))
    depth = int(4000 * ease_in_out(prog(t, 0.0, 2.3)))
    pill(cv, f"Tiefe: {depth:,} m".replace(",", "."), 230, 760, "#ffffff", size=44)
    lure = prog(t, 2.4, 2.6)
    reveal = prog(t, 2.8, 3.2) * (0.85 + 0.15 * math.sin(t * 9))
    fx, fy = 640, 1250
    anglerfish(p, cv, fx, fy, 1.0, reveal, t)
    if lure > 0:
        lx, ly = fx - 420, fy - 330
        pul = 0.7 + 0.3 * math.sin(t * 7)
        place(cv, glow(200, CYAN, 0.9 * lure * pul), lx, ly)
        p.circle(lx, ly, 22 * lure, "#e8ffff")
    cv = cam(cv, t, z0=1.12, shake_at=2.8, shake_dur=0.7)
    caption(cv, t, -1, 9, "Den *Mond* kennen wir besser als unsere *Meere*!", 470, size=84)
    return cv


# ------------------------------------------------------------ 2 Drei Viertel / ein Viertel
def earth(p, x, y, r):
    p.circle(x, y, r, "#2f6fd6")
    for dx, dy, rr in ((-80, -60, 90), (60, 40, 110), (-30, 130, 60), (110, -120, 50)):
        p.circle(x + dx * r / 260, y + dy * r / 260, rr * r / 260, "#3d9b5f")


TILES = [(c, r) for r in range(4) for c in range(6)]
KNOWN = set(rng.sample(range(24), 6))


def s2_karte(t):
    cv = canvas(SPACE)
    p = Pen(cv)
    for x, y, r in STARS:
        p.circle(x, y, r, "#8090c0")
    k = ease_out_back(prog(t, 0.2, 0.6))
    earth(p, 540, 900, 200 * k)
    if t > 0.8:
        pill(cv, "71 % Wasser", 820, 1060, "#5fc4ff", scale=ease_out_back(prog(t, 0.8, 1.15)), size=46)
    if t > 2.0:
        x0, y0, sz = 540 - 3 * 125, 1240, 120
        for i, (c, r) in enumerate(TILES):
            kk = ease_out_back(prog(t, 2.0 + i * 0.04, 2.3 + i * 0.04))
            if kk <= 0:
                continue
            x, y = x0 + c * 125 + 62, y0 + r * 125 + 62
            known = i in KNOWN and t > 3.2
            col = mix("#1a2550", "#3ddcc4", 1.0 if known else 0.0)
            s = sz * kk / 2
            p.rrect((x - s, y - s, x + s, y + s), 14, col)
            if not known:
                place(cv, text_sprite("?", 60, color="#5a6aa8", stroke=0), x, y, kk)
            else:
                for j in range(3):
                    p.line([(x - s + 10, y - 20 + j * 20), (x + s - 10, y - 30 + j * 22)], "#1a6b60", 4, caps=False)
        if t > 3.6:
            pill(cv, "nur ¼ genau vermessen", 540, 1780, GOLD, scale=ease_out_back(prog(t, 3.6, 3.95)), size=48)
    caption(cv, t, 0.2, 9, "Nur *¼* des Meeresbodens ist vermessen", 470, size=88)
    return cv


# ------------------------------------------------------------ 3 Dunkelheit
def s3_dunkel(t):
    cv = canvas(((0, "#2ec4d6"), (0.12, "#1585b3"), (0.35, "#062a55"), (0.55, "#010712"), (1, "#000000")))
    p = Pen(cv)
    place(cv, glow(260, "#fff3b0", 0.8), 860, 40)
    for y, lab in ((800, "200 m"), (1180, "1.000 m")):
        p.line([(0, y), (1080, y)], "#ffffff55", 3, caps=False)
        place(cv, text_sprite(lab, 40, weight="bold", stroke=0, color="#cfefff"), 110, y - 30)
    if t > 1.2:
        pill(cv, "kaum noch Licht", 820, 760, "#ffffff", scale=ease_out_back(prog(t, 1.2, 1.55)))
        pill(cv, "stockfinster", 820, 1140, "#2a3a55", scale=ease_out_back(prog(t, 1.8, 2.15)), fg="#ffffff")
    # Taucher mit Lampe
    dx, dy = 360 + 20 * math.sin(t), 1500
    faded(cv, 0.35, lambda lp: lp.poly([(dx + 40, dy - 10), (dx + 520, dy - 200), (dx + 520, dy + 180)], "#fff6c8"))
    p.rrect((dx - 120, dy - 40, dx + 40, dy + 40), 40, "#ffb347")
    p.circle(dx + 50, dy - 10, 46, "#ffb347")
    p.circle(dx + 62, dy - 14, 24, "#5ff3ff")
    p.rrect((dx - 150, dy - 70, dx - 70, dy - 30), 14, "#9aa3b6")
    p.line([(dx - 120, dy + 20), (dx - 230, dy + 70)], "#ffb347", 26)
    p.line([(dx - 110, dy + 30), (dx - 210, dy + 110)], "#ffb347", 26)
    caption(cv, t, 0.2, 9, "Problem 1: *Dunkelheit*", 470, size=104)
    return cv


# ------------------------------------------------------------ 4 Kein Funk / GPS
def satellite(p, x, y, s=1.0):
    p.rrect((x - 40 * s, y - 30 * s, x + 40 * s, y + 30 * s), 10 * s, "#c9d2e3")
    p.rrect((x - 160 * s, y - 20 * s, x - 50 * s, y + 20 * s), 4 * s, "#4f9cf0")
    p.rrect((x + 50 * s, y - 20 * s, x + 160 * s, y + 20 * s), 4 * s, "#4f9cf0")


def s4_funk(t):
    cv = canvas(((0, "#050a1f"), (0.51, "#14225a"), (0.52, "#1585b3"), (0.8, "#062a55"), (1, "#020a1a")))
    p = Pen(cv)
    for x, y, r in STARS[:30]:
        if y < 950:
            p.circle(x, y, r, "#8090c0")
    satellite(p, 540, 760)
    sea_y = 1000
    for i in range(4):
        u = (t * 0.8 + i / 4) % 1.0
        y = lerp(800, sea_y, u)
        r = 60 + 300 * u
        p.d.arc([(540 - r) * S, (y - r * 0.4) * S, (540 + r) * S, (y + r * 0.4) * S], 20, 160,
                fill=(95, 243, 255, int(255 * (1 - u))), width=int(6 * S))
    pts = [(x, sea_y + 10 * math.sin(x / 60 + t * 3)) for x in range(0, 1101, 30)]
    p.line(pts, "#cfefff", 6, caps=False)
    # verschwommener Meeresboden
    def floor(lp):
        pts2 = [(x, 1640 + 70 * math.sin(x / 130) + 40 * math.sin(x / 47)) for x in range(0, 1101, 30)]
        lp.poly(pts2 + [(1080, 1920), (0, 1920)], "#3a4a6a")
    blur = 0.25 + 0.15 * math.sin(t * 2)
    faded(cv, blur, floor)
    pill(cv, "kein GPS", 300, 1250, RED, scale=ease_out_back(prog(t, 0.8, 1.15)), fg="#ffffff", size=48)
    pill(cv, "kein Funk", 780, 1250, RED, scale=ease_out_back(prog(t, 1.2, 1.55)), fg="#ffffff", size=48)
    if t > 2.6:
        pill(cv, "Boden nur ganz grob", 540, 1500, "#ffffff", scale=ease_out_back(prog(t, 2.6, 2.95)), size=46)
    caption(cv, t, 0.2, 9, "Problem 2: *kein Funk*, *kein GPS*", 470, size=92)
    return cv


# ------------------------------------------------------------ 5 Schiff tastet ab
STRIPES = 9
SX0, SX1, SY0, SY1 = 90, 990, 720, 1680


def ship_pos(u):
    """Rasenmäher-Muster über die Karte, u in [0, 1]."""
    lanes = STRIPES
    f = u * lanes
    i = min(lanes - 1, int(f))
    v = f - i
    y = lerp(SY0 + 50, SY1 - 50, i / (lanes - 1))
    x = lerp(SX0, SX1, v if i % 2 == 0 else 1 - v)
    return x, y, i, v


def s5_schiff(t):
    cv = canvas(DEEP)
    p = Pen(cv)
    p.rrect((SX0, SY0, SX1, SY1), 20, "#0b1a33")
    u = 0.6 * ease_in_out(prog(t, 0.3, 5.5))
    sx, sy, lane, v = ship_pos(u)
    lane_h = (SY1 - SY0 - 100) / (STRIPES - 1)
    for i in range(lane + 1):
        y = lerp(SY0 + 50, SY1 - 50, i / (STRIPES - 1))
        if i < lane:
            xa, xb = SX0, SX1
        else:
            xa, xb = (SX0, sx) if i % 2 == 0 else (sx, SX1)
        for k in range(int((xb - xa) / 12)):
            x = xa + k * 12
            depthc = 0.5 + 0.5 * math.sin(x / 90 + i * 0.8) * math.cos(x / 41 - i)
            p.rrect((x, y - lane_h * 0.42, x + 12, y + lane_h * 0.42), 0,
                    mix("#1a6bd6", "#ffb347", depthc))
    # Schall-Fächer + Schiff
    faded(cv, 0.35, lambda lp: lp.poly([(sx, sy), (sx - 70, sy + lane_h * 0.5), (sx + 70, sy + lane_h * 0.5)], CYAN))
    d = 1 if lane % 2 == 0 else -1
    p.poly([(sx - 40 * d, sy - 22), (sx + 40 * d, sy - 22), (sx + 60 * d, sy), (sx + 40 * d, sy + 22),
            (sx - 40 * d, sy + 22)], "#ffffff")
    p.rrect((sx - 18, sy - 14, sx + 14, sy + 14), 4, RED)
    years = int(400 * ease_in_out(prog(t, 0.3, 5.5)))
    place(cv, text_sprite(f"*{years}* Jahre", 80, hl=GOLD), 540, 1780 - 20)
    caption(cv, t, 0.2, 9, "Streifen für Streifen – *Hunderte Jahre*", 470, size=88)
    return cv


# ------------------------------------------------------------ 6 Druck: Auto auf Fingernagel
def car(p, x, y, s, col="#4f9cf0"):
    p.rrect((x - 120 * s, y - 30 * s, x + 120 * s, y + 45 * s), 22 * s, col)
    p.rrect((x - 70 * s, y - 80 * s, x + 70 * s, y - 20 * s), 22 * s, col)
    p.rrect((x - 55 * s, y - 70 * s, x + 55 * s, y - 30 * s), 12 * s, "#cfe8ff")
    p.circle(x - 65 * s, y + 48 * s, 30 * s, INK)
    p.circle(x + 65 * s, y + 48 * s, 30 * s, INK)


def s6_druck(t):
    cv = canvas(DEEP)
    p = Pen(cv)
    fx, top = 400, 1180
    squash = 18 * ease_out_back(prog(t, 1.0, 1.4))
    p.rrect((fx - 110, top + squash, fx + 110, 2000), 100, SKIN)
    p.rrect((fx - 80, top + 20 + squash, fx + 80, top + 170 + squash), 60, "#ffd9cc")
    p.line([(fx - 90, top + 300), (fx + 90, top + 300)], "#e3a98e", 5)
    drop = ease_out(prog(t, 0.3, 1.0))
    car(p, fx, lerp(600, top - 20 + squash, drop), 0.85)
    if t > 1.0:
        for i in range(6):
            a = math.pi + i * math.pi / 5
            p.line([(fx + 140 * math.cos(a), top + 10 + 40 * math.sin(a)),
                    (fx + 200 * math.cos(a), top + 10 + 60 * math.sin(a))], GOLD, 7)
    if t > 1.4:
        place(cv, text_sprite("*> 1 Tonne*", 90, hl=GOLD), 540, 760, ease_out_back(prog(t, 1.4, 1.8)))
        pill(cv, "pro cm² – so groß wie ein Fingernagel", 540, 870, "#ffffff",
             scale=ease_out_back(prog(t, 1.8, 2.15)), size=38)
    # Dose wird zerquetscht
    cx, cy = 820, 1500
    c = ease_in_out(prog(t, 3.0, 3.8))
    h = lerp(260, 70, c)
    w = lerp(130, 170, c)
    p.rrect((cx - w / 2, cy + 130 - h, cx + w / 2, cy + 130), 20, RED)
    p.rrect((cx - w / 2 + 10, cy + 130 - h + 20, cx + w / 2 - 10, cy + 130 - h + 40), 6, "#ffffff")
    if c > 0.2:
        for k in range(4):
            y = cy + 130 - h * (0.25 + k * 0.18)
            p.line([(cx - w / 2, y), (cx + w / 2, y + 12 * (1 if k % 2 else -1))], "#a82a36", 5, caps=False)
    caption(cv, t, 0.2, 9, "Problem 3: *Druck* – wie ein *Auto* auf dem Fingernagel", 470, size=82)
    return cv


# ------------------------------------------------------------ 7 Mond 12 vs. Graben 3
def stick(p, x, y, s, col):
    p.circle(x, y - 34 * s, 16 * s, col)
    p.rrect((x - 14 * s, y - 16 * s, x + 14 * s, y + 26 * s), 10 * s, col)


def s7_vergleich(t):
    cv = canvas(SPACE)
    p = Pen(cv)
    for x, y, r in STARS:
        if x < 540:
            p.circle(x, y, r, "#8090c0")
    p.rrect((540, 0, 1090, 1930), 0, "#041428")
    # Mond links
    p.circle(270, 1050, 170, "#c9ccd4")
    for dx, dy, r in ((-60, -40, 30), (50, 30, 40), (-20, 80, 22), (70, -80, 18)):
        p.circle(270 + dx, 1050 + dy, r, "#a8acb8")
    for i in range(12):
        k = ease_out_back(prog(t, 0.4 + i * 0.07, 0.7 + i * 0.07))
        if k > 0:
            r, c = divmod(i, 4)
            stick(p, 150 + c * 80, 1330 + r * 95, k, "#ffffff")
    place(cv, text_sprite("*12*", 120, hl=GOLD), 270, 780)
    # Graben rechts
    p.poly([(540, 760), (700, 760), (780, 1500), (860, 1500), (940, 760), (1080, 760), (1080, 1920), (540, 1920)],
           "#2a3550")
    for i in range(3):
        k = ease_out_back(prog(t, 1.6 + i * 0.2, 1.9 + i * 0.2))
        if k > 0:
            stick(p, 790 + i * 30, 1480, k * 0.8, CYAN)
    place(cv, text_sprite("*3*", 120, hl=CYAN), 820, 680)
    pill(cv, "bis 2019", 820, 1620, "#ffffff", scale=ease_out_back(prog(t, 2.4, 2.75)), size=46)
    place(cv, text_sprite("Mond", 48, weight="bold", stroke=0), 270, 870)
    place(cv, text_sprite("tiefster Punkt", 40, weight="bold", stroke=0), 820, 1560 + 0)
    caption(cv, t, 0.2, 9, "Auf dem Mond: *12* – ganz unten: *3*", 470, size=92)
    return cv


# ------------------------------------------------------------ 8 Unbekannte Tiere
CREATURES = [("jelly", 280, 900, PINK), ("squid", 760, 1050, CYAN), ("fish", 330, 1450, "#9dff8a"),
             ("jelly", 800, 1560, "#ffd36b")]


def creature(p, kind, x, y, col, t):
    w = 6
    if kind == "jelly":
        p.d.arc([(x - 90) * S, (y - 80) * S, (x + 90) * S, (y + 80) * S], 180, 360, fill=col, width=int(w * S))
        p.line([(x - 90, y), (x + 90, y)], col, w)
        for i in range(5):
            xx = x - 60 + i * 30
            p.line([(xx, y), (xx + 10 * math.sin(t * 3 + i), y + 60), (xx - 8 * math.sin(t * 3 + i), y + 130)], col, w)
    elif kind == "squid":
        p.d.ellipse([(x - 60) * S, (y - 140) * S, (x + 60) * S, (y + 40) * S], outline=col, width=int(w * S))
        for i in range(6):
            xx = x - 50 + i * 20
            p.line([(xx, y + 40), (xx + 15 * math.sin(t * 2.5 + i), y + 140), (xx, y + 210)], col, w)
    else:
        p.d.ellipse([(x - 110) * S, (y - 50) * S, (x + 90) * S, (y + 50) * S], outline=col, width=int(w * S))
        p.poly([(x - 110, y), (x - 170, y - 50), (x - 170, y + 50)], None, col, w)
        p.circle(x + 50, y - 10, 9, col)


def s8_tiere(t):
    cv = canvas(ABYSS)
    p = Pen(cv)
    marine_snow(p, t, 60, a=0.4)
    for i, (kind, x, y, col) in enumerate(CREATURES):
        a = prog(t, 0.4 + i * 0.6, 0.9 + i * 0.6) * (0.75 + 0.25 * math.sin(t * 4 + i))
        if a <= 0:
            continue
        place(cv, glow(170, col, 0.35 * a), x, y)
        creature(p, kind, x, y + 8 * math.sin(t * 1.5 + i), mix("#000000", col, a), t)
        place(cv, text_sprite("?", 70, color=mix("#000000", "#ffffff", a), stroke=0), x + 120, y - 90)
    caption(cv, t, 0.2, 9, "Die *meisten* Meerestiere: *noch nie gesehen*", 470, size=86)
    return cv


# ------------------------------------------------------------ 9 Ende (Loop)
def s9_ende(t):
    cv = water(0.0)
    rays(cv, t, 1.0)
    p = Pen(cv)
    marine_snow(p, t, 500, a=0.4, bg=SHALLOW[1][1])
    caption(cv, t, 0.1, 9, "Hättest du's *gewusst*?", 430, size=100)
    caption(cv, t, 1.4, 9, "Folge für mehr *Warum eigentlich?*", 660, size=62)
    return cv


VIDEO = Video([
    (4.2, s1_einstieg, [(0.0, "Den Mond kennen wir genauer als den Boden unserer eigenen Meere. Wie kann das sein?")]),
    (6.5, s2_karte, [(0.2, "Der Ozean bedeckt fast drei Viertel der Erde – aber nur rund ein Viertel des Meeresbodens ist genau vermessen.")]),
    (4.8, s3_dunkel, [(0.2, "Problem eins: Dunkelheit. Schon nach ein paar hundert Metern wird es stockfinster.")]),
    (5.0, s4_funk, [(0.2, "Problem zwei: Funk und GPS gehen unter Wasser nicht, und Satelliten sehen den Boden nur ganz grob.")]),
    (6.0, s5_schiff, [(0.2, "Schiffe müssen ihn Streifen für Streifen mit Schall abtasten. Ein einzelnes Schiff bräuchte dafür Hunderte Jahre.")]),
    (7.0, s6_druck, [(0.2, "Problem drei: der Druck. Ganz unten drückt das Wasser mit über einer Tonne auf jeden Quadratzentimeter – als stünde ein Auto auf deinem Fingernagel.")]),
    (5.0, s7_vergleich, [(0.2, "Deshalb waren bis 2019 nur drei Menschen am tiefsten Punkt des Meeres. Auf dem Mond: zwölf.")]),
    (4.6, s8_tiere, [(0.2, "Und Forscher schätzen: Die meisten Meerestiere hat noch nie ein Mensch gesehen.")]),
    (3.0, s9_ende, [(0.2, "Hättest du es gewusst?"),
                    (1.5, "Folge für mehr: Warum eigentlich?")]),
])

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=3.4)
