"""Folge 20: Warum ist der Weihnachtsmann rot?  (9:16, ~38 s)

Rendern:   python3 videos/20_weihnachtsmann.py            (ElevenLabs, Stimme Brian, ausdrucksstark, 12 % schneller)
Vorschau:  python3 videos/20_weihnachtsmann.py --stills

Hook: Weihnachtsmann ab Bild 1, Schild „Erfunden von Coca-Cola?“, Stempel „FALSCH!“ knallt drauf (Wackeln).
Keine echten Logos – der Markenname wird nur gesprochen/geschrieben.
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

NIGHT = ((0, "#0b1430"), (0.6, "#1a2a5a"), (1, "#2a3a70"))
SEPIA = ((0, "#3b2a1a"), (0.6, "#5a4128"), (1, "#2e2014"))
WARM = ((0, "#5a1420"), (0.6, "#7a1e2c"), (1, "#4a0f18"))
RED = "#d62828"
GREEN = "#2a9d5c"
BROWN = "#8a5a3a"
BLUE = "#3a6fd8"
GOLD = "#FFD23F"
SKIN = "#f6c9a8"
WHITE = "#ffffff"
INK = "#1a0f08"

rng = random.Random(20)
SNOW = [(rng.uniform(0, 1080), rng.uniform(0, 1), rng.uniform(3, 9), rng.uniform(0, 6.3)) for _ in range(110)]


def pill(cv, text, cx, cy, color, alpha=1.0, scale=1.0, size=42, fg=INK):
    spr = text_sprite(text, size, weight="bold", stroke=0, color=fg, max_w=900)
    w, h = spr.width / S + 52, spr.height / S + 24
    img = Image.new("RGBA", (int(w * S) + 4, int(h * S) + 4), (0, 0, 0, 0))
    Pen(img).rrect((0, 0, w, h), h / 2, color)
    place(img, spr, w / 2, h / 2)
    place(cv, img, cx, cy, scale, alpha)


def cam(cv, t, z0=1.0, zoom_dur=0.7, shake_at=None, shake_dur=0.6, amp=20):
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


def snowy(t, stops=NIGHT, ground=True):
    cv = canvas(stops)
    p = Pen(cv)
    for x, ph, r, w in SNOW:
        y = (ph * 1920 + t * 90) % 1920
        p.circle(x + 25 * math.sin(t * 1.2 + w), y, r, mix(stops[1][1], "#ffffff", 0.85))
    if ground:
        pts = [(x, 1700 + 18 * math.sin(x / 90)) for x in range(0, 1101, 30)]
        p.poly(pts + [(1080, 1920), (0, 1920)], "#eef4fb")
    return cv


# ------------------------------------------------------------ Figuren
def santa(p, x, y, s=1.0, col=RED, mood=1.0):
    """Weihnachtsmann, Mitte des Bauchs bei (x, y)."""
    fur = "#f6f6f2"
    dark = mix(col, "#000000", 0.25)
    p.rrect((x - 70 * s, y + 120 * s, x - 20 * s, y + 230 * s), 14 * s, dark)        # Beine
    p.rrect((x + 20 * s, y + 120 * s, x + 70 * s, y + 230 * s), 14 * s, dark)
    p.rrect((x - 90 * s, y + 210 * s, x - 10 * s, y + 250 * s), 16 * s, "#1a1a1a")    # Stiefel
    p.rrect((x + 10 * s, y + 210 * s, x + 90 * s, y + 250 * s), 16 * s, "#1a1a1a")
    p.line([(x - 120 * s, y - 60 * s), (x - 175 * s, y + 40 * s)], col, 50 * s)       # Arme
    p.line([(x + 120 * s, y - 60 * s), (x + 175 * s, y + 40 * s)], col, 50 * s)
    p.circle(x - 178 * s, y + 52 * s, 26 * s, "#f2f2f2")
    p.circle(x + 178 * s, y + 52 * s, 26 * s, "#f2f2f2")
    p.ellipse((x - 150 * s, y - 140 * s, x + 150 * s, y + 150 * s), col)               # Bauch
    p.rrect((x - 18 * s, y - 130 * s, x + 18 * s, y + 140 * s), 10 * s, fur)
    p.rrect((x - 148 * s, y + 20 * s, x + 148 * s, y + 60 * s), 6 * s, "#1a1a1a")      # Gürtel
    p.rrect((x - 30 * s, y + 14 * s, x + 30 * s, y + 66 * s), 6 * s, GOLD)
    p.rrect((x - 16 * s, y + 26 * s, x + 16 * s, y + 54 * s), 4 * s, "#1a1a1a")
    hx, hy = x, y - 230 * s
    p.circle(hx, hy, 78 * s, SKIN)                                                     # Kopf
    p.poly([(hx - 90 * s, hy - 10 * s), (hx + 90 * s, hy - 10 * s), (hx + 70 * s, hy + 110 * s),
            (hx, hy + 170 * s), (hx - 70 * s, hy + 110 * s)], fur)                     # Bart
    for dx in (-60, -20, 20, 60):
        p.circle(hx + dx * s, hy + 20 * s, 34 * s, fur)
    p.ellipse((hx - 55 * s, hy - 6 * s, hx - 2 * s, hy + 24 * s), fur)                 # Schnurrbart
    p.ellipse((hx + 2 * s, hy - 6 * s, hx + 55 * s, hy + 24 * s), fur)
    p.circle(hx, hy - 10 * s, 14 * s, "#f2a08a")
    p.circle(hx - 32 * s, hy - 36 * s, 8 * s, INK)
    p.circle(hx + 32 * s, hy - 36 * s, 8 * s, INK)
    if mood > 0.5:
        p.circle(hx - 52 * s, hy - 12 * s, 12 * s, "#f5a6a0")
        p.circle(hx + 52 * s, hy - 12 * s, 12 * s, "#f5a6a0")
    p.poly([(hx - 80 * s, hy - 60 * s), (hx + 80 * s, hy - 60 * s), (hx + 120 * s, hy - 170 * s),
            (hx + 10 * s, hy - 150 * s)], col)                                         # Mütze
    p.rrect((hx - 90 * s, hy - 82 * s, hx + 90 * s, hy - 50 * s), 16 * s, fur)
    p.circle(hx + 125 * s, hy - 170 * s, 26 * s, fur)


def bishop(p, x, y, s=1.0):
    robe, gold = "#b3202f", GOLD
    p.poly([(x - 90 * s, y - 160 * s), (x + 90 * s, y - 160 * s), (x + 150 * s, y + 260 * s),
            (x - 150 * s, y + 260 * s)], robe)
    p.rrect((x - 22 * s, y - 160 * s, x + 22 * s, y + 260 * s), 6 * s, gold)
    p.line([(x + 150 * s, y + 260 * s), (x + 150 * s, y - 330 * s)], gold, 12 * s)       # Stab
    p.d.arc([(x + 110 * s) * S, (y - 400 * s) * S, (x + 190 * s) * S, (y - 320 * s) * S], 180, 360,
            fill=(255, 210, 63, 255), width=int(12 * s * S))
    hx, hy = x, y - 230 * s
    p.circle(hx, hy, 70 * s, SKIN)
    p.poly([(hx - 75 * s, hy + 5 * s), (hx + 75 * s, hy + 5 * s), (hx, hy + 160 * s)], "#f2f2f2")
    p.circle(hx - 26 * s, hy - 20 * s, 7 * s, INK)
    p.circle(hx + 26 * s, hy - 20 * s, 7 * s, INK)
    p.poly([(hx - 70 * s, hy - 50 * s), (hx + 70 * s, hy - 50 * s), (hx + 50 * s, hy - 190 * s), (hx, hy - 230 * s),
            (hx - 50 * s, hy - 190 * s)], "#f6efe0")                                    # Mitra
    p.rrect((hx - 8 * s, hy - 220 * s, hx + 8 * s, hy - 50 * s), 3 * s, gold)


def frame(p, x, y, w, h, bg="#f3e6c8"):
    p.rrect((x - w / 2 - 22, y - h / 2 - 22, x + w / 2 + 22, y + h / 2 + 22), 10, "#b8862f")
    p.rrect((x - w / 2 - 8, y - h / 2 - 8, x + w / 2 + 8, y + h / 2 + 8), 6, "#8a6020")
    p.rrect((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 4, bg)


def stamp(cv, x, y, scale, alpha=1.0, text="FALSCH!"):
    spr = text_sprite(text, 120, color=RED, stroke=0)
    w, h = spr.width / S + 70, spr.height / S + 40
    img = Image.new("RGBA", (int(w * S), int(h * S)), (0, 0, 0, 0))
    Pen(img).rrect((8, 8, w - 8, h - 8), 18, "#fff6eeee", RED, 12)
    place(img, spr, w / 2, h / 2)
    img = img.rotate(12, expand=True, resample=Image.BILINEAR)
    place(cv, img, x, y, scale, alpha)


# ------------------------------------------------------------ 1 Einstieg (Hook)
def s1_einstieg(t):
    cv = snowy(t)
    p = Pen(cv)
    santa(p, 540, 1320, 1.25)
    if t > 0.15:
        pill(cv, "Erfunden von Coca-Cola?", 540, 760, WHITE, scale=ease_out_back(prog(t, 0.15, 0.45)), size=54)
    slam = 1.1
    if t > slam - 0.15:
        k = prog(t, slam - 0.15, slam)
        stamp(cv, 540, 1150, lerp(2.6, 1.0, ease_in_out(k)), min(1, k * 2))
    cv = cam(cv, t, z0=1.1, shake_at=slam, shake_dur=0.6)
    caption(cv, t, -1, 9, "Rot wegen *Coca-Cola*?", 470, size=104)
    return cv


# ------------------------------------------------------------ 2 Nikolaus
def s2_nikolaus(t):
    cv = canvas(SEPIA)
    p = Pen(cv)
    k = ease_out_back(prog(t, 0.2, 0.6))
    frame(p, 540, 1180, 640 * k, 860 * k, "#e8d2a8")
    if k > 0.6:
        bishop(p, 520, 1270, 1.0)
    place(cv, text_sprite("*ca. 300 n. Chr.*", 70, hl="#ffe0a0"), 540, 690, ease_out_back(prog(t, 0.8, 1.2)))
    if t > 3.0:
        pill(cv, "Bischöfe trugen oft Rot", 540, 1720, RED, scale=ease_out_back(prog(t, 3.0, 3.35)), fg=WHITE, size=50)
    caption(cv, t, 0.2, 9, "Vorbild: der heilige *Nikolaus*", 470, size=98)
    return cv


# ------------------------------------------------------------ 3 Grün, braun, blau
def mini_santa_frame(cv, x, y, col, k, label):
    if k <= 0:
        return
    img = Image.new("RGBA", (300 * S, 420 * S), (0, 0, 0, 0))
    ip = Pen(img)
    frame(ip, 150, 210, 250, 370)
    santa(ip, 150, 250, 0.45, col)
    place(cv, img, x, y, k)
    place(cv, text_sprite(label, 40, weight="bold", stroke=0, color=WHITE), x, y + 250 * k, k)


def s3_farben(t):
    cv = canvas(WARM)
    for i, (col, lab) in enumerate(((GREEN, "grün"), (BROWN, "braun"), (BLUE, "blau"))):
        k = ease_out_back(prog(t, 0.3 + i * 0.6, 0.65 + i * 0.6))
        mini_santa_frame(cv, 190 + i * 350, 1180, col, k, lab)
    place(cv, text_sprite("*1800er*", 80, hl=GOLD), 540, 760, ease_out_back(prog(t, 0.2, 0.5)))
    caption(cv, t, 0.2, 9, "Früher: *grün*, *braun*, *blau*", 470, size=100)
    return cv


# ------------------------------------------------------------ 4 Schon um 1900 rot
def s4_rot1900(t):
    cv = canvas(WARM)
    p = Pen(cv)
    k = ease_out_back(prog(t, 0.2, 0.6))
    if k > 0:
        img = Image.new("RGBA", (520 * S, 700 * S), (0, 0, 0, 0))
        ip = Pen(img)
        frame(ip, 260, 350, 440, 620)
        santa(ip, 260, 400, 0.78, RED)
        place(cv, img, 540, 1080, k)
    place(cv, text_sprite("*um 1900*", 80, hl=GOLD), 540, 680, ease_out_back(prog(t, 0.6, 0.95)))
    # Zeitstrahl
    x0, x1, y = 140, 940, 1620
    m = ease_out(prog(t, 1.4, 2.6))
    p.line([(x0, y), (lerp(x0, x1, m), y)], WHITE, 8)
    if m > 0:
        p.circle(x0, y, 16, RED)
        place(cv, text_sprite("1900", 40, weight="bold", stroke=0, color=WHITE), x0 + 10, y + 50)
    if m > 0.98:
        p.circle(x1, y, 16, GOLD)
        place(cv, text_sprite("1931", 40, weight="bold", stroke=0, color=WHITE), x1 - 10, y + 50)
        pill(cv, "Jahrzehnte vorher!", 540, y - 70, GOLD, scale=ease_out_back(prog(t, 2.6, 2.95)), size=46)
    caption(cv, t, 0.2, 9, "Schon *um 1900* oft rot!", 470, size=100)
    return cv


# ------------------------------------------------------------ 5 Werbung 1931 macht ihn weltberühmt
SPOTS = [(220, 980), (420, 900), (650, 960), (860, 1050), (300, 1250), (540, 1180), (780, 1300), (480, 1420),
         (900, 1400), (180, 1450)]


def s5_werbung(t):
    cv = canvas(NIGHT)
    p = Pen(cv)
    # Weltkarte (einfach)
    for dx, dy, rx, ry in ((-300, -100, 170, 120), (-200, 180, 90, 150), (60, -120, 130, 90), (120, 120, 110, 170),
                           (330, -60, 200, 120), (380, 260, 90, 60)):
        p.ellipse((540 + dx - rx, 1180 + dy - ry, 540 + dx + rx, 1180 + dy + ry), "#2a4a8a")
    k = ease_out_back(prog(t, 0.2, 0.6))
    if t < 2.8:
        img = Image.new("RGBA", (480 * S, 640 * S), (0, 0, 0, 0))
        ip = Pen(img)
        ip.rrect((10, 10, 470, 630), 20, "#fff4e0")
        ip.rrect((10, 10, 470, 110), 20, RED)
        santa(ip, 240, 420, 0.62, RED)
        place(img, text_sprite("WERBUNG 1931", 44, color=WHITE, stroke=0), 240, 60)
        place(cv, img, 540, 1180, k, 1 - prog(t, 2.4, 2.8))
    for i, (x, y) in enumerate(SPOTS):
        kk = ease_out_back(prog(t, 2.6 + i * 0.15, 2.9 + i * 0.15))
        if kk <= 0:
            continue
        img = Image.new("RGBA", (140 * S, 180 * S), (0, 0, 0, 0))
        ip = Pen(img)
        ip.rrect((4, 4, 136, 176), 10, "#fff4e0")
        ip.rrect((4, 4, 136, 34), 10, RED)
        santa(ip, 70, 120, 0.16, RED)
        place(cv, img, x, y, kk)
    if t > 4.6:
        pill(cv, "weltberühmt", 540, 1700, GOLD, scale=ease_out_back(prog(t, 4.6, 4.95)), size=54)
    caption(cv, t, 0.2, 9, "Ab *1931*: Werbung macht ihn *weltberühmt*", 470, size=86)
    return cv


# ------------------------------------------------------------ 6 Fazit
def s6_fazit(t):
    cv = snowy(t)
    k1 = ease_out_back(prog(t, 0.3, 0.65))
    k2 = ease_out_back(prog(t, 1.6, 1.95))
    pill(cv, "erfunden: NEIN", 540, 1000, RED, scale=k1, fg=WHITE, size=88)
    pill(cv, "berühmt gemacht: JA", 540, 1280, GREEN, scale=k2, fg=WHITE, size=88)
    caption(cv, t, 0.2, 9, "Nicht *erfunden* – aber *berühmt* gemacht", 470, size=90)
    return cv


# ------------------------------------------------------------ 7 Ende (Loop + Kommentar-Frage)
def s7_ende(t):
    cv = snowy(t)
    p = Pen(cv)
    santa(p, 540, 1320, 1.25)
    caption(cv, t, 0.1, 9, "Hättest du's *gewusst*?", 430, size=100)
    caption(cv, t, 1.4, 9, "Folge für mehr *Warum eigentlich?*", 640, size=62)
    if t > 0.6:
        pill(cv, "Hättest du's gedacht? Schreib's in die Kommentare!", 540, 790, GOLD,
             scale=ease_out_back(prog(t, 0.6, 0.95)), size=40)
    return cv


VIDEO = Video([
    (3.6, s1_einstieg, [(0.0, "Der Weihnachtsmann ist rot, weil Coca-Cola ihn so erfunden hat? Falsch!")]),
    (6.2, s2_nikolaus, [(0.2, "Sein Vorbild ist der heilige Nikolaus – ein Bischof, der vor über 1.600 Jahren lebte. Und Bischöfe trugen oft Rot.")]),
    (4.6, s3_farben, [(0.2, "Im 19. Jahrhundert malten Zeichner den Weihnachtsmann mal grün, mal braun, mal blau.")]),
    (4.4, s4_rot1900, [(0.2, "Aber schon um 1900 war er auf vielen Bildern rot – Jahrzehnte vor der Cola-Werbung.")]),
    (7.0, s5_werbung, [(0.2, "Was stimmt: Ab 1931 machte Coca-Cola mit riesigen Werbekampagnen genau diesen Weihnachtsmann weltberühmt – dick, fröhlich, mit weißem Rauschebart.")]),
    (4.0, s6_fazit, [(0.2, "Erfunden hat Coca-Cola ihn also nicht. Aber berühmt gemacht.")]),
    (3.2, s7_ende, [(0.2, "Hättest du es gewusst?"),
                    (1.5, "Folge für mehr: Warum eigentlich?")]),
])

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=1.6)
