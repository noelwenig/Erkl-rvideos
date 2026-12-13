"""Folge 36: Warum bekommst du im Winter an der Türklinke einen Schlag?  (9:16, ~36 s)

„Warum eigentlich?“-Alltagsrätsel im neuen Stil: Wort-für-Wort-Untertitel (ev/shorts.py), Soundeffekte, schnelle Schnitte.

Rendern:   python3 videos/36_stromschlag.py
Vorschau:  python3 videos/36_stromschlag.py --stills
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

ROOM = ((0, "#170c2e"), (0.6, "#241444"), (1, "#30195a"))
FLASH = ((0, "#3a2a80"), (0.6, "#5a48b0"), (1, "#7a68d0"))
GOLD = "#FFD23F"
ZAP = "#9ff3ff"
RED = "#ff3b3b"
GREEN = "#2ecc71"
ORANGE = "#ff8a3d"
BLUE = "#4fa3ff"
WHITE = "#ffffff"
INK = "#14213d"
SKIN = "#f6c9a8"
DOOR = "#8a5a3a"
METAL = "#c9d2de"
CARPET = "#a8324a"

rng = random.Random(36)
CHARGES = [(rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(0, 1)) for _ in range(30)]
DROPS = [(rng.uniform(560, 1000), rng.uniform(780, 1700), rng.uniform(0, 1)) for _ in range(26)]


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
    if k <= 0.02:
        return
    p.circle(x, y, r * k, col)
    p.line([(x - r * 0.45, y), (x - r * 0.1, y + r * 0.35), (x + r * 0.5, y - r * 0.35)], WHITE, r * 0.2 * k)


def minus(cv, x, y, s=1.0, col=ZAP):
    p = Pen(cv)
    p.circle(x, y, 22 * s, col)
    p.line([(x - 11 * s, y), (x + 11 * s, y)], INK, 6 * s)


def door(p, x_edge=760):
    p.rrect((x_edge - 40, 600, 1200, 2000), 10, DOOR)
    p.rrect((x_edge, 650, 1200, 1950), 6, mix(DOOR, "#000000", 0.12))


def handle(p, x, y, s=1.0):
    p.rrect((x - 40 * s, y - 120 * s, x + 40 * s, y + 160 * s), 30 * s, METAL)
    p.circle(x, y, 34 * s, "#e6edf5")
    p.rrect((x - 290 * s, y - 26 * s, x + 10 * s, y + 26 * s), 26 * s, "#e6edf5")
    p.rrect((x - 290 * s, y - 26 * s, x + 10 * s, y - 10 * s), 10 * s, WHITE)
    p.circle(x, y + 100 * s, 14 * s, "#7a8494")


def hand(p, tip_x, tip_y, s=1.0, from_left=True):
    """Zeigefinger zeigt nach rechts, Fingerspitze bei (tip_x, tip_y)."""
    d = 1 if from_left else -1
    p.rrect((tip_x - d * 900 * s if d > 0 else tip_x + 330 * s, tip_y - 30 * s,
             tip_x - d * 330 * s if d > 0 else tip_x + 900 * s, tip_y + 230 * s), 90 * s, mix(SKIN, "#000000", 0.08))
    p.rrect((tip_x - 360 * s, tip_y - 40 * s, tip_x - 100 * s, tip_y + 200 * s), 80 * s, SKIN)
    p.rrect((tip_x - 200 * s, tip_y - 34 * s, tip_x, tip_y + 34 * s), 34 * s, SKIN)
    p.ellipse((tip_x - 50 * s, tip_y - 22 * s, tip_x - 6 * s, tip_y + 18 * s), "#ffe0d4")
    for i in range(3):
        y = tip_y + 50 * s + i * 46 * s
        p.rrect((tip_x - 260 * s, y, tip_x - 80 * s, y + 40 * s), 20 * s, mix(SKIN, "#c0806a", 0.25))


def bolt(p, x0, y0, x1, y1, t, w=10, col=ZAP, seed=0):
    r = random.Random(int(t * 30) + seed)
    pts = [(x0, y0)]
    n = 7
    for i in range(1, n):
        f = i / n
        pts.append((lerp(x0, x1, f) + r.uniform(-18, 18), lerp(y0, y1, f) + r.uniform(-30, 30)))
    pts.append((x1, y1))
    p.line(pts, col, w * 1.8)
    p.line(pts, WHITE, w * 0.7)


# ------------------------------------------------------------ Szenen
def zap_scene(t, hit=0.55, label=True, tool=None):
    zap = hit <= t < hit + 0.5
    cv = canvas(FLASH if zap and int(t * 20) % 2 == 0 else ROOM)
    p = Pen(cv)
    door(p)
    hx, hy = 800, 1250
    handle(p, hx, hy, 1.1)
    tip = lerp(80, 470, ease_out(prog(t, 0.0, hit)))
    if t > hit:
        tip = 470 - 120 * ease_out(prog(t, hit, hit + 0.3))
    hand(p, tip, 1250, 1.0)
    if zap:
        bolt(p, tip + 6, 1250, 510, 1240, t, 9)
        place(cv, glow(130, ZAP, 0.9), 500, 1245)
    if label and t > hit:
        place(cv, text_sprite("*AUTSCH!*", 150, hl=GOLD), 540, 860, ease_out_back(prog(t, hit, hit + 0.3)))
    return cv, (16 * (1 - prog(t, hit, hit + 0.6)) if t > hit else 0)


def s1_hook(t):
    cv, sh = zap_scene(t, 0.5)
    return punch(cv, t, 0.5, 1.12, sh)


def s2_winter(t):
    cv = canvas(ROOM)
    p = Pen(cv)
    door(p)
    handle(p, 800, 1250, 1.1)
    # Schneeflocke + Kalender
    k = ease_out_back(prog(t, 0.1, 0.45))
    if k > 0.02:
        x, y, r = 300, 1050, 150 * k
        for i in range(6):
            a = i * math.pi / 3 + t * 0.4
            p.line([(x, y), (x + r * math.cos(a), y + r * math.sin(a))], WHITE, 12)
    if t > 0.9:
        place(cv, text_sprite("?", 220, color=GOLD), 300, 1450, ease_out_back(prog(t, 0.9, 1.3)))
    pill(cv, "vor allem im Winter", 540, 1780, WHITE, scale=ease_out_back(prog(t, 0.4, 0.75)), size=50)
    return punch(cv, t)


def shoe(p, x, y, s=1.0):
    p.rrect((x - 160 * s, y - 120 * s, x + 60 * s, y), 50 * s, "#3a4a6a")
    p.rrect((x - 170 * s, y - 60 * s, x + 170 * s, y), 40 * s, "#4a5a80")
    p.rrect((x - 175 * s, y - 14 * s, x + 175 * s, y + 10 * s), 10 * s, "#e8e8e8")
    p.rrect((x - 150 * s, y - 360 * s, x - 10 * s, y - 100 * s), 40 * s, "#2a3450")


def s3_teppich(t):
    cv = canvas(ROOM)
    p = Pen(cv)
    p.rrect((-20, 1420, 1100, 1960), 0, CARPET)
    for i in range(40):
        x = (i * 53) % 1100
        p.line([(x, 1440 + (i * 37) % 400), (x + 6, 1460 + (i * 37) % 400)], mix(CARPET, WHITE, 0.2), 5)
    step = (t * 1.6) % 1.0
    lift = math.sin(step * math.pi) * 120
    sx = 540 + 140 * math.sin(t * 3.2)
    shoe(p, sx, 1430 - lift, 1.3)
    n = int(len(CHARGES) * prog(t, 0.6, 3.2))
    for i, (u, v, ph) in enumerate(CHARGES[:n]):
        a = prog(t, 0.6 + i * 0.08, 1.0 + i * 0.08)
        x = lerp(200 + u * 680, sx - 120 + v * 200, ease_out(a))
        y = lerp(1700, 1300 - lift - v * 300, ease_out(a))
        minus(cv, x, y, 0.9)
    pill(cv, "Reibung sammelt Ladung", 540, 860, ZAP, scale=ease_out_back(prog(t, 0.4, 0.75)), size=48)
    return punch(cv, t)


def person(p, x, y, s=1.0, col="#e6e1f5"):
    p.circle(x, y - 520 * s, 80 * s, col)
    p.rrect((x - 110 * s, y - 430 * s, x + 110 * s, y - 120 * s), 60 * s, col)
    p.rrect((x - 100 * s, y - 150 * s, x - 20 * s, y), 36 * s, col)
    p.rrect((x + 20 * s, y - 150 * s, x + 100 * s, y), 36 * s, col)


def s4_akku(t):
    cv = canvas(ROOM)
    p = Pen(cv)
    person(p, 380, 1720, 1.4)
    k = ease_in_out(prog(t, 0.3, 2.6))
    for i, (u, v, ph) in enumerate(CHARGES):
        if ph < k:
            minus(cv, 380 + (u - 0.5) * 260, 1060 + v * 600 + 8 * math.sin(t * 6 + i), 0.8)
    # Akku-Anzeige
    bx, by = 820, 1250
    p.rrect((bx - 90, by - 300, bx + 90, by + 300), 30, None, WHITE, 10)
    p.rrect((bx - 40, by - 340, bx + 40, by - 300), 10, WHITE)
    lvl = by + 280 - 560 * k
    p.rrect((bx - 70, lvl, bx + 70, by + 280), 20, ZAP if k < 0.9 else GOLD)
    if k > 0.9:
        pill(cv, "mehrere tausend Volt!", 540, 1800, GOLD, scale=ease_out_back(prog(t, 2.4, 2.75)), size=50)
    return punch(cv, t)


def s5_entladung(t):
    hit = 1.1
    zap = hit <= t < hit + 0.6
    cv = canvas(FLASH if zap and int(t * 20) % 2 == 0 else ROOM)
    p = Pen(cv)
    door(p)
    handle(p, 800, 1250, 1.1)
    tip = lerp(200, 470, ease_out(prog(t, 0.0, hit)))
    hand(p, tip, 1250, 1.0)
    # Ladungen sammeln sich an der Fingerspitze
    for i, (u, v, ph) in enumerate(CHARGES[:14]):
        f = ease_in_out(prog(t, 0.2, hit))
        x = lerp(tip - 500 + u * 300, tip - 30, f)
        y = lerp(1180 + v * 200, 1250, f)
        if t < hit:
            minus(cv, x, y, 0.8)
    if zap:
        bolt(p, tip + 6, 1250, 510, 1240, t, 11)
        place(cv, glow(150, ZAP, 1.0), 500, 1245)
        for i in range(6):
            minus(cv, lerp(tip, 560, (t - hit) / 0.6 + i * 0.1), 1250 + (i - 3) * 14, 0.7)
    if t > hit:
        place(cv, text_sprite("*ZACK!*", 150, hl=ZAP), 540, 860, ease_out_back(prog(t, hit, hit + 0.3)))
    sh = 14 * (1 - prog(t, hit, hit + 0.6)) if t > hit else 0
    return punch(cv, t, shake=sh)


def s6_trocken(t):
    cv = canvas(ROOM)
    p = Pen(cv)
    p.line([(540, 760), (540, 1760)], "#ffffff33", 4)
    # links: trockene Heizungsluft, Ladung bleibt
    p.rrect((90, 1500, 470, 1720), 30, "#e9e4f4")
    for i in range(6):
        p.rrect((110 + i * 60, 1520, 150 + i * 60, 1700), 18, "#d0c9e2")
    for i in range(3):
        u = (t * 0.7 + i / 3) % 1.0
        p.line([(180 + i * 100 + 12 * math.sin(t * 4 + i), 1470 - u * 260 - v * 60) for v in [j / 6 for j in range(7)]],
               mix("#241444", ORANGE, (1 - u)), 7)
    for i in range(8):
        minus(cv, 180 + (i % 4) * 70, 1000 + (i // 4) * 90 + 6 * math.sin(t * 5 + i), 0.9)
    pill(cv, "trocken", 280, 860, ORANGE, scale=ease_out_back(prog(t, 0.3, 0.6)), size=50, fg=WHITE)
    # rechts: feuchte Luft leitet ab
    if t > 1.2:
        for x, y, ph in DROPS:
            p.ellipse((x - 9, y - 14, x + 9, y + 14), "#7fc8ff")
        for i in range(8):
            u = (t * 0.5 + i / 8) % 1.0
            minus(cv, 640 + (i % 4) * 90, lerp(1000, 1700, u), 0.9 * (1 - u) + 0.1, col=mix(ZAP, "#30195a", u))
        pill(cv, "feucht", 800, 860, BLUE, scale=ease_out_back(prog(t, 1.2, 1.5)), size=50, fg=WHITE)
    return punch(cv, t)


def s7_harmlos(t):
    cv = canvas(ROOM)
    p = Pen(cv)
    k = ease_out_back(prog(t, 0.2, 0.55))
    if k > 0.02:
        p.circle(540, 1150, 220 * k, ZAP)
        bolt(p, 500, 1030, 580, 1270, 0.3, 14, col=GOLD, seed=3)
    check(p, 760, 1330, 90, ease_out_back(prog(t, 0.9, 1.25)))
    pill(cv, "winziger Strom = ungefährlich", 540, 1650, GREEN, scale=ease_out_back(prog(t, 1.0, 1.35)),
         fg=WHITE, size=46)
    return punch(cv, t)


def key(p, tip_x, tip_y, s=1.0):
    p.circle(tip_x - 260 * s, tip_y, 70 * s, "#d9b44a")
    p.circle(tip_x - 260 * s, tip_y, 26 * s, ROOM[1][1])
    p.rrect((tip_x - 200 * s, tip_y - 18 * s, tip_x, tip_y + 18 * s), 8 * s, "#d9b44a")
    for i in range(3):
        p.rrect((tip_x - 90 * s + i * 34 * s, tip_y + 10 * s, tip_x - 66 * s + i * 34 * s, tip_y + 44 * s), 4 * s,
                "#d9b44a")


def s8_schluessel(t):
    hit = 1.3
    zap = hit <= t < hit + 0.5
    cv = canvas(ROOM)
    p = Pen(cv)
    door(p)
    handle(p, 800, 1250, 1.1)
    tip = lerp(250, 500, ease_out(prog(t, 0.2, hit)))
    key(p, tip, 1250, 1.0)
    hand(p, tip - 230, 1290, 0.8)
    if zap:
        bolt(p, tip, 1250, 515, 1240, t, 7)
        place(cv, glow(90, ZAP, 0.8), 512, 1245)
    if t > hit + 0.4:
        check(p, 300, 1520, 80, ease_out_back(prog(t, hit + 0.4, hit + 0.75)))
        pill(cv, "nichts gespürt!", 540, 1700, GREEN, scale=ease_out_back(prog(t, hit + 0.5, hit + 0.85)),
             fg=WHITE, size=54)
    pill(cv, "Trick: Schlüssel", 540, 860, GOLD, scale=ease_out_back(prog(t, 0.1, 0.45)), size=54)
    return punch(cv, t)


def s9_ende(t):
    cv = canvas(ROOM)
    p = Pen(cv)
    door(p)
    handle(p, 800, 1250, 1.1)
    hand(p, lerp(80, 400, ease_out(prog(t, 0.0, 0.8))), 1250, 1.0)
    pill(cv, "Passiert dir das auch?", 540, 1700, GOLD, scale=ease_out_back(prog(t, 0.3, 0.65)), size=50)
    return punch(cv, t)


SCENES = [
    (2.2, s1_hook, [(0.0, "Autsch! Schon wieder ein Schlag an der Türklinke?")]),
    (2.4, s2_winter, [(0.1, "Das passiert vor allem im Winter. Warum?")]),
    (3.6, s3_teppich, [(0.1, "Beim Laufen reiben deine Schuhe am Teppich. Dabei sammelst du winzige Ladungen ein.")]),
    (3.0, s4_akku, [(0.1, "Du lädst dich auf wie ein Akku – auf mehrere tausend Volt!")]),
    (3.0, s5_entladung, [(0.1, "Fasst du Metall an, springt alles auf einmal über. Zack – ein Mini-Blitz.")]),
    (4.4, s6_trocken, [(0.1, "Und warum im Winter? Heizungsluft ist sehr trocken. Feuchte Luft würde die Ladung langsam ableiten.")]),
    (2.6, s7_harmlos, [(0.1, "Keine Sorge: Der Strom ist winzig, also ungefährlich.")]),
    (4.2, s8_schluessel, [(0.1, "Trick: Fass die Klinke zuerst mit einem Schlüssel an. Dann springt der Funke darauf – und du spürst nichts.")]),
    (3.0, s9_ende, [(0.1, "Hättest du es gewusst? Folge für mehr: Warum eigentlich?")]),
]


def _sfx():
    starts = [sum(d for d, _, _ in SCENES[:i]) for i in range(len(SCENES))]
    out = [(s, "whoosh", 0.35) for s in starts[1:]]
    out += [(starts[0] + 0.5, "stamp", 0.7),
            (starts[1] + 0.9, "pop", 0.45),
            (starts[2] + 0.4, "pop", 0.4),
            (starts[3] + 2.4, "ding", 0.45),
            (starts[4] + 1.1, "stamp", 0.7),
            (starts[5] + 1.2, "pop", 0.4),
            (starts[6] + 0.9, "ding", 0.45),
            (starts[7] + 1.3, "pop", 0.45), (starts[7] + 1.7, "ding", 0.45),
            (starts[8] + 0.3, "pop", 0.5)]
    return out


VIDEO = Video(SCENES, sfx=_sfx())
VIDEO.overlay = word_captions(VIDEO, y=520)

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=0.6)
