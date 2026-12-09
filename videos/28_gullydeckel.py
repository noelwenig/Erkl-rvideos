"""Folge 28: Warum sind Gullydeckel rund?  (9:16, ~40 s)

„Warum eigentlich?“-Alltagsrätsel im neuen Stil: Wort-für-Wort-Untertitel (ev/shorts.py), Soundeffekte, schnelle Schnitte.

Rendern:   python3 videos/28_gullydeckel.py
Vorschau:  python3 videos/28_gullydeckel.py --stills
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

ASPHALT = ((0, "#2b2e36"), (0.6, "#33363f"), (1, "#2a2c33"))
BLUEPR = ((0, "#0e2a52"), (0.6, "#123466"), (1, "#0b2448"))
METAL = "#6b7180"
METAL_D = "#4a4f5c"
HOLE = "#0a0b10"
RED = "#ff3b3b"
GREEN = "#2ecc71"
GOLD = "#FFD23F"
WHITE = "#ffffff"
INK = "#14213d"

rng = random.Random(28)
GRAVEL = [(rng.uniform(0, 1080), rng.uniform(0, 1920), rng.uniform(1.5, 4)) for _ in range(400)]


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
    if k <= 0:
        return
    p.circle(x, y, r * k, col)
    p.line([(x - r * 0.45, y), (x - r * 0.1, y + r * 0.35), (x + r * 0.5, y - r * 0.35)], WHITE, r * 0.2 * k)


def street(t):
    cv = canvas(ASPHALT)
    p = Pen(cv)
    for x, y, r in GRAVEL:
        p.circle(x, y, r, "#3d414b")
    for i in range(4):
        y = 700 + i * 380
        p.rrect((520, y, 560, y + 200), 6, "#e8e8e8")
    return cv, p


def blueprint(t):
    cv = canvas(BLUEPR)
    p = Pen(cv)
    for i in range(0, 1081, 60):
        p.line([(i, 0), (i, 1920)], "#1a3f78", 2, caps=False)
    for j in range(0, 1921, 60):
        p.line([(0, j), (1080, j)], "#1a3f78", 2, caps=False)
    return cv, p


def round_cover(p, x, y, r, rot=0.0):
    p.circle(x, y, r + 14, "#8a8f9c")
    p.circle(x, y, r, METAL)
    for k in (0.75, 0.5, 0.25):
        p.circle(x, y, r * k, None, METAL_D, max(2, r * 0.04))
    for i in range(8):
        a = rot + i * math.pi / 4
        p.line([(x + r * 0.25 * math.cos(a), y + r * 0.25 * math.sin(a)),
                (x + r * 0.92 * math.cos(a), y + r * 0.92 * math.sin(a))], METAL_D, max(2, r * 0.035))


def rot_pts(pts, cx, cy, a):
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca) for x, y in pts]


def reuleaux(cx, cy, R, rot=0.0, n=24):
    """Reuleaux-Dreieck (gleich dick) mit Umkreisradius R."""
    vs = [(cx + R * math.cos(rot - math.pi / 2 + i * 2 * math.pi / 3),
           cy + R * math.sin(rot - math.pi / 2 + i * 2 * math.pi / 3)) for i in range(3)]
    side = R * math.sqrt(3)
    pts = []
    for i in range(3):
        c = vs[i]
        a1 = math.atan2(vs[(i + 1) % 3][1] - c[1], vs[(i + 1) % 3][0] - c[0])
        a2 = math.atan2(vs[(i + 2) % 3][1] - c[1], vs[(i + 2) % 3][0] - c[0])
        d = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
        for k in range(n + 1):
            a = a1 + d * k / n
            pts.append((c[0] + side * math.cos(a), c[1] + side * math.sin(a)))
    return pts, side


def calipers(p, cv, cx, cy, width, ang, col=GOLD):
    """Zwei parallele Backen im Abstand width, um ang gedreht."""
    ux, uy = math.cos(ang), math.sin(ang)
    nx, ny = -uy, ux
    for s in (-1, 1):
        mx, my = cx + ux * width / 2 * s, cy + uy * width / 2 * s
        p.line([(mx - nx * 300, my - ny * 300), (mx + nx * 300, my + ny * 300)], col, 8)
    p.arrow(cx, cy, cx + ux * (width / 2 - 10), cy + uy * (width / 2 - 10), col, 6, 18)
    p.arrow(cx, cy, cx - ux * (width / 2 - 10), cy - uy * (width / 2 - 10), col, 6, 18)


# ------------------------------------------------------------ Szenen
def s1_hook(t):
    cv, p = street(t)
    round_cover(p, 540, 1180, 300, t * 0.2)
    if t > 1.0:
        place(cv, text_sprite("?", 240, color=GOLD), 860, 820, ease_out_back(prog(t, 1.0, 1.4)))
    return punch(cv, t, 0.6, 1.2, 10 * (1 - prog(t, 0.2, 0.8)))


def s2_eckig(t):
    cv, p = street(t)
    cx, cy, a = 540, 1180, 300
    hole = [(cx - a, cy - a), (cx + a, cy - a), (cx + a, cy + a), (cx - a, cy + a)]
    p.poly(hole, HOLE)
    f = ease_in_out(prog(t, 0.8, 2.0))      # aufstellen + drehen
    d = ease_in_out(prog(t, 2.2, 3.2))      # fallen
    ang = math.pi / 4 * f
    sx = 1.0
    sy = lerp(1.0, 0.08, f)
    b = a + 24
    pts = [(-b * sx, -b * sy), (b * sx, -b * sy), (b * sx, b * sy), (-b * sx, b * sy)]
    sc = lerp(1.0, 0.25, d)
    pts = [(cx + x * sc, cy - 60 * f + y * sc + 200 * d) for x, y in pts]
    pts = rot_pts(pts, cx, cy - 60 * f + 200 * d, ang)
    if d < 0.98:
        p.poly(pts, mix(METAL, HOLE, d))
    if f > 0.9 and d < 0.1:
        p.line([hole[0], hole[2]], GOLD, 6)
    if d > 0.6:
        place(cv, text_sprite("PLUMPS!", 130, color=WHITE), 540, 1600, ease_out_back(prog(t, 3.0, 3.3)))
    shake = 16 * (1 - prog(t, 3.1, 3.7)) if t > 3.1 else 0
    return punch(cv, t, shake=shake)


def s3_diagonale(t):
    cv, p = blueprint(t)
    cx, cy, a = 540, 1180, 300
    p.rrect((cx - a, cy - a, cx + a, cy + a), 6, None, WHITE, 6)
    k1 = ease_out(prog(t, 0.3, 1.0))
    p.line([(cx - a, cy + a + 60), (cx - a + 2 * a * k1, cy + a + 60)], GOLD, 10)
    if k1 > 0.95:
        place(cv, text_sprite("Seite", 56, color=GOLD), cx, cy + a + 130)
    k2 = ease_out(prog(t, 1.2, 2.2))
    p.line([(cx - a, cy + a), (cx - a + 2 * a * k2, cy + a - 2 * a * k2)], RED, 10)
    if k2 > 0.95:
        place(cv, text_sprite("Diagonale", 56, color=RED), cx + 40, cy - 40)
        pill(cv, "Diagonale > Seite", 540, 760, WHITE, scale=ease_out_back(prog(t, 2.3, 2.6)), size=56)
    return punch(cv, t)


def s4_kreis(t):
    cv, p = blueprint(t)
    cx, cy, r = 540, 1180, 300
    round_cover(p, cx, cy, r)
    ang = t * 1.2
    calipers(p, cv, cx, cy, 2 * r, ang)
    place(cv, text_sprite("*immer gleich breit*", 80, hl=GOLD), 540, 1640, ease_out_back(prog(t, 0.6, 1.0)))
    check(p, 900, 780, 60, ease_out_back(prog(t, 2.6, 3.0)))
    return punch(cv, t)


def s5_ausrichten(t):
    cv, p = street(t)
    cx, cy, r = 540, 1180, 300
    p.circle(cx, cy, r + 14, HOLE)
    drop = ease_out_back(prog(t, 0.4, 1.4))
    rot = t * 3 * (1 - prog(t, 0.4, 1.4))
    round_cover(p, cx, lerp(cy - 400, cy, drop), r * lerp(1.15, 1.0, drop), rot)
    pill(cv, "nicht ausrichten nötig", 540, 1640, WHITE, scale=ease_out_back(prog(t, 1.5, 1.85)), size=50)
    check(p, 880, 800, 60, ease_out_back(prog(t, 1.6, 1.9)))
    return punch(cv, t)


def s6_rollen(t):
    cv, p = street(t)
    u = ease_in_out(prog(t, 0.2, 3.2))
    x = lerp(-200, 760, u)
    y = 1300
    r = 220
    rot = (x + 200) / r
    p.ellipse((x - 70, y - r, x + 70, y + r), METAL_D)
    p.rrect((x - 10, y - r, x + 40, y + r), 20, METAL)
    for i in range(6):
        a = rot + i * math.pi / 3
        p.line([(x + 20, y + r * 0.85 * math.sin(a)), (x + 20, y + r * 0.85 * math.sin(a) + 8)], "#9aa0ad", 10)
    p.rrect((-10, y + r, 1090, y + r + 20), 4, "#4a4f5c")
    place(cv, text_sprite("*50+ kg*", 110, hl=GOLD), 540, 800, ease_out_back(prog(t, 0.6, 1.0)))
    return punch(cv, t)


def s7_reuleaux(t):
    cv, p = blueprint(t)
    cx, cy, R = 540, 1180, 290
    rot = t * 0.9
    pts, side = reuleaux(cx, cy, R, rot)
    place(cv, glow(400, GOLD, 0.15), cx, cy)
    p.poly(pts, METAL, "#8a8f9c", 10)
    for k in (0.6, 0.3):
        p.poly([(cx + (x - cx) * k, cy + (y - cy) * k) for x, y in pts], None, METAL_D, 5)
    # Messbacken: Breite eines Reuleaux-Dreiecks ist überall gleich (= Seitenlänge)
    ang = -t * 1.3
    ux, uy = math.cos(ang), math.sin(ang)
    proj = [x * ux + y * uy for x, y in pts]
    mid = (max(proj) + min(proj)) / 2
    mx, my = ux * mid - (cx * ux + cy * uy) * ux + cx, uy * mid - (cx * ux + cy * uy) * uy + cy
    calipers(p, cv, mx, my, side, ang)
    pill(cv, "San Francisco", 540, 760, WHITE, scale=ease_out_back(prog(t, 0.3, 0.65)), size=56)
    if t > 2.2:
        place(cv, text_sprite("*runde Seiten = gleich breit*", 64, hl=GOLD), 540, 1650,
              ease_out_back(prog(t, 2.2, 2.6)))
    return punch(cv, t)


def s8_ende(t):
    cv, p = street(t)
    round_cover(p, 540, 1180, 300, t * 0.2)
    pill(cv, "Wusstest du das? Schreib's in die Kommentare!", 540, 760, GOLD, scale=ease_out_back(prog(t, 0.4, 0.75)),
         size=38)
    return punch(cv, t)


SCENES = [
    (2.6, s1_hook, [(0.0, "Warum sind Gullydeckel eigentlich rund?")]),
    (5.4, s2_eckig, [(0.1, "Stell dir einen eckigen Deckel vor. Kippst du ihn hochkant, passt er schräg durchs Loch – und plumpst in die Tiefe.")]),
    (3.4, s3_diagonale, [(0.1, "Denn die Diagonale eines Quadrats ist länger als seine Seite.")]),
    (4.6, s4_kreis, [(0.1, "Ein Kreis dagegen ist in jede Richtung gleich breit. Egal wie du ihn drehst – er fällt niemals durch.")]),
    (3.4, s5_ausrichten, [(0.1, "Und es gibt noch mehr Vorteile: Man muss ihn beim Zumachen nicht ausrichten.")]),
    (3.6, s6_rollen, [(0.1, "Und die schweren Deckel – oft über 50 Kilo – kann man einfach rollen.")]),
    (5.6, s7_reuleaux, [(0.1, "Übrigens: In San Francisco gibt es sogar dreieckige Deckel, die nicht durchfallen. Ihr Trick: runde Seiten.")]),
    (3.0, s8_ende, [(0.1, "Hättest du es gewusst? Folge für mehr: Warum eigentlich?")]),
]


def _sfx():
    starts = [sum(d for d, _, _ in SCENES[:i]) for i in range(len(SCENES))]
    out = [(s, "whoosh", 0.35) for s in starts[1:]]
    out += [(starts[0] + 1.0, "pop", 0.5),
            (starts[1] + 3.1, "stamp", 0.8),
            (starts[2] + 2.3, "pop", 0.45),
            (starts[3] + 2.6, "ding", 0.45),
            (starts[4] + 1.4, "stamp", 0.5), (starts[4] + 1.6, "ding", 0.4),
            (starts[6] + 2.2, "ding", 0.45),
            (starts[7] + 0.4, "pop", 0.5)]
    return out


VIDEO = Video(SCENES, sfx=_sfx())
VIDEO.overlay = word_captions(VIDEO, y=520)

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=1.4)
