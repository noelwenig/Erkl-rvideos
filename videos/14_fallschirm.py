"""Folge 14: Warum gibt es keine Fallschirme in Passagierflugzeugen?  (9:16, Kurzformat ~38 s)

Rendern:   python3 videos/14_fallschirm.py            (ElevenLabs, Stimme Brian, 12 % schneller)
Vorschau:  python3 videos/14_fallschirm.py --stills

Hook: Kabinenfenster mit Wolken ab Bild 1, nach 0,6 s rotes Blinken + Wackeln, Sauerstoffmasken fallen,
unter dem Sitz nur ein „?“.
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

CABIN = ((0, "#c9d1de"), (0.6, "#dfe5ee"), (1, "#eef2f7"))
SKY = ((0, "#3d86e0"), (0.6, "#7fbaf2"), (1, "#cfe8ff"))
COLD = ((0, "#0b1f45"), (0.6, "#1a3a70"), (1, "#2a5590"))
RED = "#ff4d4d"
GOLD = "#FFD23F"
GREEN = "#3ddc84"
NAVY = "#1f2f55"
INK = "#0b1430"

rng = random.Random(14)
CLOUDS = [(rng.uniform(0, 1), rng.uniform(-1, 1), rng.uniform(0.5, 1.1)) for _ in range(8)]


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


def cam(cv, t, z0=1.0, zoom_dur=0.7, shake_at=None, shake_dur=1.2, amp=16):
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


def cloud(p, x, y, s, col="#ffffff"):
    for dx, dy, r in ((-90, 15, 55), (-30, -20, 75), (50, -5, 65), (110, 20, 45), (10, 25, 60)):
        p.circle(x + dx * s, y + dy * s, r * s, col)


# ------------------------------------------------------------ Kabine
WX, WY, WW, WH = 540, 980, 300, 420


def window(cv, t):
    """Ovales Fenster mit Himmel und ziehenden Wolken."""
    sky = canvas(SKY).crop((int((WX - WW / 2) * S), int((WY - WH / 2) * S),
                            int((WX + WW / 2) * S), int((WY + WH / 2) * S)))
    sp = Pen(sky)
    for u, v, s in CLOUDS:
        x = WW + 200 - ((t * 140 + u * (WW + 400)) % (WW + 400))
        cloud(sp, x, WH / 2 + v * 140, s * 0.6)
    mask = Image.new("L", sky.size, 0)
    from PIL import ImageDraw
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, sky.size[0] - 1, sky.size[1] - 1], radius=int(WW / 2 * S), fill=255)
    lay = Image.new("RGBA", sky.size, (0, 0, 0, 0))
    lay.paste(sky, (0, 0), mask)
    p = Pen(cv)
    p.rrect((WX - WW / 2 - 40, WY - WH / 2 - 40, WX + WW / 2 + 40, WY + WH / 2 + 40), WW / 2 + 40, "#b8c1d0")
    p.rrect((WX - WW / 2 - 16, WY - WH / 2 - 16, WX + WW / 2 + 16, WY + WH / 2 + 16), WW / 2 + 16, "#8f9aae")
    cv.alpha_composite(lay, (int((WX - WW / 2) * S), int((WY - WH / 2) * S)))


def seat(p, x, y):
    p.rrect((x - 170, y - 330, x + 170, y + 40), 60, "#3a4a7a")
    p.rrect((x - 150, y - 310, x + 150, y - 230), 30, "#e8ecf4")
    p.rrect((x - 200, y + 20, x + 200, y + 110), 30, "#2f3d68")
    p.rrect((x - 190, y + 110, x - 160, y + 330), 8, "#6b7590")
    p.rrect((x + 160, y + 110, x + 190, y + 330), 8, "#6b7590")


def mask(p, x, y):
    p.line([(x, 720), (x, y - 40)], "#9aa3b6", 4, caps=False)
    p.d.pieslice([(x - 45) * S, (y - 50) * S, (x + 45) * S, (y + 40) * S], 0, 180, fill=(255, 214, 63, 255))
    p.rrect((x - 45, y - 10, x + 45, y + 2), 4, "#e0b52a")


def chute_icon(p, x, y, s, crossed=True):
    p.d.pieslice([(x - 90 * s) * S, (y - 90 * s) * S, (x + 90 * s) * S, (y + 90 * s) * S], 180, 360,
                 fill=(255, 107, 74, 255))
    for dx in (-80, -40, 0, 40, 80):
        p.line([(x + dx * s, y), (x, y + 90 * s)], "#3a4060", 3 * s)
    p.circle(x, y + 100 * s, 14 * s, "#3a4060")
    if crossed:
        p.line([(x - 110 * s, y - 100 * s), (x + 110 * s, y + 130 * s)], RED, 14 * s)


def s1_einstieg(t):
    cv = canvas(CABIN)
    p = Pen(cv)
    p.rrect((0, 660, 1080, 720), 0, "#b8c1d0")
    window(cv, t)
    alarm = 0.6
    for i, x in enumerate((260, 820)):
        drop = ease_out_back(prog(t, 0.8 + i * 0.15, 1.3 + i * 0.15))
        if drop > 0:
            mask(p, x, lerp(720, 960, drop) + 10 * math.sin(t * 6 + i))
    seat(p, 540, 1520)
    if t > 1.9:
        k = ease_out_back(prog(t, 1.9, 2.3))
        p.rrect((340, 1640, 740, 1850), 20, "#1a2340")
        chute_icon(p, 540, 1700, 0.75 * k)
        place(cv, text_sprite("?", 150, color="#ffffff"), 820, 1720, k)
    if t > alarm and (t * 3) % 1 < 0.5:
        faded(cv, 0.28, lambda lp: lp.rrect((-10, -10, 1090, 1930), 0, RED))
    cv = cam(cv, t, z0=1.12, shake_at=alarm, shake_dur=1.4, amp=14)
    caption(cv, t, -1, 9, "*Kein Fallschirm* unterm Sitz?", 470, size=96)
    return cv


# ------------------------------------------------------------ 2 Tür
def s2_tuer(t):
    cv = canvas(CABIN)
    p = Pen(cv)
    # rechts: draußen (dünne Luft)
    p.rrect((640, 640, 1090, 1700), 0, "#7fbaf2")
    for u, v, s_ in CLOUDS[:4]:
        cloud(p, 700 + u * 380, 800 + (v + 1) * 400, s_ * 0.45)
    # Rumpfwand mit Öffnung
    p.rrect((630, 640, 690, 1000), 6, "#8f9aae")
    p.rrect((630, 1400, 690, 1700), 6, "#8f9aae")
    # Stopfen-Tür: größer als die Öffnung, liegt innen an
    push = 6 * math.sin(t * 9) * prog(t, 0.4, 0.8)
    p.rrect((560 + push, 940, 630 + push, 1460), 10, "#d6dce7", "#5a6378", 6)
    k = ease_out(prog(t, 0.4, 1.2))
    for i in range(6):
        y = 990 + i * 82
        if k > 0:
            p.arrow(250, y, 250 + 280 * k, y, "#ff6b4a", 14, 34)
    place(cv, text_sprite("Kabine", 46, weight="bold", stroke=0, color=INK), 260, 860)
    place(cv, text_sprite("hoher Druck", 36, weight="bold", stroke=0, color="#b3202f"), 260, 910)
    place(cv, text_sprite("draußen", 46, weight="bold", stroke=0, color="#ffffff"), 870, 860)
    place(cv, text_sprite("dünne Luft", 36, weight="bold", stroke=0, color="#ffffff"), 870, 910)
    # Hand zieht vergeblich
    if t > 1.8:
        pull = 14 * math.sin(t * 16)
        p.line([(560, 1200), (440 + pull, 1240)], "#5a6378", 16)
        p.circle(430 + pull, 1245, 34, "#f6c9a8")
    if t > 1.0:
        place(cv, text_sprite("*≈ 10 Tonnen*", 96, hl=GOLD), 540, 700, ease_out_back(prog(t, 1.0, 1.4)))
    if t > 2.0:
        pill(cv, "geht nicht auf!", 540, 1600, RED, scale=ease_out_back(prog(t, 2.0, 2.35)), fg="#ffffff", size=50)
    caption(cv, t, 0.2, 9, "Die *Tür* geht gar nicht auf", 470, size=100)
    return cv


# ------------------------------------------------------------ 3 Kalt + dünne Luft
FLAKES = [(rng.uniform(0, 1080), rng.uniform(0, 1), rng.uniform(5, 12)) for _ in range(60)]


def s3_kalt(t):
    cv = canvas(COLD)
    p = Pen(cv)
    for x, ph, r in FLAKES:
        y = (ph * 1920 + t * 300) % 1920
        p.circle(x - 120 * ((y / 1920)), y, r, "#cfe8ff")
    # Thermometer
    tx, ty = 300, 1180
    p.rrect((tx - 45, ty - 380, tx + 45, ty + 300), 45, "#ffffff")
    p.circle(tx, ty + 330, 80, "#ffffff")
    temp = lerp(20, -50, ease_in_out(prog(t, 0.3, 2.2)))
    lvl = lerp(ty + 280, ty - 360, (temp + 60) / 90)
    col = mix("#5fc4ff", RED, max(0, (temp + 10) / 30))
    p.rrect((tx - 25, lvl, tx + 25, ty + 300), 25, col)
    p.circle(tx, ty + 330, 60, col)
    place(cv, text_sprite(f"*{temp:.0f} °C*", 80, hl="#9fe0ff"), tx, ty - 470)
    # Stoppuhr
    sx, sy, r = 760, 1180, 190
    k = ease_out_back(prog(t, 2.6, 3.0))
    if k > 0:
        p.circle(sx, sy, r * k, "#13285c", "#ffffff", 10)
        p.rrect((sx - 30, sy - r * k - 50, sx + 30, sy - r * k - 6), 10, "#ffffff")
        u = prog(t, 3.0, 5.5)
        pts = [(sx, sy)] + [(sx + math.sin(2 * math.pi * (1 - u) * i / 40) * r * 0.8 * k,
                              sy - math.cos(2 * math.pi * (1 - u) * i / 40) * r * 0.8 * k) for i in range(41)]
        if u < 0.98:
            p.poly(pts, GOLD)
        place(cv, text_sprite(f"{int(round(30 * (1 - u)))} s", 70, color="#ffffff"), sx, sy + r + 70, k)
        pill(cv, "dann ohnmächtig", sx, sy + r + 170, RED, scale=ease_out_back(prog(t, 4.0, 4.35)), fg="#ffffff")
    caption(cv, t, 0.2, 9, "*–50 °C* und viel zu *dünne Luft*", 470, size=92)
    return cv


# ------------------------------------------------------------ 4 Tempo
def gauge(cv, x, y, r, v, label, col, vmax=1000):
    p = Pen(cv)
    p.circle(x, y, r, "#13285c", "#ffffff", 8)
    for i in range(6):
        a = math.radians(150 + 240 * i / 5)
        p.line([(x + math.cos(a) * r * 0.78, y + math.sin(a) * r * 0.78),
                (x + math.cos(a) * r * 0.92, y + math.sin(a) * r * 0.92)], "#ffffff", 6)
    a = math.radians(150 + 240 * min(v, vmax) / vmax)
    p.line([(x, y), (x + math.cos(a) * r * 0.75, y + math.sin(a) * r * 0.75)], col, 10)
    p.circle(x, y, 12, "#ffffff")
    place(cv, text_sprite(f"*{int(v)}*", 58, hl=col), x, y + r * 0.45)
    place(cv, text_sprite("km/h", 28, weight="bold", stroke=0), x, y + r * 0.72)
    place(cv, text_sprite(label, 40, weight="bold", stroke=0, color=INK), x, y + r + 50)


def jet(p, x, y, s, col="#ffffff"):
    p.rrect((x - 200 * s, y - 28 * s, x + 200 * s, y + 28 * s), 28 * s, col)
    p.poly([(x - 170 * s, y - 20 * s), (x - 230 * s, y - 110 * s), (x - 190 * s, y - 110 * s), (x - 110 * s, y - 20 * s)],
           "#dbe5f3")
    p.poly([(x + 30 * s, y + 10 * s), (x - 80 * s, y + 90 * s), (x - 40 * s, y + 90 * s), (x + 80 * s, y + 10 * s)],
           "#9fb3d1")
    p.poly([(x + 175 * s, y - 18 * s), (x + 205 * s, y - 4 * s), (x + 180 * s, y)], NAVY)


def s4_tempo(t):
    cv = canvas(SKY)
    p = Pen(cv)
    k = ease_out(prog(t, 0.3, 1.6))
    gauge(cv, 290, 1180, 190, 900 * k, "Passagierjet", RED)
    k2 = ease_out(prog(t, 2.0, 3.0))
    gauge(cv, 790, 1180, 190, 180 * k2, "Absetzflugzeug", GREEN)
    jet(p, 290 - 40 + 30 * math.sin(t * 3), 780, 0.75)
    if t > 2.0:
        x = 790
        p.rrect((x - 130, 760, x + 120, 810), 25, "#ffffff")
        p.poly([(x - 100, 765), (x - 140, 700), (x - 110, 700), (x - 70, 765)], "#dbe5f3")
        p.poly([(x - 130, 810), (x - 190, 860), (x - 120, 810)], "#9aa3b6")
        p.circle(x - 200, 900 + 60 * ((t * 1.2) % 1), 16, "#ff6b4a")
    caption(cv, t, 0.2, 9, "*900 km/h* – viel zu schnell zum Springen", 470, size=86)
    return cv


# ------------------------------------------------------------ 5 Start + Landung
def profile_y(u):
    if u < 0.25:
        return lerp(1600, 900, ease_in_out(u / 0.25))
    if u > 0.75:
        return lerp(900, 1600, ease_in_out((u - 0.75) / 0.25))
    return 900


def s5_profil(t):
    cv = canvas(SKY)
    p = Pen(cv)
    p.poly([(0, 1600), (1080, 1600), (1080, 1920), (0, 1920)], "#4f8a3d")
    x0, x1 = 80, 1000
    hl = prog(t, 1.4, 1.9)
    for i in range(80):
        u0, u1 = i / 80, (i + 1) / 80
        danger = u0 < 0.25 or u0 >= 0.75
        col = mix("#ffffff", RED, hl) if danger else "#ffffff"
        p.line([(lerp(x0, x1, u0), profile_y(u0)), (lerp(x0, x1, u1), profile_y(u1))], col, 12)
    u = (t * 0.22) % 1.0
    x, y = lerp(x0, x1, u), profile_y(u)
    jet(p, x, y - 30, 0.35)
    if hl > 0:
        pill(cv, "Start", 200, 1500, RED, scale=ease_out_back(hl), fg="#ffffff", size=46)
        pill(cv, "Landung", 880, 1500, RED, scale=ease_out_back(hl), fg="#ffffff", size=46)
        pill(cv, "hier passieren die meisten Unfälle", 540, 1730, "#ffffff", scale=ease_out_back(prog(t, 2.2, 2.55)),
             size=40)
    if t > 3.2:
        pill(cv, "viel zu tief!", 540, 1300, GOLD, scale=ease_out_back(prog(t, 3.2, 3.55)), size=52)
    caption(cv, t, 0.2, 9, "Unfälle meist bei *Start* und *Landung*", 470, size=88)
    return cv


# ------------------------------------------------------------ 6 Gewicht + Sprit
def s6_gewicht(t):
    cv = canvas(CABIN)
    p = Pen(cv)
    sx, sy = 400, 1450
    sink = 30 * ease_out_back(prog(t, 1.4, 2.0))
    p.rrect((sx - 260, sy + 40 + sink, sx + 260, sy + 80 + sink), 12, "#5a6378")
    p.rrect((sx - 40, sy + 80 + sink, sx + 40, 1700), 8, "#5a6378")
    p.rrect((sx - 180, 1700, sx + 180, 1740), 12, "#3a4260")
    n = int(lerp(0, 15, ease_out(prog(t, 0.2, 1.4))))
    for i in range(n):
        r, c = divmod(i, 5)
        x = sx - 200 + c * 100
        y = sy + sink - 60 - r * 95
        p.rrect((x - 40, y - 45, x + 40, y + 45), 18, ["#ff6b4a", "#4f9cf0", GOLD][(i + r) % 3])
        p.rrect((x - 28, y - 10, x + 28, y + 8), 5, "#00000044")
    if t > 1.6:
        place(cv, text_sprite("*≈ 3 Tonnen*", 90, hl=GOLD), sx, 900, ease_out_back(prog(t, 1.6, 2.0)))
    # Tankanzeige
    gx, gy, r = 830, 1250, 150
    p.d.pieslice([(gx - r) * S, (gy - r) * S, (gx + r) * S, (gy + r) * S], 180, 360, fill=(19, 40, 92, 255))
    for i in range(5):
        a = math.radians(180 + 45 * i)
        p.line([(gx + math.cos(a) * r * 0.75, gy + math.sin(a) * r * 0.75),
                (gx + math.cos(a) * r * 0.92, gy + math.sin(a) * r * 0.92)], "#ffffff", 5)
    f = 1 - 0.75 * ease_in_out(prog(t, 2.2, 4.2))
    a = math.radians(180 + 180 * f)
    p.line([(gx, gy), (gx + math.cos(a) * r * 0.8, gy + math.sin(a) * r * 0.8)], RED, 10)
    p.circle(gx, gy, 14, "#ffffff")
    place(cv, text_sprite("Sprit", 44, weight="bold", stroke=0, color=INK), gx, gy + 60)
    caption(cv, t, 0.2, 9, "300 Fallschirme = *3 Tonnen* extra", 470, size=92)
    return cv


# ------------------------------------------------------------ 7 Ende (Loop)
def s7_ende(t):
    cv = canvas(CABIN)
    p = Pen(cv)
    p.rrect((0, 660, 1080, 720), 0, "#b8c1d0")
    window(cv, t + 3)
    seat(p, 540, 1520)
    caption(cv, t, 0.1, 9, "Hättest du's *gewusst*?", 430, size=100)
    caption(cv, t, 1.4, 9, "Folge für mehr *Warum eigentlich?*", 660, size=62)
    return cv


VIDEO = Video([
    (3.6, s1_einstieg, [(0.0, "Notfall in zehn Kilometern Höhe. Warum liegt unter deinem Sitz kein Fallschirm?")]),
    (5.0, s2_tuer, [(0.2, "Erstens: Die Tür geht gar nicht auf. Der Druck in der Kabine presst sie mit rund zehn Tonnen zu.")]),
    (6.5, s3_kalt, [(0.2, "Und selbst wenn: Draußen sind minus 50 Grad, und die Luft ist so dünn, dass du nach etwa einer halben Minute ohnmächtig wirst.")]),
    (5.0, s4_tempo, [(0.2, "Das Flugzeug rast mit 900 km/h. Fallschirmspringer springen viel langsamer – aus speziellen Flugzeugen.")]),
    (5.0, s5_profil, [(0.2, "Und die meisten Unfälle passieren beim Start oder bei der Landung – viel zu tief für einen Fallschirm.")]),
    (4.6, s6_gewicht, [(0.2, "Dazu: 300 Fallschirme wiegen rund drei Tonnen. Das kostet jede Menge Sprit.")]),
    (3.0, s7_ende, [(0.2, "Hättest du es gewusst?"),
                    (1.5, "Folge für mehr: Warum eigentlich?")]),
])

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=2.4)
