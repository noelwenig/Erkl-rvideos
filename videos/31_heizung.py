"""Reihe „Du machst das falsch!“: Du drehst die Heizung falsch auf.  (9:16, ~36 s)

Rendern:   python3 videos/31_heizung.py
Vorschau:  python3 videos/31_heizung.py --stills
"""
import math
import os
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

ROOM = ((0, "#1d1430"), (0.6, "#2a1c3e"), (1, "#3a2448"))
HOT = ((0, "#3a1410"), (0.6, "#5a1e14"), (1, "#7a2a18"))
RED = "#ff3b3b"
GREEN = "#2ecc71"
GOLD = "#FFD23F"
ORANGE = "#ff8a3d"
BLUE = "#4fa3ff"
WHITE = "#ffffff"
INK = "#14213d"
RAD = "#eef0f4"
CURTAIN = "#8a3a5a"

LABELS = ["", "1", "2", "3", "4", "5"]
TEMPS = ["6°", "12°", "16°", "20°", "24°", "28°"]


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
    img = Image.new("RGBA", (560 * S, 220 * S), (0, 0, 0, 0))
    ip = Pen(img)
    ip.rrect((10, 10, 550, 210), 24, "#fff6eeee", col, 14)
    place(img, text_sprite(text, 130, color=col, stroke=0), 280, 110)
    img = img.rotate(10, expand=True, resample=Image.BILINEAR)
    place(cv, img, x, y, scale, alpha)


def check(p, x, y, r, k=1.0, col=GREEN):
    if k <= 0.02:
        return
    p.circle(x, y, r * k, col)
    p.line([(x - r * 0.45, y), (x - r * 0.1, y + r * 0.35), (x + r * 0.5, y - r * 0.35)], WHITE, r * 0.2 * k)


def knob(p, cv, x, y, r, val, temps=0.0, hl=None):
    """Thermostatkopf von vorne; Wert `val` (0=*, 1..5) steht oben an der Markierung."""
    p.circle(x, y + 10, r + 6, "#b8bcc8")
    p.circle(x, y, r, WHITE)
    for i in range(24):
        a = 2 * math.pi * i / 24
        p.line([(x + r * 0.9 * math.cos(a), y + r * 0.9 * math.sin(a)),
                (x + r * 0.98 * math.cos(a), y + r * 0.98 * math.sin(a))], "#d6d9e2", 6)
    p.circle(x, y, r * 0.42, "#f3f4f8", "#dfe2ea", 4)
    for i, lab in enumerate(LABELS):
        a = math.radians(-90 + (i - val) * 42)
        lx, ly = x + r * 0.7 * math.cos(a), y + r * 0.7 * math.sin(a)
        if abs(i - val) > 3.4:
            continue
        col = RED if (hl is not None and i == hl) else INK
        txt = TEMPS[i] if temps > 0.5 else lab
        if not txt:
            p.circle(lx, ly, r * 0.04, INK)
            continue
        size = int(r * (0.2 if temps > 0.5 else 0.28))
        k = abs(temps - 0.5) * 2
        place(cv, text_sprite(txt, size, color=col, stroke=0, weight="black"), lx, ly, 1.0, k)
    p.poly([(x - 18, y - r - 40), (x + 18, y - r - 40), (x, y - r - 12)], RED)


def radiator(p, x, y, w, h, heat=0.0, n=8):
    col = mix(RAD, "#ffb08a", heat * 0.55)
    p.rrect((x - w / 2 - 10, y - h / 2 + 30, x + w / 2 + 10, y - h / 2 + 60), 12, mix(col, INK, 0.1))
    p.rrect((x - w / 2 - 10, y + h / 2 - 60, x + w / 2 + 10, y + h / 2 - 30), 12, mix(col, INK, 0.1))
    rw = w / n
    for i in range(n):
        rx = x - w / 2 + i * rw
        p.rrect((rx + 6, y - h / 2, rx + rw - 6, y + h / 2), rw / 2 - 6, col)
        p.rrect((rx + rw * 0.3, y - h / 2 + 20, rx + rw * 0.42, y + h / 2 - 20), 6, mix(col, WHITE, 0.6))
    p.rrect((x + w / 2 + 6, y - h / 2 + 40, x + w / 2 + 60, y - h / 2 + 90), 10, "#c9ccd6")
    p.circle(x + w / 2 + 70, y - h / 2 + 65, 38, WHITE, "#b8bcc8", 4)


def waves(p, x, y, w, t, k=1.0, top=None, col=ORANGE, bg="#2a1c3e"):
    if k <= 0:
        return
    for i in range(5):
        u = (t * 0.8 + i / 5) % 1.0
        xx = x - w / 2 + (i + 0.5) * w / 5
        rise = 260 if top is None else top
        pts = [(xx + 14 * math.sin(v * 8 + t * 4 + i), y - u * rise - v * 70) for v in [j / 8 for j in range(9)]]
        p.line(pts, mix(bg, col, (1 - u) * k), 7)


