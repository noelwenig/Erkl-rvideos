"""Folge 22: Warum hat der Kuli-Deckel ein Loch?  (9:16, ~40 s)

Rendern:   python3 videos/22_kuli.py            (ElevenLabs, Stimme Brian, ausdrucksstark, 12 % schneller)
Vorschau:  python3 videos/22_kuli.py --stills

Hook: riesiger Kuli-Deckel ab Bild 1, Zoom + Ruck auf das Loch, „kann Leben retten“.
Keine Markenlogos. Ende: eingeblendete Kommentar-Frage, Loop zum Deckel.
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

DESK = ((0, "#2a1d14"), (0.5, "#4a3220"), (1, "#2a1a10"))
CLEAN = ((0, "#0f1b3a"), (0.6, "#1a2c5a"), (1, "#223a70"))
BODY = ((0, "#1a1030"), (0.6, "#2a1848"), (1, "#1a0e2c"))
NAVY = "#1d3b8f"
NAVY_D = "#132a6a"
INKC = "#2a55d6"
GOLD = "#FFD23F"
RED = "#ff4d5e"
GREEN = "#3ddc84"
AIR = "#8fd8ff"
PINK = "#ff8fa3"
SKIN = "#f6c9a8"
WHITE = "#ffffff"
INK = "#0b1230"

rng = random.Random(22)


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


def desk(t):
    cv = canvas(DESK)
    p = Pen(cv)
    for i in range(14):
        y = 620 + i * 95
        p.line([(0, y + 10 * math.sin(i)), (1080, y + 10 * math.cos(i))], "#3a2618", 3, caps=False)
    place(cv, glow(520, "#ffcf8a", 0.16), 540, 1150)
    return cv


# ------------------------------------------------------------ Deckel + Kuli
def cap(p, cv, x, y, s=1.0, hole_glow=0.0):
    """Kuli-Deckel stehend, Mitte bei (x, y)."""
    w, h = 80 * s, 260 * s
    p.rrect((x - w, y - h, x + w, y + h), w, NAVY)
    p.rrect((x - w * 0.55, y - h + 10 * s, x - w * 0.25, y + h - 20 * s), 8 * s, "#2a4fb0")
    p.rrect((x + w * 0.35, y - h * 0.7, x + w * 0.6, y + h * 0.5), 10 * s, NAVY_D)       # Clip
    p.circle(x + w * 0.48, y + h * 0.5, 16 * s, NAVY_D)
    hy = y - h + w * 0.55
    if hole_glow > 0:
        place(cv, glow(90 * s, GOLD, 0.9 * hole_glow), x, hy)
        p.circle(x, hy, 32 * s, None, GOLD, 6 * s)
    p.ellipse((x - 18 * s, hy - 12 * s, x + 18 * s, hy + 12 * s), "#050a1a")
    return x, hy


def pen(p, cv, x, y, s=1.0, ink=1.0, hole=True, hole_glow=0.0, covered=False):
    """Kuli liegend (Spitze links), Mitte bei (x, y)."""
    L, R = 380 * s, 46 * s
    p.poly([(x - L, y - R * 0.6), (x - L - 90 * s, y - 6 * s), (x - L - 90 * s, y + 6 * s), (x - L, y + R * 0.6)],
           "#d9dde6")
    p.circle(x - L - 92 * s, y, 7 * s, "#5a6070")
    p.rrect((x - L, y - R, x + L, y + R), 18 * s, "#e6f0fa", "#9fb3cc", 4 * s)
    # Mine mit Tinte
    p.rrect((x - L + 10 * s, y - 10 * s, x + L - 30 * s, y + 10 * s), 8 * s, "#c9d6e6")
    if ink > 0.02:
        p.rrect((x - L + 10 * s, y - 10 * s, x - L + 10 * s + (2 * L - 40 * s) * ink, y + 10 * s), 8 * s, INKC)
    p.rrect((x + L - 20 * s, y - R - 4 * s, x + L + 30 * s, y + R + 4 * s), 14 * s, NAVY)   # Endkappe
    hx, hy = x + 80 * s, y - R
    if hole:
        if hole_glow > 0:
            place(cv, glow(70 * s, GOLD, 0.9 * hole_glow), hx, hy)
            p.circle(hx, hy, 24 * s, None, GOLD, 5 * s)
        p.circle(hx, hy, 9 * s, "#050a1a")
        if covered:
            p.rrect((hx - 28 * s, hy - 16 * s, hx + 28 * s, hy + 16 * s), 6 * s, "#c9a46a")
    return hx, hy


# ------------------------------------------------------------ 1 Einstieg (Hook)
def s1_einstieg(t):
    cv = desk(t)
    p = Pen(cv)
    z = ease_in_out(prog(t, 0.8, 1.6))
    s = lerp(1.6, 2.6, z)
    cy = lerp(1250, 1480, z)
    tilt = 4 * math.sin(t * 1.5) * (1 - z)
    hx, hy = cap(p, cv, 540 + tilt, cy, s, hole_glow=prog(t, 1.0, 1.4))
    if t > 1.6:
        place(cv, text_sprite("?", 200, color=WHITE), 850, 880, ease_out_back(prog(t, 1.6, 2.0)))
    cv = cam(cv, t, z0=1.12, shake_at=1.2, shake_dur=0.6)
    caption(cv, t, -1, 9, "Dieses Loch kann *Leben retten*!", 470, size=100)
    return cv


# ------------------------------------------------------------ Kopf mit Luftröhre (schematisch)
def head_diagram(p, cv, t, cap_u=None, blocked=False, air=0.0):
    # Kopf im Profil (nach rechts schauend)
    hx, hy = 470, 900
    p.circle(hx, hy, 190, SKIN)
    p.poly([(hx + 170, hy - 20), (hx + 240, hy + 40), (hx + 175, hy + 60)], SKIN)          # Nase
    p.ellipse((hx + 120, hy + 90, hx + 200, hy + 130), "#c0605a")                            # Mund
    p.circle(hx + 80, hy - 50, 14, INK)
    p.rrect((hx - 60, hy + 150, hx + 110, 1400), 40, SKIN)                                   # Hals
    p.ellipse((hx - 260, 1330, hx + 300, 1900), SKIN)                                        # Oberkörper
    # Luftröhre
    tx = hx + 40
    p.rrect((tx - 34, hy + 110, tx + 34, 1560), 30, PINK)
    for i in range(12):
        y = hy + 150 + i * 40
        p.line([(tx - 30, y), (tx + 30, y)], "#e8707f", 6, caps=False)
    p.line([(hx + 140, hy + 110), (tx, hy + 140)], PINK, 40)
    # Lunge
    inflate = 1 + 0.08 * math.sin(t * 4) * (air if not blocked else 0.0)
    for side in (-1, 1):
        cx = tx + side * 130
        p.ellipse((cx - 110 * inflate, 1500 - 160 * inflate, cx + 110 * inflate, 1500 + 200 * inflate), "#ffb3c1")
    p.line([(tx, 1540), (tx - 90, 1600)], PINK, 26)
    p.line([(tx, 1540), (tx + 90, 1600)], PINK, 26)
    if cap_u is not None:
        u = ease_in_out(cap_u)
        x = lerp(hx + 160, tx, min(1, u * 2))
        y = lerp(hy + 110, 1240, max(0, u * 2 - 1)) if u > 0.5 else hy + 110 + (u * 2) * 30
        p.rrect((x - 26, y - 60, x + 26, y + 60), 24, NAVY)
        p.ellipse((x - 9, y - 50, x + 9, y - 38), "#050a1a")
    return tx


# ------------------------------------------------------------ 2 Kauen + Verschlucken
def s2_kauen(t):
    cv = canvas(BODY)
    p = Pen(cv)
    head_diagram(p, cv, t, cap_u=prog(t, 2.2, 4.4))
    if t < 2.2:
        chew = 6 * math.sin(t * 12)
        p.rrect((630 + chew, 980, 760 + chew, 1020), 18, NAVY)
        pill(cv, "viele kauen darauf", 800, 760, WHITE, scale=ease_out_back(prog(t, 0.4, 0.75)), size=44)
    else:
        pill(cv, "verschluckt!", 800, 760, RED, scale=ease_out_back(prog(t, 2.4, 2.75)), fg=WHITE, size=50)
    caption(cv, t, 0.2, 9, "Manchmal wird ein Deckel *verschluckt*", 470, size=90)
    return cv


# ------------------------------------------------------------ 3 Luftröhre verstopft
def s3_blockiert(t):
    cv = canvas(BODY)
    p = Pen(cv)
    tx = head_diagram(p, cv, t, cap_u=1.0, blocked=True)
    k = ease_out_back(prog(t, 0.8, 1.2))
    if k > 0:
        p.line([(tx - 90 * k, 1180 - 90 * k), (tx + 90 * k, 1300 + 0 * k)], RED, 18)
        p.line([(tx - 90 * k, 1300), (tx + 90 * k, 1180 - 90 * k)], RED, 18)
        pill(cv, "Luftröhre blockiert", 800, 760, RED, scale=k, fg=WHITE, size=46)
    caption(cv, t, 0.2, 9, "Er kann die *Luftröhre* verstopfen", 470, size=92)
    return cv


# ------------------------------------------------------------ 4 Luft durchs Loch
AIRP = [rng.uniform(0, 1) for _ in range(18)]


def s4_luft(t):
    cv = canvas(BODY)
    p = Pen(cv)
    tx = head_diagram(p, cv, t, cap_u=1.0, air=1.0)
    place(cv, glow(60, GOLD, 0.8), tx, 1190)
    for i, ph in enumerate(AIRP):
        u = (t * 0.6 + ph) % 1.0
        y = lerp(1020, 1520, u)
        x = tx + (8 * math.sin(u * 20 + i) if abs(y - 1240) > 70 else 0)
        p.circle(x, y, 8, AIR)
    pill(cv, "Luft kommt durchs Loch", 800, 760, GREEN, scale=ease_out_back(prog(t, 0.6, 0.95)), fg=WHITE, size=44)
    if t > 2.4:
        pill(cv, "bis Hilfe da ist", 800, 860, WHITE, scale=ease_out_back(prog(t, 2.4, 2.75)), size=44)
    caption(cv, t, 0.2, 9, "Durchs *Loch* kommt trotzdem *Luft*", 470, size=94)
    return cv


# ------------------------------------------------------------ 5 Norm
def s5_norm(t):
    cv = canvas(CLEAN)
    p = Pen(cv)
    k = ease_out_back(prog(t, 0.2, 0.6))
    dx, dy = 400, 1180
    p.rrect((dx - 230 * k, dy - 320 * k, dx + 230 * k, dy + 320 * k), 16, "#f4f6fb")
    if k > 0.8:
        place(cv, text_sprite("NORM", 70, color=INK, stroke=0), dx, dy - 230)
        for i in range(7):
            y = dy - 140 + i * 50
            p.line([(dx - 170, y), (dx + 170 - (i % 3) * 40, y)], "#b9c2d6", 6, caps=False)
    sk = prog(t, 1.4, 1.7)
    if sk > 0:
        img = Image.new("RGBA", (420 * S, 170 * S), (0, 0, 0, 0))
        ip = Pen(img)
        ip.rrect((8, 8, 412, 162), 18, "#ffffffcc", GREEN, 10)
        place(img, text_sprite("PFLICHT", 80, color=GREEN, stroke=0), 210, 85)
        img = img.rotate(-12, expand=True, resample=Image.BILINEAR)
        place(cv, img, dx + 20, dy + 160, lerp(2.2, 1.0, ease_in_out(sk)), min(1, sk * 2))
    cap(p, cv, 830, 1180, 0.9, hole_glow=0.6 + 0.4 * math.sin(t * 5))
    caption(cv, t, 0.2, 9, "Eine *Norm* schreibt das Loch vor", 470, size=96)
    return cv


# ------------------------------------------------------------ 6 Loch am Kuli
BUBS = [rng.uniform(0, 1) for _ in range(8)]


def s6_kuli_loch(t):
    cv = desk(t)
    p = Pen(cv)
    ink = lerp(0.9, 0.45, ease_in_out(prog(t, 0.6, 4.0)))
    hx, hy = pen(p, cv, 560, 1240, 1.15, ink=ink, hole_glow=prog(t, 0.4, 0.9))
    for ph in BUBS:
        u = (t * 0.7 + ph) % 1.0
        p.circle(hx, lerp(hy - 140, hy + 10, u), 10 * (1 - 0.5 * u), AIR)
    if t > 0.6:
        place(cv, text_sprite("*Loch Nr. 2*", 84, hl=GOLD), 540, 860, ease_out_back(prog(t, 0.6, 1.0)))
    pill(cv, "Luft rein, wenn die Tinte weniger wird", 540, 1560, WHITE, scale=ease_out_back(prog(t, 1.6, 1.95)),
         size=40)
    caption(cv, t, 0.2, 9, "Das *zweite Loch* – direkt am Kuli", 470, size=94)
    return cv


# ------------------------------------------------------------ 7 Ohne Loch: Unterdruck
def s7_unterdruck(t):
    cv = desk(t)
    p = Pen(cv)
    p.rrect((90, 1380, 990, 1760), 12, "#f7f3ea")
    for i in range(5):
        p.line([(130, 1440 + i * 60), (950, 1440 + i * 60)], "#cfd6ee", 3, caps=False)
    w = prog(t, 0.3, 3.4)
    fade = 1 - prog(t, 1.6, 2.8)
    pts = []
    for i in range(int(60 * w)):
        u = i / 60
        pts.append((150 + u * 760, 1560 + 30 * math.sin(u * 30)))
    for i in range(len(pts) - 1):
        u = i / 60
        a = 1.0 if u < 0.3 else max(0.0, fade if u > 0.45 else lerp(1, fade, (u - 0.3) / 0.15))
        if a > 0.05:
            p.line([pts[i], pts[i + 1]], mix("#f7f3ea", INKC, a), 7)
    px, py = pts[-1] if pts else (150, 1560)
    pen_y = 1000
    pen(p, cv, 560, pen_y, 1.0, ink=0.6, covered=True)
    k = ease_out_back(prog(t, 0.6, 1.0))
    pill(cv, "Loch zu → Unterdruck", 540, 820, RED, scale=k, fg=WHITE, size=48)
    if t > 2.8:
        pill(cv, "schreibt nicht mehr!", 540, 1250, "#ffffff", scale=ease_out_back(prog(t, 2.8, 3.15)), size=46)
    caption(cv, t, 0.2, 9, "Ohne Loch: Der Kuli *schreibt nicht mehr*", 470, size=88)
    return cv


# ------------------------------------------------------------ 8 Zwei Löcher
def s8_zwei(t):
    cv = desk(t)
    p = Pen(cv)
    cap(p, cv, 540, 1150, 0.9, hole_glow=0.6 + 0.4 * math.sin(t * 5))
    pen(p, cv, 560, 1560, 0.85, ink=0.7, hole_glow=0.6 + 0.4 * math.sin(t * 5 + 1))
    place(cv, text_sprite("*2 Löcher*", 120, hl=GOLD), 540, 830, ease_out_back(prog(t, 0.3, 0.7)))
    caption(cv, t, 0.2, 9, "Und kaum jemand kennt den *Grund*", 470, size=96)
    return cv


# ------------------------------------------------------------ 9 Ende (Loop + Kommentar-Frage)
def s9_ende(t):
    cv = desk(t)
    p = Pen(cv)
    cap(p, cv, 540, 1250, 1.6)
    caption(cv, t, 0.1, 9, "Hättest du's *gewusst*?", 430, size=100)
    caption(cv, t, 1.4, 9, "Folge für mehr *Warum eigentlich?*", 640, size=62)
    if t > 0.6:
        pill(cv, "Wusstest du das? Schreib's in die Kommentare!", 540, 790, GOLD,
             scale=ease_out_back(prog(t, 0.6, 0.95)), size=40)
    return cv


VIDEO = Video([
    (3.4, s1_einstieg, [(0.0, "Dieses winzige Loch im Kuli-Deckel kann Leben retten.")]),
    (5.0, s2_kauen, [(0.2, "Viele kauen auf Deckeln herum – besonders Kinder. Und manchmal wird einer verschluckt.")]),
    (4.0, s3_blockiert, [(0.2, "Rutscht er in die Luftröhre, kann er sie verstopfen.")]),
    (5.0, s4_luft, [(0.2, "Durch das Loch kommt trotzdem noch etwas Luft – oft genug, bis Hilfe da ist.")]),
    (4.6, s5_norm, [(0.2, "Deshalb schreibt eine internationale Norm vor: Kappen müssen Luft durchlassen.")]),
    (5.4, s6_kuli_loch, [(0.2, "Und das zweite Loch – direkt am Kuli? Es lässt Luft hinein, wenn die Tinte weniger wird.")]),
    (5.0, s7_unterdruck, [(0.2, "Ohne das Loch entstünde ein Unterdruck – und der Kuli würde aufhören zu schreiben.")]),
    (3.6, s8_zwei, [(0.2, "Zwei winzige Löcher. Und kaum jemand kennt den Grund.")]),
    (3.2, s9_ende, [(0.2, "Hättest du es gewusst?"),
                    (1.5, "Folge für mehr: Warum eigentlich?")]),
])

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=1.8)
