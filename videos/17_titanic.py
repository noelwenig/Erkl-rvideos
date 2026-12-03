"""Folge 17: Warum hat man die Titanic nie vom Meeresgrund geborgen?  (9:16, ~48 s)

Rendern:   python3 videos/17_titanic.py            (ElevenLabs, Stimme Brian, ausdrucksstark, 12 % schneller)
Vorschau:  python3 videos/17_titanic.py --stills

Hook: Abtauchen ab Bild 1, Tiefenmesser rast, rostiger Bug taucht im Scheinwerferkegel auf (Wackeln).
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
tts.VOICE_SETTINGS = {"stability": 0.3, "similarity_boost": 0.8, "style": 0.5, "use_speaker_boost": True}

SHALLOW = ((0, "#1d6fa8"), (0.5, "#134f80"), (1, "#0b3358"))
DEEP = ((0, "#04101f"), (0.5, "#020a14"), (1, "#01050b"))
SECTION = ((0, "#3a9fd6"), (0.15, "#1d6fa8"), (0.45, "#0b2a50"), (1, "#020812"))
RUST = "#8a4524"
RUST_D = "#5e2c16"
MUD = "#3a3328"
GOLD = "#FFD23F"
WARM = "#ffd9a0"
RED = "#ff4d5e"
INK = "#06101f"

rng = random.Random(17)
SNOW = [(rng.uniform(0, 1080), rng.uniform(0, 1), rng.uniform(2, 5)) for _ in range(80)]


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


def cam(cv, t, z0=1.0, zoom_dur=0.7, shake_at=None, shake_dur=0.7, amp=14):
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
    a = canvas(SHALLOW)
    return a if d <= 0.01 else Image.blend(a, canvas(DEEP), min(1.0, d))


def snow(p, t, speed=60, a=0.6, bg="#020a14"):
    for x, ph, r in SNOW:
        y = (ph * 1920 + t * speed) % 1920
        p.circle(x + 10 * math.sin(t + ph * 9), y, r, mix(bg, "#9fb8cc", a))


def spotlight(cv, x, y, a=1.0):
    faded(cv, 0.22 * a, lambda lp: lp.poly([(x - 30, -20), (x + 30, -20), (x + 520, 1940), (x - 520, 1940)], WARM))


# ------------------------------------------------------------ Bug der Titanic
def bow(cv, a=1.0, decay=0.0, t=0.0):
    """Rostiger Bug (Seitenansicht, Spitze links). decay 0..1 = Zerfall."""
    if a <= 0.02:
        return
    lay, p = layer()
    hull = [(140, 1000), (1100, 1080), (1100, 1720), (440, 1640), (250, 1420)]
    p.poly(hull, RUST)
    p.poly([(140, 1000), (1100, 1080), (1100, 1120), (150, 1040)], RUST_D)
    # Reling
    for i in range(16):
        x = 170 + i * 58
        y = 1000 + (x - 140) * 80 / 960
        p.line([(x, y), (x, y - 60)], "#6b4a3a", 5)
    p.line([(150, 940), (1100, 1020)], "#6b4a3a", 6, caps=False)
    # Bullaugen
    for i in range(9):
        x = 420 + i * 72
        p.circle(x, 1180 + (x - 140) * 80 / 960, 14, "#2a1508")
    # Ankerkasten
    p.rrect((300, 1180, 360, 1250), 10, RUST_D)
    # Rostzapfen
    for i in range(30):
        x = 160 + i * 31
        y = 1000 + (x - 140) * 80 / 960 + 40
        ln = 30 + (i * 37) % 50
        p.poly([(x - 8, y), (x + 8, y), (x, y + ln)], "#a0562e")
    if decay > 0:
        r = random.Random(3)
        for _ in range(int(160 * decay)):
            x, y = r.uniform(150, 1100), r.uniform(980, 1700)
            rr = r.uniform(20, 70) * decay
            p.circle(x, y, rr, (0, 0, 0, 0))
    if a < 0.999:
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    cv.alpha_composite(lay)


def seafloor(p, y=1660):
    pts = [(x, y + 20 * math.sin(x / 110) + 10 * math.sin(x / 37)) for x in range(0, 1101, 30)]
    p.poly(pts + [(1080, 1920), (0, 1920)], MUD)


# ------------------------------------------------------------ 1 Einstieg (Hook)
def s1_einstieg(t):
    d = ease_in_out(prog(t, 0.0, 2.0))
    cv = water(d)
    p = Pen(cv)
    snow(p, t, 260 * (1 - 0.6 * d), a=0.3 + 0.6 * d, bg=mix(SHALLOW[1][1], "#020a14", d))
    depth = int(3800 * ease_in_out(prog(t, 0.0, 2.0)))
    reveal = ease_in_out(prog(t, 1.5, 2.8))
    spotlight(cv, 540, 0, reveal)
    if reveal > 0:
        seafloor(p)
    bow(cv, reveal, t=t)
    pill(cv, f"Tiefe: {depth:,} m".replace(",", "."), 230, 760, "#ffffff", size=44)
    cv = cam(cv, t, z0=1.12, shake_at=2.0, shake_dur=0.8)
    caption(cv, t, -1, 9, "Warum holt die *Titanic* keiner hoch?", 470, size=92)
    return cv


# ------------------------------------------------------------ 2 Tiefe + Druck
def s2_tiefe(t):
    cv = canvas(SECTION)
    p = Pen(cv)
    top, bot = 660, 1700
    p.rrect((360, top - 30, 470, top), 8, "#ffffff")
    p.rrect((390, top - 60, 430, top - 30), 6, "#ff6b4a")
    p.line([(0, top), (1080, top)], "#cfefff", 5, caps=False)
    k = ease_in_out(prog(t, 0.3, 1.8))
    yb = lerp(top, bot, k)
    p.line([(160, top), (160, yb)], GOLD, 8)
    for i in range(1, 5):
        y = lerp(top, bot, i / 4)
        if y <= yb:
            p.line([(140, y), (180, y)], GOLD, 5)
            place(cv, text_sprite(f"{i * 950:,} m".replace(",", "."), 32, weight="bold", stroke=0, color="#ffe9a0"),
                  250, y)
    if k > 0.95:
        p.poly([(320, bot), (480, bot - 30), (520, bot + 10), (340, bot + 30)], RUST)
        place(cv, text_sprite("*3.800 m*", 70, hl=GOLD), 420, bot + 90)
    # Briefmarke mit Gewicht
    sx, sy = 800, 1250
    if t > 2.2:
        p.rrect((sx - 60, sy - 60, sx + 60, sy + 60), 6, "#ffffff")
        p.rrect((sx - 50, sy - 50, sx + 50, sy + 50), 4, "#ff8fa3")
        place(cv, text_sprite("1 cm²", 30, weight="bold", stroke=0, color=INK), sx, sy + 95)
        drop = ease_out_back(prog(t, 2.6, 3.2))
        wy = lerp(sy - 600, sy - 140, drop)
        p.poly([(sx - 110, wy + 80), (sx + 110, wy + 80), (sx + 80, wy - 70), (sx - 80, wy - 70)], "#3a4256")
        p.circle(sx, wy - 90, 26, None, "#3a4256", 12)
        place(cv, text_sprite("400 kg", 46, color="#ffffff", stroke=0), sx, wy + 10)
    caption(cv, t, 0.2, 9, "Fast *4 km* tief – riesiger *Druck*", 470, size=92)
    return cv


# ------------------------------------------------------------ 3 Titan (sachlich)
def s3_titan(t):
    cv = canvas(DEEP)
    p = Pen(cv)
    snow(p, t, 40, a=0.4)
    cx, cy = 540, 1180
    p.rrect((cx - 260, cy - 90, cx + 260, cy + 90), 90, "#c9ced8")
    p.circle(cx - 250, cy, 90, "#7c8aa0")
    p.circle(cx - 250, cy, 60, "#1a2a40")
    p.rrect((cx + 200, cy - 40, cx + 300, cy + 40), 12, "#9aa3b6")
    k = ease_in_out(prog(t, 0.8, 2.4))
    for i in range(12):
        a = 2 * math.pi * i / 12
        r0, r1 = 520 - 120 * k, 340 - 60 * k
        p.arrow(cx + r0 * math.cos(a), cy + r0 * 0.75 * math.sin(a), cx + r1 * math.cos(a), cy + r1 * 0.75 * math.sin(a),
                "#ff8a5a", 10, 26)
    place(cv, text_sprite("*2023*", 90, hl="#ffffff"), 540, 760)
    if t > 2.6:
        pill(cv, "Wasserdruck", 540, 1500, "#ffffff", scale=ease_out_back(prog(t, 2.6, 2.95)), size=46)
    caption(cv, t, 0.2, 9, "2023: Tauchboot *Titan* vom Druck zerdrückt", 470, size=86)
    return cv


# ------------------------------------------------------------ 4 Zwei Teile
DEBRIS = [(rng.uniform(320, 780), rng.uniform(1000, 1450), rng.uniform(4, 12)) for _ in range(70)]


def s4_zwei_teile(t):
    cv = canvas(((0, "#2a2a22"), (1, "#1c1c16")))
    p = Pen(cv)
    for x, y, r in DEBRIS:
        k = prog(t, 1.0, 2.0)
        if k > 0:
            p.circle(x, y, r * k, "#5e4a38")
    k1 = ease_out_back(prog(t, 0.2, 0.6))
    p.poly([(140, 860), (400, 820), (430, 900), (400, 980), (140, 940)], mix("#2a2a22", RUST, k1))
    p.poly([(140, 860), (70, 900), (140, 940)], mix("#2a2a22", RUST, k1))
    k2 = ease_out_back(prog(t, 0.6, 1.0))
    p.poly([(680, 1500), (900, 1480), (960, 1540), (900, 1610), (700, 1600), (720, 1550)], mix("#2a2a22", RUST_D, k2))
    place(cv, text_sprite("Bug", 46, weight="bold", stroke=0, color="#ffd9b0"), 260, 780, k1)
    place(cv, text_sprite("Heck", 46, weight="bold", stroke=0, color="#ffd9b0"), 820, 1680, k2)
    m = ease_out(prog(t, 1.6, 2.6))
    if m > 0:
        x0, y0, x1, y1 = 420, 990, 700, 1480
        p.line([(x0, y0), (lerp(x0, x1, m), lerp(y0, y1, m))], GOLD, 7)
        if m > 0.98:
            place(cv, text_sprite("*600 m*", 80, hl=GOLD), 680, 1150, ease_out_back(prog(t, 2.6, 3.0)))
    caption(cv, t, 0.2, 9, "In *zwei Teile* zerbrochen", 470, size=100)
    return cv


# ------------------------------------------------------------ 5 Bakterien / zerbröseln
BACT = [(rng.uniform(-1, 1), rng.uniform(0, 1), rng.uniform(0, 6.3)) for _ in range(60)]


def s5_zerfall(t):
    cv = canvas(DEEP)
    spotlight(cv, 540, 0, 0.9)
    p = Pen(cv)
    p.rrect((-20, 640, 1100, 820), 0, RUST)
    for i in range(14):
        x = 40 + i * 78
        ln = 260 + (i * 53) % 220
        p.poly([(x - 34, 820), (x + 34, 820), (x + 6, 820 + ln), (x - 6, 820 + ln)], "#a0562e")
        for j in range(4):
            yy = 860 + j * 60
            if yy < 820 + ln - 20:
                p.circle(x + 10 * math.sin(j + i), yy, 5, "#7a3a1a")
    for dx, u, ph in BACT:
        i = int((dx + 1) * 6.9)
        x = 40 + i * 78 + 18 * dx + 6 * math.sin(t * 5 + ph)
        y = 840 + u * 260 + 4 * math.cos(t * 6 + ph)
        p.circle(x, y, 6, "#b6ff7a")
    if t < 2.2:
        pill(cv, "Bakterien fressen den Stahl", 540, 1340, "#b6ff7a", scale=ease_out_back(prog(t, 0.6, 0.95)), size=44)
    else:
        hk = ease_in_out(prog(t, 2.4, 3.4))
        hx, hy = 540, lerp(1200, 1060, hk)
        p.line([(hx, 1000), (hx, hy - 40)], "#9aa3b6", 6)
        p.d.arc([(hx - 30) * S, (hy - 40) * S, (hx + 30) * S, (hy + 20) * S], 0, 200, fill=(154, 163, 182, 255),
                width=int(8 * S))
        crumble = prog(t, 3.0, 4.5)
        r = random.Random(5)
        for _ in range(40):
            ox, oy = r.uniform(-140, 140), r.uniform(0, 120)
            fall = 500 * crumble * crumble * r.uniform(0.6, 1.2)
            sz = r.uniform(10, 26) * (1 - 0.5 * crumble)
            p.rrect((hx + ox - sz, hy + 40 + oy + fall - sz, hx + ox + sz, hy + 40 + oy + fall + sz), 4,
                    mix(RUST, "#3a1a0a", crumble))
        if crumble > 0.3:
            pill(cv, "zerbröselt", 540, 1720, RED, scale=ease_out_back(prog(t, 3.4, 3.75)), fg="#ffffff", size=50)
    caption(cv, t, 0.2, 9, "Bakterien fressen den Stahl", 470, size=96)
    return cv


# ------------------------------------------------------------ 6 Grab + Schutz
def shield(p, x, y, s, col):
    p.poly([(x - 90 * s, y - 100 * s), (x + 90 * s, y - 100 * s), (x + 90 * s, y + 10 * s), (x, y + 120 * s),
            (x - 90 * s, y + 10 * s)], col)


def s6_grab(t):
    cv = canvas(DEEP)
    spotlight(cv, 540, 0, 0.6)
    p = Pen(cv)
    snow(p, t, 30, a=0.35)
    seafloor(p, 1500)
    p.poly([(120, 1360), (900, 1420), (900, 1560), (360, 1520), (220, 1450)], RUST_D)
    k = ease_out_back(prog(t, 0.4, 0.8))
    p.rrect((300 - 150 * k, 980 - 70 * k, 300 + 150 * k, 980 + 70 * k), 14, "#c9a46a")
    place(cv, text_sprite("1.500+", 64, color="#3a2a10", stroke=0), 300, 980, k)
    for i, x in enumerate((180, 420)):
        p.rrect((x - 14, 1120, x + 14, 1200), 4, "#f3ead8")
        f = 1 + 0.15 * math.sin(t * 9 + i)
        place(cv, glow(60, "#ffb347", 0.7), x, 1100)
        p.ellipse((x - 10, 1120 - 36 * f, x + 10, 1122), "#ffb347")
    if t > 2.6:
        kk = ease_out_back(prog(t, 2.6, 3.0))
        shield(p, 780, 1000, 1.1 * kk, "#4f9cf0")
        place(cv, text_sprite("UNESCO", 40, color="#ffffff", stroke=0), 780, 960, kk)
        place(cv, text_sprite("Schutz", 36, weight="bold", stroke=0, color="#ffffff"), 780, 1010, kk)
    caption(cv, t, 0.2, 9, "Das Wrack ist ein *Grab*", 470, size=104)
    return cv


# ------------------------------------------------------------ 7 Zerfall in Jahrzehnten
def s7_zukunft(t):
    cv = canvas(DEEP)
    spotlight(cv, 540, 0, 0.9)
    p = Pen(cv)
    seafloor(p)
    dec = ease_in_out(prog(t, 0.6, 4.0))
    bow(cv, 1.0, decay=dec, t=t)
    yrs = int(40 * dec)
    place(cv, text_sprite(f"*+{yrs} Jahre*", 90, hl=GOLD), 540, 760)
    caption(cv, t, 0.2, 9, "Bald ist *kaum noch etwas* übrig", 470, size=96)
    return cv


# ------------------------------------------------------------ 8 Ende (Loop)
def s8_ende(t):
    cv = water(0.0)
    p = Pen(cv)
    snow(p, t, 260, a=0.3, bg=SHALLOW[1][1])
    caption(cv, t, 0.1, 9, "Hättest du's *gewusst*?", 430, size=100)
    caption(cv, t, 1.4, 9, "Folge für mehr *Warum eigentlich?*", 660, size=62)
    return cv


VIDEO = Video([
    (4.0, s1_einstieg, [(0.0, "Die Titanic liegt seit über 100 Jahren am Meeresgrund. Warum holt sie keiner hoch?")]),
    (6.5, s2_tiefe, [(0.2, "Erstens: Sie liegt fast vier Kilometer tief. Dort drückt das Wasser mit fast 400 Kilo auf jeden Quadratzentimeter.")]),
    (6.0, s3_titan, [(0.2, "Wie gefährlich das ist, zeigte 2023 das Tauchboot Titan: Auf dem Weg zum Wrack wurde es vom Druck zerquetscht.")]),
    (5.0, s4_zwei_teile, [(0.2, "Zweitens: Die Titanic ist in zwei große Teile zerbrochen – 600 Meter voneinander entfernt.")]),
    (6.0, s5_zerfall, [(0.2, "Und sie zerfällt: Bakterien fressen sich durch den Stahl. Hebt man sie an, würde sie wohl einfach zerbröseln.")]),
    (6.0, s6_grab, [(0.2, "Drittens: Über 1.500 Menschen starben beim Untergang. Das Wrack ist ihr Grab – und steht unter dem Schutz der UNESCO.")]),
    (5.0, s7_zukunft, [(0.2, "Forscher vermuten: In einigen Jahrzehnten könnte von der Titanic kaum noch etwas übrig sein.")]),
    (3.0, s8_ende, [(0.2, "Hättest du es gewusst?"),
                    (1.5, "Folge für mehr: Warum eigentlich?")]),
])

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=3.0)
