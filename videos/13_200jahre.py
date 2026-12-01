"""Folge 13: Was wäre, wenn alle Menschen 200 Jahre alt werden?  (9:16, Kurzformat ~40 s)

Rendern:   python3 videos/13_200jahre.py            (ElevenLabs, Stimme Brian, 12 % schneller)
Vorschau:  python3 videos/13_200jahre.py --stills

Hook: Geburtstagstorte – Kerzen vermehren sich ab Bild 1 von 1 auf 200, dann Aufflammen + Wackeln.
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

PARTY = ((0, "#1e0f3a"), (0.55, "#3a1a66"), (1, "#5a2a7a"))
NIGHT = ((0, "#0b1030"), (0.6, "#162058"), (1, "#22306e"))
CITY = ((0, "#ff9f6b"), (0.5, "#ffc28a"), (1, "#ffe0b8"))
OFFICE = ((0, "#dfe6f2"), (0.6, "#eef2f8"), (1, "#f7f9fc"))
XMAS = ((0, "#3a0f1a"), (0.55, "#5a1a26"), (1, "#2a0a12"))
GOLD = "#FFD23F"
ORANGE = "#FF9F43"
RED = "#ff4d5e"
GREEN = "#3ddc84"
SKIN = "#f6c9a8"
INK = "#160a26"

rng = random.Random(13)
CONFETTI = [(rng.uniform(0, 1080), rng.uniform(0, 1), rng.choice([GOLD, "#ff6bd6", "#5fe0ff", "#7ee081", ORANGE]),
             rng.uniform(0, 6.3)) for _ in range(70)]


def pill(cv, text, cx, cy, color, alpha=1.0, scale=1.0, size=42, fg=INK):
    spr = text_sprite(text, size, weight="bold", stroke=0, color=fg, max_w=900)
    w, h = spr.width / S + 52, spr.height / S + 24
    img = Image.new("RGBA", (int(w * S) + 4, int(h * S) + 4), (0, 0, 0, 0))
    Pen(img).rrect((0, 0, w, h), h / 2, color)
    place(img, spr, w / 2, h / 2)
    place(cv, img, cx, cy, scale, alpha)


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


def confetti(p, t, a=1.0):
    for x, ph, col, w in CONFETTI:
        y = (ph * 1920 + t * 220) % 1920
        xx = x + 30 * math.sin(t * 2 + w)
        ang = t * 4 + w
        dx, dy = 10 * math.cos(ang), 5 * math.sin(ang)
        p.poly([(xx - dx, y - dy), (xx + dx, y + dy), (xx + dx + 4, y + dy + 8), (xx - dx + 4, y - dy + 8)],
               mix("#3a1a66", col, a))


def person(p, x, y, s=1.0, shirt="#4f9cf0", hair="#3a2a1a", beard=False):
    p.rrect((x - 50 * s, y - 20 * s, x + 50 * s, y + 140 * s), 40 * s, shirt)
    p.circle(x, y - 70 * s, 50 * s, SKIN)
    p.d.pieslice([(x - 52 * s) * S, (y - 124 * s) * S, (x + 52 * s) * S, (y - 20 * s) * S], 180, 360,
                 fill=rgba(hair))
    p.circle(x - 17 * s, y - 68 * s, 5 * s, INK)
    p.circle(x + 17 * s, y - 68 * s, 5 * s, INK)
    if beard:
        p.poly([(x - 40 * s, y - 55 * s), (x + 40 * s, y - 55 * s), (x + 20 * s, y + 70 * s), (x, y + 95 * s),
                (x - 20 * s, y + 70 * s)], "#f2f2f2")


# ------------------------------------------------------------ Torte
CX, CY = 540, 1400


def cake(cv, t, n, flame_boost=0.0):
    p = Pen(cv)
    p.ellipse((CX - 360, CY + 220, CX + 360, CY + 300), "#2a1450")
    p.rrect((CX - 330, CY, CX + 330, CY + 260), 30, "#f7d9e8")
    p.ellipse((CX - 330, CY + 210, CX + 330, CY + 300), "#f7d9e8")
    for i in range(12):
        x = CX - 300 + i * 54
        p.ellipse((x - 26, CY - 10, x + 26, CY + 60 + 18 * (i % 2)), "#ff6bb0")
    p.ellipse((CX - 330, CY - 60, CX + 330, CY + 60), "#ffd1e6")
    # Kerzen
    cols = ["#5fe0ff", GOLD, "#7ee081", "#ff8a3d", "#b388ff"]
    for i in range(n):
        if n == 1:
            x, y = CX, CY - 5
        else:
            row, c = divmod(i, 25)
            x = CX - 290 + c * 24 + (row % 2) * 12
            y = CY + 40 - row * 14
            x = CX + (x - CX) * (1 - row * 0.05)
        h = 70 if n == 1 else 52
        w = 14 if n == 1 else 9
        p.rrect((x - w, y - h, x + w, y), 4, cols[i % 5])
        fh = (26 if n == 1 else 16) * (1 + 0.15 * math.sin(t * 20 + i)) * (1 + 2.5 * flame_boost)
        p.ellipse((x - w * 0.8, y - h - fh * 1.6, x + w * 0.8, y - h + 2), ORANGE)
        p.ellipse((x - w * 0.4, y - h - fh, x + w * 0.4, y - h), "#fff1a8")
    place(cv, glow(200 + 60 * min(n, 200) ** 0.5 + 400 * flame_boost, "#ffb347", 0.35 + 0.5 * flame_boost),
          CX, CY - 60)


# ------------------------------------------------------------ 1 Einstieg (Hook)
def s1_einstieg(t):
    cv = canvas(PARTY)
    p = Pen(cv)
    confetti(p, t)
    n = max(1, int(1 + 199 * ease_in_out(prog(t, 0.2, 2.2))))
    boom = 2.3
    boost = math.exp(-max(0, t - boom) * 3) if t > boom else 0
    cake(cv, t, n, boost)
    place(cv, text_sprite(f"*{n}*", 190, hl=GOLD), 540, 860, 1 + 0.15 * boost)
    place(cv, text_sprite("Jahr" if n == 1 else "Jahre", 56, weight="bold", stroke=0, color="#ffd9f0"), 540, 990)
    cv = cam(cv, t, z0=1.12, shake_at=boom, shake_dur=0.7)
    caption(cv, t, -1, 9, "Was, wenn *alle* 200 werden?", 470, size=100)
    return cv


# ------------------------------------------------------------ 2 Todesfälle
def s2_tote(t):
    cv = canvas(NIGHT)
    k = ease_in_out(prog(t, 2.0, 2.7))
    v = int(170000 * (1 - k))
    txt = f"{v:,}".replace(",", ".") if k < 0.98 else "≈ 0"
    col = mix("#ff8a8a", GREEN, k)
    place(cv, glow(300, col, 0.35), 540, 1120)
    place(cv, text_sprite(txt, 200, color=col), 540, 1120, 1 + 0.1 * math.sin(k * math.pi))
    place(cv, text_sprite("Todesfälle pro Tag (weltweit)", 48, weight="bold", stroke=0, color="#c9d2f0"), 540, 1290)
    if k > 0.98:
        pill(cv, "fast keiner stirbt mehr", 540, 1480, GREEN, scale=ease_out_back(prog(t, 2.8, 3.15)), size=48)
    caption(cv, t, 0.2, 9, "Heute: *170.000* pro Tag", 470, size=100)
    return cv


# ------------------------------------------------------------ 3 Dreimal so viele Menschen
PEOPLE = [(rng.uniform(0, 2 * math.pi), rng.uniform(300, 470), rng.choice(["#ff6b4a", "#4f9cf0", GOLD, GREEN,
                                                                              "#b388ff", "#ff6bd6"]))
          for _ in range(260)]


def earth(p, x, y, r):
    p.circle(x, y, r, "#2f6fd6")
    for dx, dy, rr in ((-80, -60, 90), (60, 40, 110), (-30, 130, 60), (110, -120, 50)):
        p.circle(x + dx * r / 260, y + dy * r / 260, rr * r / 260, "#3d9b5f")


def s3_menschen(t):
    cv = canvas(NIGHT)
    p = Pen(cv)
    k = ease_in_out(prog(t, 0.6, 3.6))
    n = int(lerp(80, 260, k))
    ex, ey = 540, 1220
    place(cv, glow(360, "#5aa8ff", 0.3), ex, ey)
    for ang, d, col in PEOPLE[:n]:
        x, y = ex + math.cos(ang) * d, ey + math.sin(ang) * d
        p.circle(x, y - 14, 11, SKIN)
        p.rrect((x - 11, y - 3, x + 11, y + 22), 8, col)
    earth(p, ex, ey, 260)
    bil = lerp(8.2, 26, k)
    place(cv, text_sprite(f"*{bil:.0f} Mrd.*" if k < 0.99 else "*≈ 26 Mrd.*", 110, hl=GOLD), 540, 760)
    if k > 0.99:
        pill(cv, "rund 3× so viele", 540, 1660, GOLD, scale=ease_out_back(prog(t, 3.7, 4.05)), size=50)
    caption(cv, t, 0.2, 9, "Irgendwann *3× so viele* Menschen", 470, size=92)
    return cv


# ------------------------------------------------------------ 4 Volle Städte
BUILD = [(60, 120, 300), (190, 110, 420), (310, 140, 360), (460, 120, 480), (590, 130, 340), (730, 120, 450),
         (860, 160, 380)]


def s4_stadt(t):
    cv = canvas(CITY)
    p = Pen(cv)
    g = 1 + 0.8 * ease_in_out(prog(t, 0.4, 3.0))
    for i, (x, w, h) in enumerate(BUILD):
        hh = h * g
        top = 1560 - hh
        p.rrect((x, top, x + w, 1560), 6, ["#5b4a7a", "#4a3a6a", "#6a5a8a"][i % 3])
        for r in range(int(hh / 50)):
            for c in range(int(w / 40)):
                p.rrect((x + 14 + c * 40, top + 20 + r * 50, x + 34 + c * 40, top + 40 + r * 50), 3,
                        "#ffd36b" if (r + c + i) % 3 else "#3a2a5a")
    p.poly([(0, 1560), (1080, 1560), (1080, 1920), (0, 1920)], "#3b3f4a")
    off = (t * 20) % 150
    for i in range(9):
        x = -60 + i * 150 + off
        col = ["#ff6b4a", "#4f9cf0", GOLD, GREEN][i % 4]
        p.rrect((x - 60, 1640, x + 60, 1690), 14, col)
        p.rrect((x - 35, 1615, x + 35, 1650), 12, col)
        p.circle(x - 35, 1695, 14, INK)
        p.circle(x + 35, 1695, 14, INK)
    for i, txt in enumerate(("Essen ×3", "Wasser ×3", "Wohnungen ×3")):
        t0 = 0.8 + i * 0.5
        pill(cv, txt, 540, 640 + i * 90, "#ffffff", scale=ease_out_back(prog(t, t0, t0 + 0.35)), size=48)
    caption(cv, t, 0.2, 9, "Städte *brechend voll*", 470, size=100)
    return cv


# ------------------------------------------------------------ 5 Rente
def s5_rente(t):
    cv = canvas(OFFICE)
    p = Pen(cv)
    x0, x1, y = 90, 990, 1150

    def X(age):
        return lerp(x0, x1, age / 200)

    work_end = lerp(67, 150, ease_in_out(prog(t, 2.8, 4.2)))
    p.rrect((X(0), y - 50, X(20), y + 50), 18, "#4f9cf0")
    p.rrect((X(20), y - 50, X(work_end), y + 50), 18, GREEN)
    p.rrect((X(work_end), y - 50, X(200), y + 50), 18, RED)
    for a in (0, 50, 100, 150, 200):
        p.line([(X(a), y + 60), (X(a), y + 85)], "#5a6075", 5)
        place(cv, text_sprite(str(a), 36, weight="bold", stroke=0, color="#3a4060"), X(a), y + 115)
    place(cv, text_sprite("Arbeit", 44, weight="bold", stroke=0, color="#1b6b3d"), (X(20) + X(work_end)) / 2,
          y - 100)
    place(cv, text_sprite("Rente", 44, weight="bold", stroke=0, color="#b3202f"), (X(work_end) + X(200)) / 2,
          y - 100)
    if t < 2.8:
        pill(cv, "133 Jahre Rente!", (X(67) + X(200)) / 2, y + 230, RED, scale=ease_out_back(prog(t, 0.8, 1.15)),
             fg="#ffffff", size=50)
    else:
        pill(cv, "viel länger arbeiten", 540, y + 230, GREEN, scale=ease_out_back(prog(t, 3.4, 3.75)), size=50)
    caption(cv, t, 0.2, 9, "Rente mit 67? *130 Jahre* Rente!", 470, size=92)
    return cv


# ------------------------------------------------------------ 6 Chef mit 150
def s6_chef(t):
    cv = canvas(OFFICE)
    p = Pen(cv)
    bob = 5 * math.sin(t * 2)
    cx, cy = 680, 1240
    person(p, cx, cy + bob, 2.3, shirt="#3a4060", hair="#e8e8e8", beard=True)
    for dx in (-40, 40):
        p.circle(cx + dx, cy - 160 + bob, 30, None, "#3a4060", 7)
    p.line([(cx - 10, cy - 160 + bob), (cx + 10, cy - 160 + bob)], "#3a4060", 6)
    p.rrect((330, 1420, 1040, 1490), 12, "#8a6a42")
    p.rrect((360, 1490, 400, 1760), 8, "#6a5032")
    p.rrect((970, 1490, 1010, 1760), 8, "#6a5032")
    p.rrect((500, 1500, 860, 1570), 10, GOLD)
    place(cv, text_sprite("CHEF · 150 Jahre", 38, weight="bold", stroke=0, color=INK), 680, 1535)
    person(p, 180, 1500, 1.35, shirt="#ff8a3d", hair="#5a3a1a")
    if t > 1.2:
        k = ease_out_back(prog(t, 1.2, 1.5))
        p.circle(210, 1180, 90 * k, "#ffffff")
        p.circle(185, 1290, 18 * k, "#ffffff")
        place(cv, text_sprite("seufz…", 38, weight="bold", stroke=0, color="#5a6075"), 210, 1180, k)
    caption(cv, t, 0.2, 9, "Dein Chef: *150* – und nie in Rente", 470, size=92)
    return cv


# ------------------------------------------------------------ 7 Weihnachten
FAMILY = [(170, 0.75, "#ff6bd6", "#5a3a1a", False), (290, 0.85, "#4f9cf0", "#5a3a1a", False),
          (410, 0.95, GREEN, "#3a2a1a", False), (530, 1.0, "#ff8a3d", "#7a7a7a", False),
          (650, 1.0, "#b388ff", "#a0a0a0", False), (770, 1.0, "#5fe0ff", "#d8d8d8", False),
          (890, 1.0, GOLD, "#f2f2f2", True)]
LIGHTS = [(rng.uniform(-1, 1), rng.uniform(0, 1), rng.choice([GOLD, RED, "#5fe0ff"])) for _ in range(18)]


def s7_weihnachten(t):
    cv = canvas(XMAS)
    p = Pen(cv)
    tx, ty = 900, 1000
    p.poly([(tx, ty - 330), (tx + 140, ty - 40), (tx - 140, ty - 40)], "#1f7a3e")
    p.poly([(tx, ty - 230), (tx + 180, ty + 120), (tx - 180, ty + 120)], "#1f7a3e")
    for dx, u, col in LIGHTS:
        y = ty - 280 + u * 380
        p.circle(tx + dx * (40 + u * 140), y, 9, col if (int(t * 3) + int(u * 10)) % 2 else mix(col, "#000000", 0.5))
    place(cv, text_sprite("★", 80, color=GOLD, stroke=0), tx, ty - 350)
    n = min(7, int(prog(t, 0.4, 3.0) * 7) + (1 if t > 0.4 else 0))
    for i, (x, s, shirt, hair, beard) in enumerate(FAMILY[:n]):
        k = ease_out_back(prog(t, 0.4 + i * 0.37, 0.7 + i * 0.37))
        person(p, x, 1430 - 60 * s + 40 * (1 - k), s * k if k > 0.05 else 0.05, shirt=shirt, hair=hair,
               beard=beard)
    p.rrect((90, 1440, 990, 1500), 14, "#f2e6d0")
    p.rrect((120, 1500, 160, 1700), 8, "#6a5032")
    p.rrect((920, 1500, 960, 1700), 8, "#6a5032")
    place(cv, text_sprite(f"*{max(1, n)}* " + ("Generation" if n <= 1 else "Generationen"), 70, hl=GOLD), 540, 1610)
    caption(cv, t, 0.2, 9, "Weihnachten mit *7 Generationen*", 470, size=92)
    return cv


# ------------------------------------------------------------ 8 Rekord
def s8_rekord(t):
    cv = canvas(PARTY)
    p = Pen(cv)
    confetti(p, t, 0.6)
    k = ease_out_back(prog(t, 0.2, 0.6))
    cx, cy = 540, 1180
    place(cv, glow(320, GOLD, 0.45), cx, cy)
    p.d.pieslice([(cx - 220 * k) * S, (cy - 320 * k) * S, (cx + 220 * k) * S, (cy + 120 * k) * S], 0, 180,
                 fill=(255, 210, 63, 255))
    p.rrect((cx - 220 * k, cy - 120 * k, cx + 220 * k, cy - 90 * k), 8, GOLD)
    p.rrect((cx - 40 * k, cy + 110 * k, cx + 40 * k, cy + 230 * k), 8, "#e0b52a")
    p.rrect((cx - 150 * k, cy + 230 * k, cx + 150 * k, cy + 290 * k), 12, "#8a6a2a")
    place(cv, text_sprite("122", 140, color=INK, stroke=0), cx, cy - 10, k)
    pill(cv, "echter Rekord: 122 Jahre", 540, 1620, "#ffffff", scale=ease_out_back(prog(t, 0.8, 1.15)), size=48)
    caption(cv, t, 0.2, 9, "Der echte Rekord: *122 Jahre*", 470, size=96)
    return cv


# ------------------------------------------------------------ 9 Ende (Loop)
def s9_ende(t):
    cv = canvas(PARTY)
    p = Pen(cv)
    confetti(p, t)
    cake(cv, t, 1)
    caption(cv, t, 0.1, 9, "Hättest du's *gewusst*?", 430, size=100)
    caption(cv, t, 1.4, 9, "Folge für mehr *Warum eigentlich?*", 660, size=62)
    return cv


VIDEO = Video([
    (3.6, s1_einstieg, [(0.0, "Jeder will ewig leben. Aber was, wenn plötzlich alle Menschen 200 Jahre alt werden?")]),
    (4.2, s2_tote, [(0.2, "Heute sterben jeden Tag rund 170.000 Menschen. Auf einmal: fast keiner mehr.")]),
    (5.0, s3_menschen, [(0.2, "Kommen weiter so viele Babys auf die Welt, leben irgendwann rund dreimal so viele Menschen auf der Erde.")]),
    (4.6, s4_stadt, [(0.2, "Dreimal so viel Essen, Wasser und Wohnungen – die Städte wären brechend voll.")]),
    (5.2, s5_rente, [(0.2, "Rente mit 67? Dann gäbe es 130 Jahre lang Rente. Das kann keiner bezahlen – alle müssten viel länger arbeiten.")]),
    (4.0, s6_chef, [(0.2, "Und dein Chef? Der ist vielleicht 150 und geht einfach nie in Rente.")]),
    (4.2, s7_weihnachten, [(0.2, "Dafür säßen an Weihnachten bis zu sieben Generationen am Tisch.")]),
    (3.2, s8_rekord, [(0.2, "Der echte Rekord liegt übrigens bei 122 Jahren.")]),
    (3.0, s9_ende, [(0.2, "Hättest du es gewusst?"),
                    (1.5, "Folge für mehr: Warum eigentlich?")]),
])

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=1.6)
