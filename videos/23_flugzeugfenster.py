"""Folge 23: Warum sind Flugzeugfenster rund?  (9:16, ~45 s)

Rendern:   python3 videos/23_flugzeugfenster.py            (ElevenLabs, Stimme Brian, ausdrucksstark, 12 % schneller)
Vorschau:  python3 videos/23_flugzeugfenster.py --stills

Hook: rundes Kabinenfenster ab Bild 1 wird eckig, an der Ecke wächst ein roter Riss (Wackeln).
Ende: eingeblendete Kommentar-Frage, Loop zum runden Fenster.
"""
import math
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from PIL import Image, ImageDraw  # noqa: E402

from ev import tts  # noqa: E402
from ev.engine import (S, Pen, Video, canvas, caption, cli, ease_in_out, ease_out,  # noqa: E402
                       ease_out_back, glow, lerp, mix, place, prog, text_sprite)

tts.TEMPO = 1.12
tts.VOICE_SETTINGS = {"stability": 0.3, "similarity_boost": 0.8, "style": 0.5, "use_speaker_boost": True}

CABIN = ((0, "#c9d1de"), (0.6, "#dfe5ee"), (1, "#eef2f7"))
SKY = ((0, "#3d86e0"), (0.6, "#7fbaf2"), (1, "#cfe8ff"))
SEPIA = ((0, "#3b2a1a"), (0.6, "#5a4128"), (1, "#2e2014"))
METAL = ((0, "#8f9aae"), (0.6, "#a9b3c4"), (1, "#c3cad6"))
TECH = ((0, "#0b1430"), (0.6, "#16244f"), (1, "#1e2f63"))
RED = "#ff3b3b"
GOLD = "#FFD23F"
GREEN = "#3ddc84"
BLUE = "#4fa3ff"
WHITE = "#ffffff"
INK = "#0b1430"

rng = random.Random(23)
CLOUDS = [(rng.uniform(0, 1), rng.uniform(-1, 1), rng.uniform(0.5, 1.1)) for _ in range(8)]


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


def cloud(p, x, y, s, col="#ffffff"):
    for dx, dy, r in ((-90, 15, 55), (-30, -20, 75), (50, -5, 65), (110, 20, 45), (10, 25, 60)):
        p.circle(x + dx * s, y + dy * s, r * s, col)


def window(cv, t, cx, cy, ww, wh, radius, frame=True):
    """Fenster mit Himmel; radius = Eckenradius (ww/2 = ganz rund)."""
    sky = canvas(SKY).crop((int((cx - ww / 2) * S), int((cy - wh / 2) * S), int((cx + ww / 2) * S),
                            int((cy + wh / 2) * S)))
    sp = Pen(sky)
    for u, v, s in CLOUDS:
        x = ww + 200 - ((t * 120 + u * (ww + 400)) % (ww + 400))
        cloud(sp, x, wh / 2 + v * wh * 0.35, s * 0.6 * ww / 300)
    m = Image.new("L", sky.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, sky.size[0] - 1, sky.size[1] - 1], radius=int(radius * S), fill=255)
    lay = Image.new("RGBA", sky.size, (0, 0, 0, 0))
    lay.paste(sky, (0, 0), m)
    if frame:
        p = Pen(cv)
        p.rrect((cx - ww / 2 - 40, cy - wh / 2 - 40, cx + ww / 2 + 40, cy + wh / 2 + 40), radius + 40, "#b8c1d0")
        p.rrect((cx - ww / 2 - 16, cy - wh / 2 - 16, cx + ww / 2 + 16, cy + wh / 2 + 16), radius + 16, "#8f9aae")
    cv.alpha_composite(lay, (int((cx - ww / 2) * S), int((cy - wh / 2) * S)))


