"""Folge 16: Was passiert, wenn ein Schwarzes Loch auf die Erde trifft?  (9:16, ~42 s)

Rendern:   python3 videos/16_schwarzes_loch.py            (ElevenLabs, Stimme Brian, ausdrucksstärker, 12 % schneller)
Vorschau:  python3 videos/16_schwarzes_loch.py --stills

Hook: friedliche Erde ab Bild 1, Schwarzes Loch mit Glühring kommt näher, Sterne verzerren sich,
Warnblinken + immer stärkeres Wackeln.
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

SPACE = ((0, "#04020c"), (0.55, "#0c0620"), (1, "#160a2e"))
ORANGE = "#ff8a3d"
GOLD = "#FFD23F"
ICE = "#cfeaff"
RED = "#ff4d5e"
GREEN = "#3ddc84"
INK = "#0b0618"

rng = random.Random(16)
STARS = [(rng.uniform(0, 1080), rng.uniform(0, 1920), rng.uniform(1.5, 4), rng.uniform(0, 6.3)) for _ in range(160)]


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


def cam(cv, t, z0=1.0, zoom_dur=0.7, amp=0.0):
    z = lerp(z0, 1.0, ease_out(prog(t, 0, zoom_dur)))
    a = amp * S
    if z <= 1.001 and a < 0.5:
        return cv
    z = max(z, 1.0 + 2 * a / cv.width + 0.002)
    w, h = cv.size
    cw, ch = int(w / z), int(h / z)
    dx, dy = a * math.sin(t * 61), a * math.cos(t * 47)
    x0 = int(min(max(0, (w - cw) / 2 + dx), w - cw))
    y0 = int(min(max(0, (h - ch) / 2 + dy), h - ch))
    return cv.crop((x0, y0, x0 + cw, y0 + ch)).resize((w, h), Image.BILINEAR)


def stars(cv, t, hole=None, a=1.0):
    """Sterne; hole=(x, y, r) verzerrt die Sterne in der Nähe (Gravitationslinse)."""
    p = Pen(cv)
    for x, y, r, ph in STARS:
        if hole:
            hx, hy, hr = hole
            dx, dy = x - hx, y - hy
            d = math.hypot(dx, dy) or 1
            if d < hr * 1.05:
                continue
            push = hr * hr * 1.6 / d
            x, y = x + dx / d * push, y + dy / d * push
            if d < hr * 3:
                tx, ty = -dy / d, dx / d
                ln = 30 * (hr * 3 - d) / (hr * 2)
                p.line([(x - tx * ln, y - ty * ln), (x + tx * ln, y + ty * ln)], "#ffffff", r)
                continue
        k = (0.5 + 0.5 * (0.5 + 0.5 * math.sin(t * 2 + ph))) * a
        p.circle(x, y, r, mix("#0c0620", "#ffffff", k))


def earth(p, x, y, r, ice=0.0):
    p.circle(x, y, r, mix("#2f6fd6", ICE, ice))
    for dx, dy, rr in ((-80, -60, 90), (60, 40, 110), (-30, 130, 60), (110, -120, 50)):
        p.circle(x + dx * r / 260, y + dy * r / 260, rr * r / 260, mix("#3d9b5f", "#ffffff", ice))
    p.circle(x, y, r, None, mix("#9fd0ff", "#ffffff", ice), max(2, r * 0.03))


def black_hole(cv, x, y, r, t):
    """Schwarzes Loch mit leuchtender Akkretionsscheibe (leicht gekippt)."""
    if r < 2:
        return
    place(cv, glow(r * 4.2, ORANGE, 0.55), x, y)
    p = Pen(cv)
    spin = t * 2

    def disk(lp, back):
        for k in range(8):
            rr = r * (1.5 + k * 0.28)
            col = mix(GOLD, "#ff3d1f", k / 8)
            box = [(x - rr) * S, (y - rr * 0.28) * S, (x + rr) * S, (y + rr * 0.28) * S]
            if back:
                lp.d.arc(box, 180, 360, fill=col, width=int(max(2, r * 0.12) * S))
            else:
                lp.d.arc(box, 0, 180, fill=col, width=int(max(2, r * 0.12) * S))
    lay, lp = layer()
    disk(lp, True)
    # Photonenring oben (Licht hinter dem Loch wird darübergebogen)
    lp.d.arc([(x - r * 1.15) * S, (y - r * 1.15) * S, (x + r * 1.15) * S, (y + r * 1.15) * S], 190, 350,
             fill=GOLD, width=int(max(2, r * 0.1) * S))
    cv.alpha_composite(lay)
    p.circle(x, y, r, "#000000")
    p.circle(x, y, r, None, "#ffcf7a", max(2, r * 0.035))
    lay2, lp2 = layer()
    disk(lp2, False)
    cv.alpha_composite(lay2)
    for i in range(6):
        a = spin + i * 1.05
        px, py = x + r * 1.9 * math.cos(a), y + r * 0.5 * math.sin(a)
        if math.sin(a) > 0:
            p.circle(px, py, max(2, r * 0.05), "#fff3c0")


def warn(cv, t, a):
    if a > 0 and (t * 3) % 1 < 0.5:
        faded(cv, 0.22 * a, lambda lp: [lp.rrect((-10, -10, 1090, 40), 0, RED), lp.rrect((-10, 1880, 1090, 1930), 0, RED),
                                        lp.rrect((-10, -10, 40, 1930), 0, RED), lp.rrect((1040, -10, 1090, 1930), 0, RED)])


# ------------------------------------------------------------ 1 Einstieg (Hook)
EX, EY, ER = 540, 1380, 190


def s1_einstieg(t):
    cv = canvas(SPACE)
    k = ease_in_out(prog(t, 0.0, 3.2))
    hx, hy, hr = lerp(820, 600, k), lerp(760, 880, k), lerp(25, 165, k)
    stars(cv, t, (hx, hy, hr))
    p = Pen(cv)
    earth(p, EX, EY, ER)
    black_hole(cv, hx, hy, hr, t)
    warn(cv, t, prog(t, 0.6, 1.0))
    cv = cam(cv, t, z0=1.1, amp=4 + 16 * k)
    caption(cv, t, -1, 9, "Ein *Schwarzes Loch* rast auf uns zu!", 470, size=92)
    return cv


# ------------------------------------------------------------ 2 Schwerkraft zerrt
ORBITS = [(150, "#c9a27a", 12), (230, "#ffcf7a", 16), (320, "#4f9cf0", 18), (420, "#ff7a5a", 14)]


def s2_bahnen(t):
    cv = canvas(SPACE)
    sx, sy = 480, 1220
    hx, hy, hr = 900, 700, 70
    stars(cv, t, (hx, hy, hr), 0.6)
    p = Pen(cv)
    place(cv, glow(140, "#ffd27a", 0.8), sx, sy)
    p.circle(sx, sy, 55, "#ffd27a")
    k = ease_in_out(prog(t, 0.6, 3.6))
    for i, (r, col, pr) in enumerate(ORBITS):
        wob = 10 * k * math.sin(t * 6 + i)
        pts = []
        for j in range(73):
            a = 2 * math.pi * j / 72
            x, y = sx + r * math.cos(a), sy + r * math.sin(a)
            dx, dy = hx - x, hy - y
            d = math.hypot(dx, dy)
            pull = k * 9000 / (d + 60) * (1 + 0.3 * i)
            pts.append((x + dx / d * pull + wob, y + dy / d * pull))
        p.line(pts, mix("#2a2050", "#8f86c0", 0.7), 3)
        idx = int((t * (0.35 - i * 0.05) * 72 + i * 17) % 72)
        place(cv, glow(pr * 2, col, 0.5), *pts[idx])
        p.circle(*pts[idx], pr, col)
    black_hole(cv, hx, hy, hr, t)
    if t > 1.6:
        pill(cv, "Bahnen verbiegen sich", 540, 1720, "#ffffff", scale=ease_out_back(prog(t, 1.6, 1.95)), size=46)
    caption(cv, t, 0.2, 9, "Seine *Schwerkraft* zerrt an allen Planeten", 470, size=88)
    return cv


# ------------------------------------------------------------ 3 Erde fliegt weg
def s3_kalt(t):
    cv = canvas(SPACE)
    stars(cv, t, None, 0.7)
    p = Pen(cv)
    k = ease_in_out(prog(t, 0.4, 3.0))
    sx, sy = lerp(300, 120, k), lerp(900, 760, k)
    sr = lerp(110, 22, k)
    place(cv, glow(sr * 2.6, "#ffd27a", 0.8), sx, sy)
    p.circle(sx, sy, sr, "#ffd27a")
    ex, ey = lerp(420, 700, k), lerp(1050, 1350, k)
    ice = ease_in_out(prog(t, 1.8, 4.0))
    for i in range(10):
        u = i / 10
        p.circle(lerp(420, ex, u), lerp(1050, ey, u), 4, "#5a6aa8")
    earth(p, ex, ey, 160, ice)
    tx, ty = 900, 1250
    p.rrect((tx - 30, ty - 260, tx + 30, ty + 200), 30, "#ffffff")
    p.circle(tx, ty + 220, 52, "#ffffff")
    lvl = lerp(ty - 120, ty + 180, ice)
    col = mix(RED, "#5fc4ff", ice)
    p.rrect((tx - 16, lvl, tx + 16, ty + 200), 16, col)
    p.circle(tx, ty + 220, 38, col)
    if ice > 0.6:
        pill(cv, "dunkel & eiskalt", 540, 1700, ICE, scale=ease_out_back(prog(t, 3.0, 3.35)), size=50)
    caption(cv, t, 0.2, 9, "Die Erde fliegt aus der Bahn – *eiskalt*", 470, size=92)
    return cv


# ------------------------------------------------------------ 4 Spaghettifizierung
def astronaut(p, x, y, s=1.0, visor=GOLD):
    suit, shade = "#f2f4f8", "#c9cfdc"
    p.rrect((x - 95 * s, y - 40 * s, x - 40 * s, y + 110 * s), 18 * s, shade)
    p.line([(x - 30 * s, y + 110 * s), (x - 45 * s, y + 230 * s)], suit, 46 * s)
    p.line([(x + 30 * s, y + 110 * s), (x + 50 * s, y + 225 * s)], suit, 46 * s)
    p.line([(x - 50 * s, y + 20 * s), (x - 120 * s, y + 100 * s)], suit, 40 * s)
    p.line([(x + 50 * s, y + 20 * s), (x + 120 * s, y - 30 * s)], suit, 40 * s)
    p.rrect((x - 62 * s, y - 50 * s, x + 62 * s, y + 130 * s), 40 * s, suit)
    p.rrect((x - 30 * s, y + 10 * s, x + 30 * s, y + 55 * s), 8 * s, "#7c8bb0")
    p.circle(x, y - 105 * s, 78 * s, suit)
    p.ellipse((x - 55 * s, y - 145 * s, x + 60 * s, y - 70 * s), visor)


def s4_spaghetti(t):
    cv = canvas(SPACE)
    stars(cv, t, (540, 1800, 180), 0.6)
    black_hole(cv, 540, 1800, 180, t)
    k = ease_in_out(prog(t, 0.6, 3.4))
    spr = Image.new("RGBA", (360 * S, 520 * S), (0, 0, 0, 0))
    astronaut(Pen(spr), 180, 260, 1.0)
    w = int(spr.width * lerp(1.0, 0.35, k))
    h = int(spr.height * lerp(1.0, 2.0, k))
    spr = spr.resize((max(1, w), max(1, h)), Image.BILINEAR)
    place(cv, spr, 540 + 10 * math.sin(t * 5) * k, lerp(1200, 1280, k))
    if t > 2.2:
        place(cv, text_sprite("*SPAGHETTI-*", 92, hl=GOLD), 540, 520, ease_out_back(prog(t, 2.2, 2.6)))
        place(cv, text_sprite("*FIZIERUNG*", 92, hl=GOLD), 540, 620, ease_out_back(prog(t, 2.4, 2.8)))
    cv = cam(cv, t, amp=6 * k)
    caption(cv, t, 0.2, 2.2, "Alles wird in die *Länge* gezogen", 470, size=92)
    return cv


# ------------------------------------------------------------ 5 Erde zerrissen
CHUNKS = [(rng.uniform(0, 2 * math.pi), rng.uniform(20, 160), rng.uniform(14, 40), rng.uniform(0, 1)) for _ in range(40)]


def s5_strudel(t):
    cv = canvas(SPACE)
    hx, hy, hr = 540, 1380, 150
    stars(cv, t, (hx, hy, hr), 0.6)
    black_hole(cv, hx, hy, hr, t)
    p = Pen(cv)
    k = prog(t, 0.6, 4.2)
    ex, ey = 540, 820
    if k < 0.15:
        earth(p, ex, ey, 160)
    for ang, rad, sz, d in CHUNKS:
        u = max(0.0, (k - 0.1 - d * 0.3) / 0.7)
        if u <= 0:
            if k >= 0.15:
                p.circle(ex + rad * math.cos(ang), ey + rad * math.sin(ang), sz, "#3d9b5f" if d < 0.4 else "#2f6fd6")
            continue
        if u >= 1:
            continue
        a = ang + u * 9
        R = lerp(math.hypot(ex - hx, ey - hy) * 0.9, hr * 1.1, ease_in_out(u))
        x, y = hx + R * math.cos(a), hy + R * 0.45 * math.sin(a) - (1 - u) * 300
        col = mix("#3d9b5f" if d < 0.4 else "#2f6fd6", ORANGE, min(1, u * 1.5))
        place(cv, glow(sz * 1.8, ORANGE, 0.5 * u), x, y)
        p.circle(x, y, sz * (1 - 0.6 * u), col)
    cv = cam(cv, t, amp=8 * k)
    caption(cv, t, 0.2, 9, "Die Erde wird *zerrissen*", 470, size=100)
    return cv


# ------------------------------------------------------------ 6 Zeit bleibt stehen
def s6_zeit(t):
    cv = canvas(SPACE)
    hx, hy, hr = 540, 1300, 230
    stars(cv, t, (hx, hy, hr), 0.6)
    black_hole(cv, hx, hy, hr, t)
    p = Pen(cv)
    cx, cy, r = 540, 860, 120
    slow = ease_in_out(prog(t, 0.5, 5.0))
    p.circle(cx, cy, r, "#13285c", "#ffffff", 8)
    for i in range(12):
        a = 2 * math.pi * i / 12
        p.line([(cx + math.cos(a) * r * 0.8, cy + math.sin(a) * r * 0.8),
                (cx + math.cos(a) * r * 0.92, cy + math.sin(a) * r * 0.92)], "#ffffff", 5)
    phase = t * 6 - slow * slow * t * 5.95
    a = phase - math.pi / 2
    p.line([(cx, cy), (cx + math.cos(a) * r * 0.75, cy + math.sin(a) * r * 0.75)], GOLD, 9)
    p.circle(cx, cy, 10, "#ffffff")
    # Figur am Rand verblasst
    fa = 1 - 0.85 * slow
    fx, fy = hx + hr * 0.95, hy - hr * 0.45

    def fig(lp):
        lp.circle(fx, fy - 40, 22, "#ffffff")
        lp.rrect((fx - 18, fy - 16, fx + 18, fy + 40), 10, "#ffffff")
    faded(cv, fa, fig)
    if slow > 0.6:
        pill(cv, "Zeit: fast Stillstand", 540, 1060, "#ffffff", scale=ease_out_back(prog(t, 3.2, 3.55)), size=46)
    caption(cv, t, 0.2, 9, "Am Rand vergeht die *Zeit* fast nicht mehr", 470, size=88)
    return cv


# ------------------------------------------------------------ 7 Entwarnung
def s7_weit(t):
    cv = canvas(SPACE)
    stars(cv, t, None, 0.9)
    p = Pen(cv)
    z = ease_in_out(prog(t, 0.2, 1.6))
    er = lerp(190, 30, z)
    ex, ey = lerp(540, 220, z), lerp(1380, 1500, z)
    earth(p, ex, ey, er)
    if z > 0.6:
        black_hole(cv, 860, 820, 30, t)
        k = ease_out(prog(t, 1.6, 2.6))
        for i in range(30):
            u0, u1 = i / 30, (i + 0.55) / 30
            if u0 > k:
                break
            p.line([(lerp(ex, 860, u0), lerp(ey, 820, u0)), (lerp(ex, 860, min(u1, k)), lerp(ey, 820, min(u1, k)))],
                   "#ffffff", 5)
        if k > 0.95:
            place(cv, text_sprite("*≈ 1.500 Lichtjahre*", 76, hl=GOLD), 560, 1160, ease_out_back(prog(t, 2.6, 3.0)))
            kk = ease_out_back(prog(t, 3.0, 3.35))
            p.circle(540, 1650, 70 * kk, GREEN)
            p.line([(505, 1650), (530, 1680), (580, 1620)], "#ffffff", 14 * kk)
    caption(cv, t, 0.2, 9, "Die gute Nachricht: *sehr weit weg*", 470, size=92)
    return cv


# ------------------------------------------------------------ 8 Ende (Loop)
def s8_ende(t):
    cv = canvas(SPACE)
    stars(cv, t)
    p = Pen(cv)
    earth(p, EX, EY, ER)
    caption(cv, t, 0.1, 9, "Hättest du's *gewusst*?", 430, size=100)
    caption(cv, t, 1.4, 9, "Folge für mehr *Warum eigentlich?*", 660, size=62)
    return cv


VIDEO = Video([
    (3.4, s1_einstieg, [(0.0, "Ein Schwarzes Loch rast auf die Erde zu. Was passiert?")]),
    (5.0, s2_bahnen, [(0.2, "Das Erste spürst du, lange bevor es da ist: Seine Schwerkraft zerrt an allen Planeten.")]),
    (5.0, s3_kalt, [(0.2, "Die Erde könnte aus ihrer Bahn fliegen – weg von der Sonne. Es wird dunkel und eiskalt.")]),
    (5.5, s4_spaghetti, [(0.2, "Kommt es näher, wird alles in die Länge gezogen. Forscher nennen das wirklich: Spaghettifizierung.")]),
    (4.5, s5_strudel, [(0.2, "Am Ende wird die ganze Erde zerrissen und als glühender Strudel hineingezogen.")]),
    (6.5, s6_zeit, [(0.2, "Und das Verrückte: Von außen sähe es aus, als würdest du am Rand für immer erstarren – dort vergeht die Zeit fast nicht mehr.")]),
    (5.0, s7_weit, [(0.2, "Die gute Nachricht: Das nächste bekannte Schwarze Loch ist rund 1.500 Lichtjahre entfernt.")]),
    (3.0, s8_ende, [(0.2, "Hättest du es gewusst?"),
                    (1.5, "Folge für mehr: Warum eigentlich?")]),
])

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=2.6)