def thermo(p, cv, x, y, val, vmin=10, vmax=30, h=520):
    p.rrect((x - 34, y - h, x + 34, y), 34, WHITE)
    p.circle(x, y + 24, 58, WHITE)
    u = (val - vmin) / (vmax - vmin)
    col = ORANGE if val < 24 else RED
    p.rrect((x - 18, y - 20 - (h - 40) * u, x + 18, y), 18, col)
    p.circle(x, y + 24, 42, col)
    z = y - 20 - (h - 40) * (20 - vmin) / (vmax - vmin)
    p.line([(x - 60, z), (x + 60, z)], GREEN, 6)
    place(cv, text_sprite("20 °C", 40, color=GREEN, stroke=0), x + 150, z)
    place(cv, text_sprite(f"{int(round(val))} °C", 64, color=WHITE), x, y - h - 60)


# ------------------------------------------------------------ Szenen
def s1_hook(t):
    cv = canvas(HOT)
    p = Pen(cv)
    val = lerp(3, 5, ease_in_out(prog(t, 0.0, 0.5)))
    knob(p, cv, 540, 1250, 330, val, hl=5)
    slam = 0.6
    if t > slam - 0.12:
        k = prog(t, slam - 0.12, slam)
        stamp(cv, 540, 1000, lerp(2.4, 1.0, ease_in_out(k)), min(1, 2 * k))
    shake = 16 * (1 - prog(t, slam, slam + 0.6)) if t > slam else 0
    return punch(cv, t, 0.5, 1.12, shake)


def s2_alle(t):
    cv = canvas(ROOM)
    p = Pen(cv)
    radiator(p, 470, 1450, 600, 380, heat=0.3)
    val = lerp(1, 5, ease_in_out(prog(t, 0.3, 1.4)))
    knob(p, cv, 540, 960, 190, val, hl=5)
    if t > 1.6:
        place(cv, text_sprite("schneller warm?", 64, color=GOLD), 540, 1730, ease_out_back(prog(t, 1.6, 1.95)))
    return punch(cv, t)


def s3_temps(t):
    cv = canvas(ROOM)
    p = Pen(cv)
    k = prog(t, 1.2, 1.9)
    knob(p, cv, 540, 1200, 330, 2.5, temps=k)
    pill(cv, "keine Power-Stufen!", 540, 1680, RED, scale=ease_out_back(prog(t, 0.3, 0.65)), fg=WHITE, size=52)
    return punch(cv, t)


def s4_skala(t):
    cv = canvas(ROOM)
    p = Pen(cv)
    for i in range(1, 6):
        y = 1660 - (i - 1) * 190
        k = ease_out_back(prog(t, 0.1 + i * 0.12, 0.4 + i * 0.12))
        if k <= 0.02:
            continue
        on = (i == 3 and t > 0.4) or (i == 5 and t > 1.7)
        col = (GREEN if i == 3 else RED) if on else "#4a3a5e"
        p.rrect((200, y - 70, 880, y + 70), 36, col)
        place(cv, text_sprite(str(i), 80, color=WHITE), 290, y, k)
        place(cv, text_sprite(f"≈ {TEMPS[i]}C", 70, color=WHITE), 640, y, k)
    return punch(cv, t)


def s5_ventil(t):
    cv = canvas(ROOM)
    p = Pen(cv)
    for x, v in ((290, 3), (790, 5)):
        h = prog(t, 0.6, 2.2)
        radiator(p, x, 1420, 380, 360, heat=h, n=5)
        waves(p, x, 1220, 380, t, h)
        knob(p, cv, x, 900, 120, v)
    if t > 2.4:
        pill(cv, "gleich schnell warm!", 540, 1750, GOLD, scale=ease_out_back(prog(t, 2.4, 2.75)), size=54)
    return punch(cv, t)


def s6_zuwarm(t):
    cv = blend_hot(t)
    p = Pen(cv)
    val = lerp(18, 28, ease_in_out(prog(t, 0.2, 2.6)))
    thermo(p, cv, 720, 1650, val)
    radiator(p, 300, 1500, 300, 340, heat=1.0, n=4)
    waves(p, 300, 1310, 300, t, 1.0, bg="#4a1a14")
    if val > 25:
        pill(cv, "viel zu warm!", 540, 820, RED, scale=ease_out_back(prog(t, 2.0, 2.35)), fg=WHITE, size=58)
    return punch(cv, t)


def blend_hot(t):
    from ev.engine import blend_canvas
    return blend_canvas(ROOM, HOT, ease_in_out(prog(t, 0.5, 2.6)))


def s7_sparen(t):
    cv = canvas(ROOM)
    p = Pen(cv)
    k = ease_out_back(prog(t, 0.1, 0.45))
    place(cv, text_sprite("*−1 °C*", 150, hl=BLUE), 540, 950, k)
    p.arrow(540, 1060, 540, 1230, WHITE, 12, 36) if t > 0.6 else None
    k2 = ease_out_back(prog(t, 0.9, 1.3))
    if k2 > 0.02:
        p.circle(540, 1450, 190 * k2, GOLD)
        p.circle(540, 1450, 150 * k2, "#ffe27a")
        place(cv, text_sprite("−6 %", int(110), color=INK, stroke=0), 540, 1450, k2)
        place(cv, text_sprite("Heizkosten", 54, color=WHITE), 540, 1720, k2)
    return punch(cv, t)


