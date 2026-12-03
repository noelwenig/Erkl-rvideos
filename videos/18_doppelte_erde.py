"""Folge 18: Was wäre, wenn die Erde doppelt so groß wäre?  (9:16, ~42 s)

Rendern:   python3 videos/18_doppelte_erde.py            (ElevenLabs, Stimme Brian, ausdrucksstark, 12 % schneller)
Vorschau:  python3 videos/18_doppelte_erde.py --stills

Hook: Person auf Waage (70 kg) ab Bild 1, Erde bläht sich auf, Ruck – Waage springt auf 140 kg und bekommt einen Riss.
Ende: eingeblendete Kommentar-Frage (nicht gesprochen).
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

SPACE = ((0, "#070b24"), (0.5, "#121a46"), (1, "#1d2a66"))
DAY = ((0, "#4f9cf0"), (0.6, "#8fc4f7"), (1, "#d7ecff"))
SUNSET = ((0, "#ff8a5a"), (0.55, "#ffb27a"), (1, "#ffe0b0"))
ORANGE = "#ff8a3d"
GOLD = "#FFD23F"
RED = "#ff4d5e"
GREEN = "#3ddc84"
SKIN = "#f6c9a8"
INK = "#0b1230"
GROUND = "#4f8a3d"

rng = random.Random(18)
STARS = [(rng.uniform(0, 1080), rng.uniform(0, 1920), rng.uniform(1.5, 3.5), rng.uniform(0, 6.3)) for _ in range(90)]


def pill(cv, text, cx, cy, color, alpha=1.0, scale=1.0, size=42, fg=INK):
    spr = text_sprite(text, size, weight="bold", stroke=0, color=fg, max_w=900)
    w, h = spr.width / S + 52, spr.height / S + 24
    img = Image.new("RGBA", (int(w * S) + 4, int(h * S) + 4), (0, 0, 0, 0))
    Pen(img).rrect((0, 0, w, h), h / 2, color)
    place(img, spr, w / 2, h / 2)
    place(cv, img, cx, cy, scale, alpha)


def cam(cv, t, z0=1.0, zoom_dur=0.7, shake_at=None, shake_dur=0.7, amp=20):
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


def space(t):
    cv = canvas(SPACE)
    p = Pen(cv)
    for x, y, r, ph in STARS:
        p.circle(x, y, r, mix("#121a46", "#ffffff", 0.4 + 0.5 * (0.5 + 0.5 * math.sin(t * 2 + ph))))
    return cv


def earth(p, cv, x, y, r):
    place(cv, glow(r * 1.35, "#5aa8ff", 0.35), x, y)
    p.circle(x, y, r, "#2f6fd6")
    for dx, dy, rr in ((-80, -60, 90), (60, 40, 110), (-30, 130, 60), (110, -120, 50)):
        p.circle(x + dx * r / 260, y + dy * r / 260, rr * r / 260, "#3d9b5f")


def person(p, x, y, s=1.0, squat=0.0, shirt="#ff6b4a", face=True):
    """Figur steht mit den Füßen bei (x, y). squat 0..1 = Knie gebeugt, gestaucht."""
    leg = 150 * s * (1 - 0.45 * squat)
    hip = y - leg
    spread = 26 * s + 40 * s * squat
    p.line([(x - 22 * s, hip), (x - spread, y - leg * 0.5), (x - 26 * s, y)], "#2a3050", 30 * s)
    p.line([(x + 22 * s, hip), (x + spread, y - leg * 0.5), (x + 26 * s, y)], "#2a3050", 30 * s)
    bw = 60 * s * (1 + 0.25 * squat)
    bh = 170 * s * (1 - 0.15 * squat)
    p.rrect((x - bw, hip - bh, x + bw, hip + 10 * s), 40 * s, shirt)
    arm_y = hip - bh * 0.7
    p.line([(x - bw + 10 * s, arm_y), (x - bw - 40 * s, arm_y + 90 * s + 40 * s * squat)], shirt, 26 * s)
    p.line([(x + bw - 10 * s, arm_y), (x + bw + 40 * s, arm_y + 90 * s + 40 * s * squat)], shirt, 26 * s)
    hy = hip - bh - 55 * s
    p.circle(x, hy, 58 * s, SKIN)
    if face:
        p.circle(x - 20 * s, hy - 8 * s, 7 * s, INK)
        p.circle(x + 20 * s, hy - 8 * s, 7 * s, INK)
        if squat > 0.3:
            p.ellipse((x - 16 * s, hy + 18 * s, x + 16 * s, hy + 38 * s), INK)
        else:
            p.d.arc([(x - 20 * s) * S, (hy + 2 * s) * S, (x + 20 * s) * S, (hy + 30 * s) * S], 20, 160,
                    fill=(11, 18, 48, 255), width=int(5 * s * S))
    return hy


def scale_box(p, cv, x, y, kg, crack=0.0):
    p.rrect((x - 170, y - 30, x + 170, y + 50), 24, "#f2f4f8")
    p.rrect((x - 60, y - 6, x + 60, y + 34), 8, "#1a2340")
    place(cv, text_sprite(f"{int(kg)} kg", 30, color=RED if kg > 100 else GREEN, stroke=0), x, y + 14)
    if crack > 0:
        pts = [(x - 120, y - 30), (x - 90, y - 5), (x - 110, y + 20), (x - 70, y + 45)]
        p.line(pts[:1 + int(crack * 3)], "#3a4060", 5)
        pts2 = [(x + 140, y - 30), (x + 110, y), (x + 130, y + 30)]
        p.line(pts2[:1 + int(crack * 2)], "#3a4060", 5)


# ------------------------------------------------------------ 1 Einstieg (Hook)
def s1_einstieg(t):
    cv = space(t)
    p = Pen(cv)
    grow = ease_out_back(prog(t, 0.5, 1.3))
    earth(p, cv, 540, 1000, lerp(150, 330, grow))
    p.poly([(0, 1640), (1080, 1640), (1080, 1920), (0, 1920)], "#2a3a5a")
    hit = 1.3
    sq = ease_out_back(prog(t, hit, hit + 0.35))
    kg = lerp(70, 140, ease_out(prog(t, hit, hit + 0.5)))
    scale_box(p, cv, 540, 1620, kg, prog(t, hit + 0.4, hit + 0.8))
    person(p, 540, 1590, 1.25, squat=min(1.0, sq))
    big_col = mix("#ffffff", RED, prog(t, hit, hit + 0.3))
    place(cv, text_sprite(f"{int(kg)} kg", 130, color=big_col), 540, 790, 1 + 0.25 * math.sin(prog(t, hit, hit + 0.4) * math.pi))
    if t > hit:
        place(cv, text_sprite("*+70 kg*", 90, hl=RED), 840, 1150, ease_out_back(prog(t, hit + 0.2, hit + 0.5)),
              1 - prog(t, hit + 1.6, hit + 2.0))
    cv = cam(cv, t, z0=1.12, shake_at=hit, shake_dur=0.7)
    caption(cv, t, -1, 9, "Erde *doppelt so groß* – du *doppelt so schwer*!", 470, size=84)
    return cv


# ------------------------------------------------------------ 2 Schwerkraft ×2
def s2_schwerkraft(t):
    cv = space(t)
    p = Pen(cv)
    k1 = ease_out_back(prog(t, 0.2, 0.6))
    k2 = ease_out_back(prog(t, 0.5, 0.9))
    earth(p, cv, 250, 1250, 130 * k1)
    earth(p, cv, 730, 1250, 280 * k2)
    g = ease_out(prog(t, 1.0, 1.8))
    if g > 0:
        p.arrow(250, 1050, 250, 1050 + 120 * g * 0.6, GOLD, 16, 36)
        p.arrow(730, 900, 730, 900 + 240 * g * 0.6, RED, 22, 46)
        place(cv, text_sprite("*1×*", 80, hl=GOLD), 250, 980)
        place(cv, text_sprite("*2×*", 100, hl=RED), 730, 820)
    if t > 2.6:
        place(cv, text_sprite("*70 kg → 140 kg*", 92, hl=RED), 540, 1700, ease_out_back(prog(t, 2.6, 3.0)))
    caption(cv, t, 0.2, 9, "Die *Schwerkraft* wäre doppelt so stark", 470, size=90)
    return cv


# ------------------------------------------------------------ 3 Huckepack
def s3_huckepack(t):
    cv = canvas(DAY)
    p = Pen(cv)
    p.poly([(0, 1620), (1080, 1620), (1080, 1920), (0, 1920)], GROUND)
    off = (t * 60) % 240
    for i in range(6):
        x = 1100 - ((i * 240 + off) % 1440)
        p.circle(x, 1700, 18, "#3d7a30")
    bob = 10 * abs(math.sin(t * 3))
    x = 520
    person(p, x - 60, 1610 - 230 + bob * 0.5, 0.95, squat=0.5, shirt="#4f9cf0")
    hy = person(p, x, 1610 + bob * 0.3, 1.2, squat=0.55)
    for i in range(3):
        u = (t * 1.2 + i / 3) % 1.0
        p.ellipse((x + 90 + i * 20, hy + 20 + 120 * u, x + 104 + i * 20, hy + 44 + 120 * u), "#9fd0ff")
    pill(cv, "jeder Schritt", 820, 900, "#ffffff", scale=ease_out_back(prog(t, 0.6, 0.95)), size=46)
    caption(cv, t, 0.2, 9, "Als würdest du einen *zweiten Menschen* tragen", 470, size=86)
    return cv


# ------------------------------------------------------------ 4 Springen
def s4_springen(t):
    cv = canvas(DAY)
    p = Pen(cv)
    p.poly([(0, 1640), (1080, 1640), (1080, 1920), (0, 1920)], GROUND)
    for i in range(0, 5):
        y = 1640 - i * 100
        p.line([(80, y), (1000, y)], "#ffffff55", 3, caps=False)
    ph = (t * 0.9) % 1.0
    h1 = 400 * math.sin(ph * math.pi)
    h2 = 200 * math.sin(ph * math.pi)
    person(p, 300, 1630 - h1, 1.0, shirt=GREEN)
    person(p, 780, 1630 - h2, 1.0, shirt=RED)
    place(cv, text_sprite("Erde heute", 40, weight="bold", stroke=0, color=INK), 300, 1720)
    place(cv, text_sprite("doppelte Erde", 40, weight="bold", stroke=0, color=INK), 780, 1720)
    if t > 2.4:
        pill(cv, "Stürze: viel heftiger", 540, 1810, RED, scale=ease_out_back(prog(t, 2.4, 2.75)), fg="#ffffff",
             size=50)
    caption(cv, t, 0.2, 9, "Springen? Nur noch *halb so hoch*", 470, size=94)
    return cv


# ------------------------------------------------------------ 5 Berge sacken ab
def s5_berge(t):
    cv = canvas(SUNSET)
    p = Pen(cv)
    sag = ease_in_out(prog(t, 1.0, 3.2))
    base, peak = 1640, lerp(780, 1210, sag)
    wob = 8 * math.sin(t * 20) * (prog(t, 1.0, 1.2) - prog(t, 3.0, 3.2))
    p.poly([(60, base), (540 + wob, peak), (1020, base)], "#6b5a7a")
    p.poly([(300, base), (540 + wob, peak), (700, base)], "#5a4a6a")
    snow = lerp(150, 90, sag)
    p.poly([(540 + wob - snow * 0.55, peak + snow), (540 + wob, peak), (540 + wob + snow * 0.55, peak + snow)],
           "#ffffff")
    p.poly([(0, base), (1080, base), (1080, 1920), (0, 1920)], "#3a2f45")
    hgt = int(lerp(8849, 4400, sag))
    place(cv, text_sprite(f"*{hgt:,} m*".replace(",", "."), 90, hl=GOLD), 540, peak - 90)
    if sag > 0.9:
        pill(cv, "sackt unter eigenem Gewicht zusammen", 540, 1750, "#ffffff", scale=ease_out_back(prog(t, 3.2, 3.55)),
             size=38)
    caption(cv, t, 0.2, 9, "Berge nur noch *halb so hoch*", 470, size=96)
    return cv


# ------------------------------------------------------------ 6 Giraffe + Baum
def giraffe(p, x, y, k, s=1.0):
    """k 0 = normal, 1 = klein & stämmig."""
    neck = lerp(330, 110, k) * s
    bw = lerp(150, 200, k) * s
    bh = lerp(110, 150, k) * s
    leg = lerp(220, 120, k) * s
    col, spot = "#f2b84b", "#a86a2a"
    for dx in (-0.7, -0.35, 0.35, 0.7):
        p.line([(x + dx * bw, y - leg), (x + dx * bw, y)], col, lerp(22, 40, k) * s)
    p.ellipse((x - bw, y - leg - bh, x + bw, y - leg + 10), col)
    nx, ny = x + bw * 0.7, y - leg - bh * 0.6
    p.line([(nx, ny), (nx + 40 * s, ny - neck)], col, lerp(40, 70, k) * s)
    hx, hy = nx + 40 * s, ny - neck
    p.ellipse((hx - 30 * s, hy - 40 * s, hx + 70 * s, hy + 20 * s), col)
    p.circle(hx + 20 * s, hy - 18 * s, 7 * s, INK)
    p.line([(hx - 10 * s, hy - 40 * s), (hx - 14 * s, hy - 70 * s)], spot, 8 * s)
    p.line([(hx + 10 * s, hy - 40 * s), (hx + 12 * s, hy - 70 * s)], spot, 8 * s)
    for i in range(5):
        p.circle(x - bw * 0.6 + i * bw * 0.3, y - leg - bh * 0.5 + (i % 2) * 20 * s, (14 + 6 * k) * s, spot)


def s6_tiere(t):
    cv = canvas(DAY)
    p = Pen(cv)
    p.poly([(0, 1640), (1080, 1640), (1080, 1920), (0, 1920)], GROUND)
    k = ease_in_out(prog(t, 0.6, 2.4))
    giraffe(p, 330, 1640, k, 1.45)
    tx = 870
    trunk = lerp(640, 220, k)
    p.rrect((tx - lerp(20, 45, k), 1640 - trunk, tx + lerp(20, 45, k), 1640), 10, "#7a4b2a")
    cr = lerp(130, 190, k)
    p.ellipse((tx - cr * lerp(1.0, 1.4, k), 1640 - trunk - cr, tx + cr * lerp(1.0, 1.4, k), 1640 - trunk + cr * 0.6),
              "#3d9b5f")
    caption(cv, t, 0.2, 9, "Tiere & Bäume: *kleiner* und *stämmiger*", 470, size=88)
    return cv


# ------------------------------------------------------------ 7 Rakete
def rocket(p, x, y, s=1.0, flame=1.0, t=0.0):
    if flame > 0:
        f = (1 + 0.2 * math.sin(t * 40)) * flame
        p.poly([(x - 30 * s, y + 110 * s), (x + 30 * s, y + 110 * s), (x, y + (110 + 170 * f) * s)], ORANGE)
        p.poly([(x - 16 * s, y + 110 * s), (x + 16 * s, y + 110 * s), (x, y + (110 + 100 * f) * s)], GOLD)
    p.poly([(x - 40 * s, y + 40 * s), (x - 80 * s, y + 120 * s), (x - 40 * s, y + 105 * s)], RED)
    p.poly([(x + 40 * s, y + 40 * s), (x + 80 * s, y + 120 * s), (x + 40 * s, y + 105 * s)], RED)
    p.rrect((x - 40 * s, y - 120 * s, x + 40 * s, y + 110 * s), 22 * s, "#f4f6fb")
    p.poly([(x - 40 * s, y - 105 * s), (x, y - 210 * s), (x + 40 * s, y - 105 * s)], RED)
    p.circle(x, y - 40 * s, 18 * s, "#4f9cf0")


def s7_rakete(t):
    cv = space(t)
    p = Pen(cv)
    p.poly([(0, 1660), (1080, 1660), (1080, 1920), (0, 1920)], "#2a3a5a")
    u = prog(t, 0.3, 3.6)
    h = 900 * math.sin(min(1.0, u) * math.pi)
    x = 330 + 160 * u
    falling = u > 0.5
    rocket(p, x, 1520 - h, 1.0, flame=0.0 if falling else 1.0, t=t)
    if u >= 1:
        place(cv, text_sprite("PLUMPS!", 80, color="#ffffff"), x, 1350, ease_out_back(prog(t, 3.6, 3.9)))
    gx, gy, r = 820, 940, 150
    p.circle(gx, gy, r, "#13285c", "#ffffff", 8)
    v = lerp(11, 22, ease_out(prog(t, 0.6, 2.0)))
    a = math.radians(150 + 240 * v / 25)
    p.line([(gx, gy), (gx + math.cos(a) * r * 0.75, gy + math.sin(a) * r * 0.75)], RED, 10)
    p.circle(gx, gy, 12, "#ffffff")
    place(cv, text_sprite(f"*{v:.0f} km/s*", 52, hl=GOLD), gx, gy + r + 50)
    caption(cv, t, 0.2, 9, "Raketen: *doppelt so schnell* – kaum zu schaffen", 470, size=86)
    return cv


# ------------------------------------------------------------ 8 Viermal Platz
def mapt(p, x, y, w, h):
    p.rrect((x, y, x + w, y + h), 14, "#2f6fd6")
    for dx, dy, rx, ry in ((0.25, 0.35, 0.12, 0.18), (0.5, 0.55, 0.1, 0.25), (0.75, 0.4, 0.16, 0.2),
                           (0.85, 0.75, 0.07, 0.08)):
        p.ellipse((x + (dx - rx) * w, y + (dy - ry) * h, x + (dx + rx) * w, y + (dy + ry) * h), "#3d9b5f")


def s8_platz(t):
    cv = space(t)
    p = Pen(cv)
    W, Hh = 420, 260
    x0, y0 = 120, 900
    for i, (c, r) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))):
        k = ease_out_back(prog(t, 0.2 + i * 0.3, 0.55 + i * 0.3))
        if k <= 0:
            continue
        x, y = x0 + c * (W + 20), y0 + r * (Hh + 20)
        cx, cy = x + W / 2, y + Hh / 2
        mapt(p, cx - W / 2 * k, cy - Hh / 2 * k, W * k, Hh * k)
    if t > 1.6:
        place(cv, text_sprite("*×4 Fläche*", 110, hl=GREEN), 540, 1560, ease_out_back(prog(t, 1.6, 2.0)))
    caption(cv, t, 0.2, 9, "Dafür: *viermal so viel Platz*", 470, size=96)
    return cv


# ------------------------------------------------------------ 9 Ende (Loop + Kommentar-Frage)
def s9_ende(t):
    cv = space(t)
    p = Pen(cv)
    earth(p, cv, 540, 1000, 150)
    p.poly([(0, 1640), (1080, 1640), (1080, 1920), (0, 1920)], "#2a3a5a")
    scale_box(p, cv, 540, 1620, 70)
    person(p, 540, 1590, 1.25)
    caption(cv, t, 0.1, 9, "Hättest du's *gewusst*?", 430, size=100)
    caption(cv, t, 1.4, 9, "Folge für mehr *Warum eigentlich?*", 640, size=62)
    if t > 0.6:
        pill(cv, "Würdest du es aushalten? Schreib's in die Kommentare!", 540, 790, GOLD,
             scale=ease_out_back(prog(t, 0.6, 0.95)), size=40)
    return cv


VIDEO = Video([
    (3.6, s1_einstieg, [(0.0, "Die Erde ist plötzlich doppelt so groß. Und du? Doppelt so schwer!")]),
    (5.6, s2_schwerkraft, [(0.2, "Bei gleichem Gestein wäre die Schwerkraft doppelt so stark. Aus 70 Kilo werden gefühlt 140.")]),
    (5.0, s3_huckepack, [(0.2, "Jeder Schritt fühlt sich an, als würdest du einen zweiten Menschen huckepack tragen.")]),
    (4.6, s4_springen, [(0.2, "Springen? Nur noch halb so hoch. Und Stürze wären viel gefährlicher.")]),
    (6.2, s5_berge, [(0.2, "Berge könnten nur noch etwa halb so hoch werden – sie würden unter ihrem eigenen Gewicht zusammensacken.")]),
    (3.8, s6_tiere, [(0.2, "Tiere und Bäume wären wohl kleiner und stämmiger.")]),
    (6.6, s7_rakete, [(0.2, "Und Raketen müssten doppelt so schnell sein, um ins All zu kommen – mit heutiger Technik kaum zu schaffen.")]),
    (3.2, s8_platz, [(0.2, "Dafür hätten wir viermal so viel Platz.")]),
    (3.2, s9_ende, [(0.2, "Hättest du es gewusst?"),
                    (1.5, "Folge für mehr: Warum eigentlich?")]),
])

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=2.2)