def crack(p, x, y, k, ang=-45, length=260, seed=1):
    """Riss, der an (x, y) beginnt und mit k (0..1) wächst."""
    if k <= 0:
        return
    r = random.Random(seed)
    pts = [(x, y)]
    a = math.radians(ang)
    n = 9
    for i in range(1, int(n * k) + 1):
        a += r.uniform(-0.5, 0.5)
        x += math.cos(a) * length / n
        y += math.sin(a) * length / n
        pts.append((x, y))
    if len(pts) > 1:
        p.line(pts, RED, 7)
        bx, by = pts[len(pts) // 2]
        if k > 0.5:
            p.line([(bx, by), (bx + 50 * math.cos(a + 1.2), by + 50 * math.sin(a + 1.2))], RED, 5)


# ------------------------------------------------------------ 1 Einstieg (Hook)
WX, WY, WW, WH = 540, 1160, 420, 580


def s1_einstieg(t):
    cv = canvas(CABIN)
    m = ease_in_out(prog(t, 0.5, 1.2))
    rad = lerp(WW / 2, 18, m)
    window(cv, t, WX, WY, WW, WH, rad)
    p = Pen(cv)
    ck = ease_out(prog(t, 1.3, 2.2))
    crack(p, WX + WW / 2 + 10, WY - WH / 2 - 10, ck, ang=-40, length=300, seed=3)
    if ck > 0:
        place(cv, glow(90, RED, 0.7 * ck), WX + WW / 2 + 10, WY - WH / 2 - 10)
    if t > 2.3:
        place(cv, text_sprite("?", 180, color=INK, stroke=0), 860, 1560, ease_out_back(prog(t, 2.3, 2.7)))
    cv = cam(cv, t, z0=1.1, shake_at=1.4, shake_dur=0.8)
    caption(cv, t, -1, 9, "Warum sind Flugzeug­fenster *rund*?", 470, size=84)
    return cv


# ------------------------------------------------------------ 2 Comet 1954
def newspaper(p, cv, x, y, s, k, title):
    if k <= 0:
        return
    w, h = 420 * s * k, 560 * s * k
    p.rrect((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 6, "#efe6d2")
    p.rrect((x - w / 2 + 20 * k, y - h / 2 + 20 * k, x + w / 2 - 20 * k, y - h / 2 + 70 * k), 4, "#3a3a3a")
    place(cv, text_sprite(title, int(34 * s), color="#1a1a1a", stroke=0, max_w=int(360 * s)), x,
          y - h / 2 + 130 * k, k)
    for i in range(7):
        yy = y - h / 2 + 210 * k + i * 42 * k
        p.line([(x - w / 2 + 30 * k, yy), (x + w / 2 - 30 * k - (i % 3) * 30 * k, yy)], "#b0a690", 5, caps=False)


def s2_comet(t):
    cv = canvas(SEPIA)
    p = Pen(cv)
    place(cv, text_sprite("*1954*", 140, hl=GOLD), 540, 790, ease_out_back(prog(t, 0.2, 0.6)))
    newspaper(p, cv, 330, 1240, 1.0, ease_out_back(prog(t, 1.0, 1.4)), "Comet abgestürzt!")
    newspaper(p, cv, 760, 1330, 1.0, ease_out_back(prog(t, 2.2, 2.6)), "Wieder ein Comet!")
    if t > 3.2:
        pill(cv, "erster Passagierjet der Welt", 540, 1720, "#e8d2a8", scale=ease_out_back(prog(t, 3.2, 3.55)),
             size=44)
    caption(cv, t, 0.2, 9, "Zwei *Comet*-Abstürze", 470, size=100)
    return cv


# ------------------------------------------------------------ 3 Risse an Ecken
def fuselage_panel(cv):
    p = Pen(cv)
    for i in range(12):
        y = 640 + i * 110
        p.line([(0, y), (1080, y)], "#8f9aae", 3, caps=False)
    for x in range(60, 1080, 90):
        for y in range(690, 1900, 110):
            p.circle(x, y, 5, "#7c879c")


def s3_risse(t):
    cv = canvas(METAL)
    fuselage_panel(cv)
    p = Pen(cv)
    x0, y0, x1, y1 = 320, 960, 760, 1420
    p.rrect((x0, y0, x1, y1), 10, "#2a3350")
    for (cx, cy), ang, seed, d in (((x1, y0), -40, 4, 0.0), ((x0, y1), 140, 5, 0.6), ((x1, y1), 40, 6, 1.2)):
        k = ease_out(prog(t, 1.0 + d, 2.4 + d))
        crack(p, cx, cy, k, ang=ang, length=220, seed=seed)
        if k > 0:
            place(cv, glow(60, RED, 0.6 * k), cx, cy)
    # Lupe
    lx, ly = x1 + 60, y0 - 60
    k = ease_out_back(prog(t, 0.4, 0.8))
    if k > 0:
        p.circle(lx, ly, 110 * k, None, "#3a4260", 18)
        p.line([(lx + 80 * k, ly + 80 * k), (lx + 180 * k, ly + 180 * k)], "#3a4260", 26)
    caption(cv, t, 0.2, 9, "Risse – an den *Ecken*!", 470, size=104)
    return cv


# ------------------------------------------------------------ 4 Rumpf wie Ballon
def s4_ballon(t):
    cv = canvas(TECH)
    p = Pen(cv)
    cyc = (t * 0.7) % 1.0
    infl = 0.5 - 0.5 * math.cos(cyc * 2 * math.pi)
    r = 300 + 40 * infl
    cx, cy = 540, 1180
    p.circle(cx, cy, r, "#c3cad6")
    p.circle(cx, cy, r - 30, "#2a3a6a")
    p.rrect((cx - r + 60, cy + 60, cx + r - 60, cy + 90), 10, "#8f9aae")
    for i in range(12):
        a = 2 * math.pi * i / 12
        l0, l1 = r - 110, r - 40 + 50 * infl
        p.arrow(cx + l0 * math.cos(a), cy + l0 * math.sin(a), cx + l1 * math.cos(a), cy + l1 * math.sin(a),
                mix("#5a6aa8", "#ff8a5a", infl), 10, 24)
    n = 1 + int(t * 0.7)
    place(cv, text_sprite(f"Flug {n}", 60, weight="bold", stroke=0, color=WHITE), 540, 1600)
    pill(cv, "aufpumpen – entlasten – aufpumpen …", 540, 760, WHITE, scale=ease_out_back(prog(t, 0.6, 0.95)),
         size=40)
    caption(cv, t, 0.2, 9, "Bei jedem Flug: aufgepumpt wie ein *Ballon*", 470, size=88)
    return cv


# ------------------------------------------------------------ 5 Kraft sammelt sich an der Ecke
def s5_ecke(t):
    cv = canvas(METAL)
    fuselage_panel(cv)
    p = Pen(cv)
    x0, y0, x1, y1 = 320, 960, 760, 1420
    p.rrect((x0, y0, x1, y1), 10, "#2a3350")
    k = ease_out(prog(t, 0.4, 1.8))
    for i in range(7):
        off = i * 45
        pts = [(lerp(1080, x1 + 10, u), lerp(y0 - 260 + off, y0 - 10, u ** 1.5)) for u in [j / 20 for j in range(21)]]
        n = max(2, int(21 * k))
        p.line(pts[:n], mix("#ffd27a", RED, i / 7), 6)
    heat = prog(t, 1.4, 2.4) * (0.7 + 0.3 * math.sin(t * 10))
    if heat > 0:
        place(cv, glow(110, RED, 0.9 * heat), x1, y0)
    ck = ease_out(prog(t, 2.6, 4.2))
    crack(p, x1, y0, ck, ang=-40, length=280, seed=7)
    n = int(lerp(1, 999, ease_in_out(prog(t, 2.4, 4.6))))
    pill(cv, f"Flüge: {n:,}".replace(",", ".") + ("+" if n >= 999 else ""), 540, 1640, WHITE, size=50)
    caption(cv, t, 0.2, 9, "An der *Ecke* sammelt sich die Kraft", 470, size=92)
    return cv


# ------------------------------------------------------------ 6 Chipstüte
def s6_chips(t):
    cv = canvas(((0, "#ffb347"), (0.6, "#ffd27a"), (1, "#fff0c9")))
    p = Pen(cv)
    bx, by, bw, bh = 540, 1250, 520, 720
    tear = ease_in_out(prog(t, 1.4, 2.6))
    p.poly([(bx - bw / 2, by - bh / 2), (bx + bw / 2, by - bh / 2), (bx + bw / 2 - 20, by + bh / 2),
            (bx - bw / 2 + 20, by + bh / 2)], "#e63946")
    p.rrect((bx - bw / 2, by - bh / 2, bx + bw / 2, by - bh / 2 + 60), 4, "#b82a36")
    for i in range(int(bw / 30)):
        x = bx - bw / 2 + i * 30
        p.poly([(x, by - bh / 2), (x + 15, by - bh / 2 - 14), (x + 30, by - bh / 2)], "#b82a36")
    p.circle(bx, by + 60, 150, "#ffd36b")
    place(cv, text_sprite("CHIPS", 80, color=WHITE), bx, by + 60)
    nx, ny = bx - bw / 2, by - bh / 2 + 90
    p.poly([(nx, ny - 18), (nx + 30, ny), (nx, ny + 18)], "#ffd27a")
    place(cv, glow(60, GOLD, 0.8 * (0.6 + 0.4 * math.sin(t * 6))), nx + 10, ny)
    if tear > 0:
        tx = nx + 30 + (bw - 30) * tear
        pts = [(nx + 30 + u * (tx - nx - 30), ny + 8 * math.sin(u * 30)) for u in [i / 30 for i in range(31)]]
        p.line(pts, "#fff6e0", 8)
    pill(cv, "Kerbe", nx + 120, ny - 120, WHITE, scale=ease_out_back(prog(t, 0.5, 0.85)), size=46)
    caption(cv, t, 0.2, 9, "Die Chipstüte reißt an der *Kerbe*", 470, size=94)
    return cv


# ------------------------------------------------------------ 7 Rund verteilt die Kraft
def s7_rund(t):
    cv = canvas(METAL)
    fuselage_panel(cv)
    p = Pen(cv)
    cx, cy, rw, rh = 540, 1190, 220, 300
    p.ellipse((cx - rw, cy - rh, cx + rw, cy + rh), "#2a3350")
    k = ease_out(prog(t, 0.4, 2.0))
    for i in range(6):
        off = 30 + i * 30
        pts = []
        for j in range(41):
            a = math.pi / 2 + math.pi * j / 40
            pts.append((cx + (rw + off) * math.cos(a) * -1, cy - (rh + off) * math.sin(a)))
        n = max(2, int(41 * k))
        p.line(pts[:n], BLUE, 6)
        pts2 = [(2 * cx - x, y) for x, y in pts]
        p.line(pts2[:n], BLUE, 6)
    if t > 2.2:
        kk = ease_out_back(prog(t, 2.2, 2.6))
        p.circle(cx, cy + rh + 180, 70 * kk, GREEN)
        p.line([(cx - 35, cy + rh + 180), (cx - 10, cy + rh + 210), (cx + 40, cy + rh + 150)], WHITE, 14 * kk)
    caption(cv, t, 0.2, 9, "Rund: Die Kraft *verteilt* sich", 470, size=98)
    return cv


# ------------------------------------------------------------ 8 Das kleine Loch
def s8_loch(t):
    if t < 2.6:
        cv = canvas(CABIN)
        window(cv, t, WX, WY, WW, WH, WW / 2)
        p = Pen(cv)
        hx, hy = WX, WY + WH / 2 - 70
        place(cv, glow(60, GOLD, 0.8 * (0.6 + 0.4 * math.sin(t * 7))), hx, hy)
        p.circle(hx, hy, 6, INK)
        p.circle(hx, hy, 26, None, GOLD, 5)
        pill(cv, "das winzige Loch", 540, 1560, GOLD, scale=ease_out_back(prog(t, 0.4, 0.75)), size=48)
    else:
        cv = canvas(TECH)
        p = Pen(cv)
        tt = t - 2.6
        names = (("außen", 300, 40, "#9fd0ff"), ("Mitte", 520, 24, "#bfe0ff"), ("innen", 720, 16, "#e0f0ff"))
        for i, (lab, x, w, col) in enumerate(names):
            k = ease_out_back(prog(tt, 0.1 + i * 0.2, 0.4 + i * 0.2))
            p.rrect((x - w / 2, 860, x + w / 2, 860 + 640 * k), 8, col)
            place(cv, text_sprite(lab, 40, weight="bold", stroke=0, color=WHITE), x, 1580, k)
        p.circle(520, 1350, 9, INK)
        place(cv, glow(40, GOLD, 0.8), 520, 1350)
        a = ease_out(prog(tt, 1.0, 1.8))
        for i in range(5):
            y = 920 + i * 120
            p.arrow(560 - 0, y, lerp(560, 330, a), y, "#ff8a5a", 10, 26)
        pill(cv, "äußere Scheibe trägt den Druck", 540, 1700, WHITE, scale=ease_out_back(prog(tt, 1.6, 1.95)),
             size=40)
        pill(cv, "beschlägt nicht", 540, 1790, GREEN, scale=ease_out_back(prog(tt, 2.6, 2.95)), fg=WHITE, size=44)
    caption(cv, t, 0.2, 9, "Und das *winzige Loch* im Fenster?", 470, size=94)
    return cv


# ------------------------------------------------------------ 9 Ende (Loop + Kommentar-Frage)
def s9_ende(t):
    cv = canvas(CABIN)
    window(cv, t + 2, WX, WY + 80, WW, WH, WW / 2)
    caption(cv, t, 0.1, 9, "Hättest du's *gewusst*?", 430, size=100)
    caption(cv, t, 1.4, 9, "Folge für mehr *Warum eigentlich?*", 640, size=62)
    if t > 0.6:
        pill(cv, "Ist dir das Loch schon mal aufgefallen? Schreib's in die Kommentare!", 540, 790, GOLD,
             scale=ease_out_back(prog(t, 0.6, 0.95)), size=36)
    return cv


VIDEO = Video([
    (3.6, s1_einstieg, [(0.0, "Flugzeugfenster sind immer rund. Und dafür gibt es einen tödlichen Grund.")]),
    (5.4, s2_comet, [(0.2, "1954 stürzten kurz nacheinander zwei Maschinen des ersten Passagierjets der Welt ab – der Comet.")]),
    (5.0, s3_risse, [(0.2, "Die Ermittler fanden Risse – ausgerechnet an den Ecken von eckigen Öffnungen im Rumpf.")]),
    (5.0, s4_ballon, [(0.2, "Bei jedem Flug wird der Rumpf wie ein Ballon aufgepumpt – und danach wieder entlastet.")]),
    (5.4, s5_ecke, [(0.2, "An einer Ecke sammelt sich dabei die ganze Kraft. Nach vielen Flügen reißt das Metall.")]),
    (4.4, s6_chips, [(0.2, "Das kennst du: Eine Chipstüte reißt genau an der kleinen Kerbe am Rand.")]),
    (4.0, s7_rund, [(0.2, "Bei einer runden Form verteilt sich die Kraft gleichmäßig.")]),
    (7.0, s8_loch, [(0.2, "Seitdem sind Flugzeugfenster rund. Und das winzige Loch im Fenster? Es sorgt dafür, dass die äußere Scheibe den Druck trägt – und nichts beschlägt.")]),
    (3.2, s9_ende, [(0.2, "Hättest du es gewusst?"),
                    (1.5, "Folge für mehr: Warum eigentlich?")]),
])

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=2.2)