def s8_vorhang(t):
    cv = canvas(ROOM)
    p = Pen(cv)
    radiator(p, 540, 1500, 560, 360, heat=1.0)
    stuck = ease_out(prog(t, 0.6, 1.6))
    waves(p, 540, 1310, 560, t, 1.0, top=lerp(260, 60, stuck))
    # Vorhang fällt herunter
    yb = lerp(780, 1520, ease_out(prog(t, 0.2, 1.0)))
    for i in range(7):
        x = 160 + i * 110
        p.rrect((x, 780, x + 120, yb), 40, mix(CURTAIN, "#000000", 0.15 * (i % 2)))
    p.rrect((120, 770, 960, 800), 12, "#c9a46a")
    if t > 1.6:
        place(cv, glow(140, RED, 0.7), 540, 1300)
        pill(cv, "Wärme staut sich", 540, 1820, RED, scale=ease_out_back(prog(t, 1.6, 1.95)), fg=WHITE, size=50)
    pill(cv, "Fehler 2", 180, 700, RED, scale=ease_out_back(prog(t, 0.1, 0.4)), fg=WHITE, size=46)
    return punch(cv, t)


def s9_richtig(t):
    cv = canvas(ROOM)
    p = Pen(cv)
    radiator(p, 470, 1500, 560, 360, heat=0.8)
    waves(p, 470, 1310, 560, t, 0.8)
    knob(p, cv, 540, 950, 180, lerp(5, 3, ease_in_out(prog(t, 0.2, 1.0))))
    check(p, 880, 760, 70, ease_out_back(prog(t, 1.0, 1.35)))
    pill(cv, "auf 3 + frei lassen", 540, 1780, GREEN, scale=ease_out_back(prog(t, 1.3, 1.65)), fg=WHITE, size=52)
    return punch(cv, t)


def s10_ende(t):
    cv = canvas(HOT)
    p = Pen(cv)
    knob(p, cv, 540, 1250, 330, 3)
    k = ease_out_back(prog(t, 0.2, 0.5))
    if k > 0.02:
        bx, by = 860, 820
        s = k * (1 + 0.06 * math.sin(t * 8))
        p.poly([(bx - 80 * s, by - 110 * s), (bx + 80 * s, by - 110 * s), (bx + 80 * s, by + 110 * s),
                (bx, by + 50 * s), (bx - 80 * s, by + 110 * s)], GOLD)
        pill(cv, "Speichern nicht vergessen!", 380, 820, WHITE, scale=k, size=40)
    return punch(cv, t)


SCENES = [
    (2.2, s1_hook, [(0.0, "Stopp! Du drehst die Heizung falsch auf!")]),
    (3.4, s2_alle, [(0.1, "Fast jeder dreht auf Fünf – damit es schneller warm wird.")]),
    (3.4, s3_temps, [(0.1, "Aber die Zahlen sind keine Power-Stufen. Sie stehen für Temperaturen.")]),
    (3.2, s4_skala, [(0.1, "Drei heißt ungefähr zwanzig Grad. Fünf bis zu achtundzwanzig!")]),
    (4.0, s5_ventil, [(0.1, "Ist das Zimmer kalt, geht das Ventil sowieso ganz auf – egal ob auf Drei oder Fünf.")]),
    (3.4, s6_zuwarm, [(0.1, "Auf Fünf heizt sie nur länger weiter – bis es viel zu warm ist.")]),
    (3.0, s7_sparen, [(0.1, "Dabei spart jedes Grad weniger rund sechs Prozent Heizkosten.")]),
    (3.6, s8_vorhang, [(0.1, "Fehler zwei: Sofa oder Vorhang vor der Heizung. Dann staut sich die Wärme.")]),
    (2.8, s9_richtig, [(0.1, "Also: auf Drei stellen und die Heizung frei lassen.")]),
    (2.4, s10_ende, [(0.1, "Speicher dir das! Und folge für mehr.")]),
]


def _sfx():
    starts = [sum(d for d, _, _ in SCENES[:i]) for i in range(len(SCENES))]
    out = [(s, "whoosh", 0.35) for s in starts[1:]]
    out += [(starts[0] + 0.48, "stamp", 0.7),
            (starts[1] + 1.6, "pop", 0.45),
            (starts[2] + 0.3, "wrong", 0.35),
            (starts[3] + 0.4, "pop", 0.45), (starts[3] + 1.7, "pop", 0.45),
            (starts[4] + 2.4, "ding", 0.45),
            (starts[5] + 2.0, "wrong", 0.35),
            (starts[6] + 0.9, "ding", 0.5),
            (starts[7] + 1.6, "wrong", 0.35),
            (starts[8] + 1.0, "ding", 0.45),
            (starts[9] + 0.2, "pop", 0.5)]
    return out


VIDEO = Video(SCENES, sfx=_sfx())
VIDEO.overlay = word_captions(VIDEO, y=520)

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=1.0)
