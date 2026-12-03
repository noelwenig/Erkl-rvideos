"""Folge 19: Warum ist ein Fußballtor genau 7,32 m breit?  (9:16, ~42 s)

Rendern:   python3 videos/19_fussballtor.py            (ElevenLabs, Stimme Brian, ausdrucksstark, 12 % schneller)
Vorschau:  python3 videos/19_fussballtor.py --stills

Hook: Flutlicht-Stadion, Ball knallt ab Bild 1 an den Pfosten (Wackeln), Maßband zeigt „7,32 m ?“.
Ende: eingeblendete Kommentar-Frage, Loop zum Anfangsbild.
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
                       ease_out_back, glow, lerp, mix, place, prog, text_sprite)

tts.TEMPO = 1.12
tts.VOICE_SETTINGS = {"stability": 0.3, "similarity_boost": 0.8, "style": 0.5, "use_speaker_boost": True}

STADIUM = ((0, "#060a1c"), (0.45, "#101a3a"), (0.62, "#1a2650"), (0.63, "#2f7d32"), (1, "#256a28"))
PITCH = ((0, "#2f8a35"), (1, "#277a2c"))
SEPIA = ((0, "#3b2a1a"), (0.6, "#5a4128"), (1, "#2e2014"))
GOLD = "#FFD23F"
RED = "#e63946"
BLUE = "#3a6fd8"
WHITE = "#ffffff"
INK = "#0b1230"

rng = random.Random(19)
CROWD = [(rng.uniform(0, 1080), rng.uniform(1020, 1180), rng.choice(["#ff6b6b", "#ffffff", "#4f9cf0", "#ffd36b",
                                                                        "#7a86a8"])) for _ in range(420)]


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


# ------------------------------------------------------------ Stadion + Tor (Frontansicht)
GL, GR_, GB, GT = 140, 940, 1520, 1253   # Pfosten links/rechts, Boden, Latte (8 Yards : 8 Fuß = 3 : 1)


def stadium(t):
    cv = canvas(STADIUM)
    p = Pen(cv)
    for x in (120, 960):
        place(cv, glow(300, "#fff6d8", 0.35), x, 760)
        p.rrect((x - 70, 720, x + 70, 790), 12, "#e8ecf4")
        p.line([(x, 790), (x, 1020)], "#3a4260", 10)
    for x, y, col in CROWD:
        p.circle(x, y + 3 * math.sin(t * 6 + x), 6, mix("#101a3a", col, 0.55))
    for i in range(8):
        y0 = 1210 + i * 90
        if i % 2 == 0:
            p.poly([(0, y0), (1080, y0), (1080, y0 + 90), (0, y0 + 90)], "#2a7a2e")
    return cv


def goal(p, latte=1.0, band=0.0, t=0.0, net=True):
    if net:
        for i in range(17):
            x = GL + i * (GR_ - GL) / 16
            p.line([(x, GT), (x + (540 - x) * 0.08, GB - 40)], "#ffffff55", 2, caps=False)
        for j in range(7):
            y = GT + j * (GB - 40 - GT) / 6
            p.line([(GL + 10, y), (GR_ - 10, y)], "#ffffff55", 2, caps=False)
    p.rrect((GL - 12, GT - 12, GL + 12, GB), 6, WHITE)
    p.rrect((GR_ - 12, GT - 12, GR_ + 12, GB), 6, WHITE)
    if band > 0 and latte < 1:
        pts = [(lerp(GL, GR_, u), GT + 14 * math.sin(u * 12 + t * 8) * (1 - latte) + 20 * math.sin(u * math.pi))
               for u in [i / 30 for i in range(31)]]
        p.line(pts[:max(2, int(31 * band))], "#f3ead8", 8)
    if latte > 0:
        p.rrect((GL - 12, GT - 12, lerp(GL, GR_, min(1, latte)) + 12, GT + 12), 6, WHITE)
    p.line([(0, GB), (1080, GB)], "#ffffffaa", 6, caps=False)


def ball(p, x, y, r=30, rot=0.0):
    p.circle(x, y, r, WHITE, "#1a1a1a", 3)
    for k in range(5):
        a = rot + k * 2 * math.pi / 5
        p.circle(x + r * 0.55 * math.cos(a), y + r * 0.55 * math.sin(a), r * 0.22, "#1a1a1a")
    p.circle(x, y, r * 0.25, "#1a1a1a")


def tape(cv, p, k, y=1180, label="7,32 m"):
    if k <= 0:
        return
    x1 = lerp(GL, GR_, k)
    p.rrect((GL, y - 22, x1, y + 22), 6, GOLD)
    for i in range(int((x1 - GL) / 25) + 1):
        x = GL + i * 25
        p.line([(x, y - 22), (x, y - (6 if i % 4 else -6))], INK, 3, caps=False)
    if k > 0.98:
        place(cv, text_sprite(f"*{label}*", 110, hl=GOLD), 540, y - 120)


# ------------------------------------------------------------ 1 Einstieg (Hook)
def s1_einstieg(t):
    cv = stadium(t)
    p = Pen(cv)
    goal(p, t=t)
    hit = 0.6
    if t < hit:
        u = t / hit
        bx, by = lerp(760, GR_ - 30, u), lerp(1900, GB - 170, u)
        ball(p, bx, by, lerp(60, 34, u), t * 12)
    else:
        u = prog(t, hit, hit + 1.0)
        bx, by = GR_ - 30 + 380 * u, GB - 170 - 260 * math.sin(u * math.pi * 0.8)
        ball(p, bx, by, 34, t * 14)
        k = 1 - prog(t, hit, hit + 0.3)
        if k > 0:
            place(cv, glow(110, "#ffffff", 0.9 * k), GR_, GB - 170)
            place(cv, text_sprite("PENG!", 80, color=WHITE), GR_ - 120, GB - 330, 1, k)
    tape(cv, p, ease_out(prog(t, 1.0, 1.8)))
    if t > 2.0:
        place(cv, text_sprite("?", 180, color=WHITE), 900, 900, ease_out_back(prog(t, 2.0, 2.4)))
    cv = cam(cv, t, z0=1.12, shake_at=hit, shake_dur=0.6)
    caption(cv, t, -1, 9, "Warum genau *7,32 Meter*?", 470, size=100)
    return cv


# ------------------------------------------------------------ 2 England 1863
def england_flag(p, x, y, w, h):
    p.rrect((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 8, WHITE)
    p.rrect((x - w / 2, y - h * 0.1, x + w / 2, y + h * 0.1), 0, RED)
    p.rrect((x - w * 0.07, y - h / 2, x + w * 0.07, y + h / 2), 0, RED)


def s2_england(t):
    cv = canvas(SEPIA)
    p = Pen(cv)
    k = ease_out_back(prog(t, 0.2, 0.6))
    bx, by = 540, 1250
    p.rrect((bx - 330 * k, by - 300 * k, bx + 330 * k, by + 300 * k), 20, "#e8d2a8")
    p.line([(bx, by - 290 * k), (bx, by + 290 * k)], "#b89a6a", 5)
    for i in range(8):
        y = by - 220 * k + i * 60 * k
        p.line([(bx - 290 * k, y), (bx - 30 * k, y)], "#b89a6a", 4, caps=False)
        p.line([(bx + 30 * k, y), (bx + 290 * k, y)], "#b89a6a", 4, caps=False)
    place(cv, text_sprite("Laws of the Game", 40, color="#5a4128", stroke=0, weight="bold"), bx, by - 260 * k, k)
    place(cv, text_sprite("*1863*", 140, hl=GOLD), 540, 820, ease_out_back(prog(t, 0.6, 1.0)))
    if t > 1.4:
        england_flag(p, 540, 1700, 260 * ease_out_back(prog(t, 1.4, 1.8)), 160 * ease_out_back(prog(t, 1.4, 1.8)))
    caption(cv, t, 0.2, 9, "Die Antwort: *England*!", 470, size=104)
    return cv


# ------------------------------------------------------------ 3 Yards + Fuß
def s3_einheiten(t):
    cv = canvas(PITCH)
    p = Pen(cv)
    k = ease_out(prog(t, 0.3, 1.0))
    x0, y0, w = 140, 900, 800 * k
    p.rrect((x0, y0 - 50, x0 + w, y0 + 50), 10, GOLD)
    for i in range(int(w / 22)):
        x = x0 + i * 22
        p.line([(x, y0 - 50), (x, y0 - (20 if i % 4 else 0))], INK, 3, caps=False)
    if k > 0.98:
        pill(cv, "1 Yard = 91,4 cm", 540, y0 + 110, WHITE, size=48)
    f = ease_out_back(prog(t, 1.6, 2.0))
    if f > 0:
        fx, fy = 540, 1450
        p.ellipse((fx - 80 * f, fy - 150 * f, fx + 80 * f, fy + 110 * f), "#f2e6d0")
        for i, (dx, dy, r) in enumerate(((-55, -190, 22), (-20, -205, 20), (15, -205, 19), (45, -195, 17),
                                         (70, -175, 14))):
            p.circle(fx + dx * f, fy + dy * f, r * f, "#f2e6d0")
        pill(cv, "1 Fuß = 30,5 cm", 540, 1700, WHITE, scale=f, size=48)
    caption(cv, t, 0.2, 9, "In England: *Yards* und *Fuß*", 470, size=100)
    return cv


# ------------------------------------------------------------ 4 8 × 8
def s4_acht(t):
    cv = stadium(t)
    p = Pen(cv)
    goal(p, net=False)
    bw = (GR_ - GL) / 8
    for i in range(8):
        k = ease_out_back(prog(t, 0.3 + i * 0.18, 0.55 + i * 0.18))
        if k <= 0:
            continue
        x = GL + i * bw
        p.rrect((x + 4, GB - 60 * k, x + bw - 4, GB), 6, RED if i % 2 == 0 else BLUE)
        place(cv, text_sprite(str(i + 1), 34, color=WHITE, stroke=0), x + bw / 2, GB - 30, k)
    fh = (GB - GT) / 8
    for i in range(8):
        k = ease_out_back(prog(t, 2.2 + i * 0.12, 2.45 + i * 0.12))
        if k <= 0:
            continue
        y = GB - (i + 1) * fh
        p.rrect((GL + 20, y + 3, GL + 20 + 70 * k, y + fh - 3), 4, GOLD if i % 2 == 0 else "#ffb347")
    if t > 1.8:
        pill(cv, "8 Yards = 7,32 m", 540, 1660, WHITE, scale=ease_out_back(prog(t, 1.8, 2.15)), size=50)
    if t > 3.4:
        pill(cv, "8 Fuß = 2,44 m", 540, 1780, GOLD, scale=ease_out_back(prog(t, 3.4, 3.75)), size=50)
    caption(cv, t, 0.2, 9, "*8 Yards* breit, *8 Fuß* hoch", 470, size=100)
    return cv


# ------------------------------------------------------------ 5 Erst ein Band, dann die Latte
def s5_latte(t):
    cv = stadium(t)
    p = Pen(cv)
    band = ease_out(prog(t, 1.4, 2.4))
    latte = ease_in_out(prog(t, 3.4, 4.4))
    goal(p, latte=latte, band=band, t=t, net=False)
    year = "1863" if t < 1.4 else ("1866" if t < 3.4 else "später")
    pill(cv, year, 540, 900, "#e8d2a8", size=60)
    if t < 1.4:
        pill(cv, "keine Latte!", 540, 1700, RED, scale=ease_out_back(prog(t, 0.4, 0.75)), fg=WHITE, size=50)
    elif t < 3.4:
        pill(cv, "ein Band", 540, 1700, "#f3ead8", scale=ease_out_back(prog(t, 1.6, 1.95)), size=50)
    else:
        pill(cv, "die Latte", 540, 1700, WHITE, scale=ease_out_back(prog(t, 3.6, 3.95)), size=50)
    caption(cv, t, 0.2, 9, "Am Anfang: *keine Latte*", 470, size=104)
    return cv


# ------------------------------------------------------------ Draufsicht Strafraum
YD = 40
GLINE = 640
CXP = 540


def pitch_top(p, hl=None):
    """Strafraum von oben; hl: Menge hervorzuhebender Linien {'box', 'six'}."""
    hl = hl or set()
    for i in range(10):
        y = GLINE + i * 120
        if i % 2 == 0:
            p.poly([(0, y), (1080, y), (1080, y + 120), (0, y + 120)], "#2a7a2e")
    p.line([(0, GLINE), (1080, GLINE)], WHITE, 6, caps=False)
    w44, w20 = 44 * YD / 2, 20 * YD / 2
    box = [(CXP - w44, GLINE), (CXP - w44, GLINE + 18 * YD), (CXP + w44, GLINE + 18 * YD), (CXP + w44, GLINE)]
    six = [(CXP - w20, GLINE), (CXP - w20, GLINE + 6 * YD), (CXP + w20, GLINE + 6 * YD), (CXP + w20, GLINE)]
    p.line(box, GOLD if "box" in hl else WHITE, 12 if "box" in hl else 6, caps=False)
    p.line(six, GOLD if "six" in hl else WHITE, 12 if "six" in hl else 6, caps=False)
    p.rrect((CXP - 4 * YD, GLINE - 40, CXP + 4 * YD, GLINE), 4, "#e8ecf4")
    p.circle(CXP, GLINE + 12 * YD, 9, WHITE)


def s6_elfmeter(t):
    cv = canvas(PITCH)
    p = Pen(cv)
    pitch_top(p)
    n = min(12, int(prog(t, 0.4, 3.2) * 12) + (1 if t > 0.4 else 0))
    for i in range(n):
        y = GLINE + (i + 0.5) * YD
        p.ellipse((CXP - 90 - 18, y - 12, CXP - 90 + 18, y + 12), GOLD if i % 2 else "#ffe9a0")
    if n:
        place(cv, text_sprite(f"*{n}*", 90, hl=GOLD), CXP - 220, GLINE + n * YD)
    if t > 3.2:
        ball(p, CXP, GLINE + 12 * YD, 30, 0)
        pill(cv, "12 Yards ≈ 11 m", 540, 1700, WHITE, scale=ease_out_back(prog(t, 3.2, 3.55)), size=54)
    caption(cv, t, 0.2, 9, "Elfmeter = eigentlich *12 Yards*", 470, size=98)
    return cv


def s7_strafraum(t):
    cv = canvas(PITCH)
    p = Pen(cv)
    hl = set()
    if t > 0.3:
        hl.add("box")
    if t > 1.8:
        hl.add("six")
    pitch_top(p, hl)
    if t > 0.3:
        pill(cv, "Sechzehner = 18 Yards", 540, GLINE + 18 * YD + 80, GOLD, scale=ease_out_back(prog(t, 0.3, 0.65)),
             size=50)
    if t > 1.8:
        pill(cv, "Fünfer = 6 Yards", 540, GLINE + 6 * YD + 70, GOLD, scale=ease_out_back(prog(t, 1.8, 2.15)), size=50)
    caption(cv, t, 0.2, 9, "*Sechzehner* & *Fünfer*: auch Yards!", 470, size=94)
    return cv


# ------------------------------------------------------------ 8 Freistoß-Mauer
def s8_mauer(t):
    cv = canvas(PITCH)
    p = Pen(cv)
    for i in range(10):
        y = 640 + i * 130
        if i % 2 == 0:
            p.poly([(0, y), (1080, y), (1080, y + 130), (0, y + 130)], "#2a7a2e")
    by, wy = 1640, 1140
    ball(p, 540, by, 40, 0)
    for i in range(4):
        x = 330 + i * 120
        p.circle(x, wy - 60, 42, "#f6c9a8")
        p.rrect((x - 52, wy - 20, x + 52, wy + 90), 26, RED)
    k = ease_out(prog(t, 0.6, 2.0))
    if k > 0:
        y1 = lerp(by - 40, wy + 100, k)
        p.line([(820, by - 40), (820, y1)], GOLD, 8)
        p.line([(790, by - 40), (850, by - 40)], GOLD, 6)
        if k > 0.98:
            p.line([(790, wy + 100), (850, wy + 100)], GOLD, 6)
            place(cv, text_sprite("*9,15 m*", 80, hl=GOLD), 820, (by + wy) / 2 - 40)
            pill(cv, "= 10 Yards", 820, (by + wy) / 2 + 50, WHITE, scale=ease_out_back(prog(t, 2.2, 2.55)), size=48)
    caption(cv, t, 0.2, 9, "Mauer-Abstand: genau *10 Yards*", 470, size=96)
    return cv


# ------------------------------------------------------------ 9 Ende (Loop + Kommentar-Frage)
def s9_ende(t):
    cv = stadium(t)
    p = Pen(cv)
    goal(p, t=t)
    ball(p, 760, 1900, 60, 0)
    caption(cv, t, 0.1, 9, "Hättest du's *gewusst*?", 430, size=100)
    caption(cv, t, 1.4, 9, "Folge für mehr *Warum eigentlich?*", 640, size=62)
    if t > 0.6:
        pill(cv, "Wusstest du das? Schreib's in die Kommentare!", 540, 800, GOLD,
             scale=ease_out_back(prog(t, 0.6, 0.95)), size=40)
    return cv


VIDEO = Video([
    (3.6, s1_einstieg, [(0.0, "Ein Fußballtor ist genau 7,32 Meter breit. Wer denkt sich so eine krumme Zahl aus?")]),
    (4.6, s2_england, [(0.2, "Die Antwort: die Engländer! Dort wurden 1863 die ersten Fußballregeln aufgeschrieben.")]),
    (4.4, s3_einheiten, [(0.2, "Und in England misst man nicht in Metern, sondern in Yards und Fuß.")]),
    (6.0, s4_acht, [(0.2, "Das Tor ist acht Yards breit – umgerechnet 7,32 Meter. Und acht Fuß hoch – 2,44 Meter.")]),
    (6.0, s5_latte, [(0.2, "Am Anfang gab es übrigens gar keine Latte. Erst spannte man ein Band – daraus wurde später die Latte.")]),
    (5.2, s6_elfmeter, [(0.2, "Und es geht weiter: Der Elfmeterpunkt liegt eigentlich zwölf Yards vor dem Tor – rund elf Meter.")]),
    (4.0, s7_strafraum, [(0.2, "Der Sechzehner sind 18 Yards, der Fünfer 6 Yards.")]),
    (4.4, s8_mauer, [(0.2, "Und die 9,15 Meter bis zur Mauer? Genau zehn Yards.")]),
    (3.2, s9_ende, [(0.2, "Hättest du es gewusst?"),
                    (1.5, "Folge für mehr: Warum eigentlich?")]),
])

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=2.4)
