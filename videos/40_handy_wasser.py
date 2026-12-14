"""Reihe „Wer macht's richtig?“ – Folge 3: Handy ins Wasser gefallen – wer rettet es?  (9:16, ~38 s)

Rendern:   python3 videos/40_handy_wasser.py
Vorschau:  python3 videos/40_handy_wasser.py --stills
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
                       ease_out_back, glow, layer, lerp, mix, place, prog, text_sprite)
from ev.shorts import word_captions  # noqa: E402

tts.TEMPO = 1.12
tts.VOICE_SETTINGS = {"stability": 0.3, "similarity_boost": 0.8, "style": 0.5, "use_speaker_boost": True}

BG = ((0, "#071a26"), (0.55, "#0c2a3c"), (1, "#123a52"))
HOT = ((0, "#2a0e0a"), (0.55, "#40160e"), (1, "#5a2012"))
RED = "#ff3b3b"
GREEN = "#2ecc71"
GOLD = "#FFD23F"
ORANGE = "#ff8a3d"
WATER = "#4fb4ff"
WHITE = "#ffffff"
INK = "#14213d"
TABLE = "#6a4a32"

PEOPLE = {"Tim": ("#4fa3ff", "A"), "Lea": ("#ff6bd6", "B"), "Max": ("#ff9f3d", "C")}
COLX = {"Tim": 190, "Lea": 540, "Max": 890}
STATE = {"Tim": "aus + Luft", "Lea": "Reis", "Max": "Föhn heiß"}
ST_Y = 1180

rng = random.Random(40)
SPLASH = [(rng.uniform(-1, 1), rng.uniform(0.4, 1), rng.uniform(8, 18)) for _ in range(22)]
RICE = [(rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0, 3.14)) for _ in range(60)]
DUST = [(rng.uniform(-1, 1), rng.uniform(0, 1), rng.uniform(0, 1)) for _ in range(24)]
DROPS = [(rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8), rng.uniform(0, 1)) for _ in range(16)]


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
    img = Image.new("RGBA", (660 * S, 220 * S), (0, 0, 0, 0))
    ip = Pen(img)
    ip.rrect((10, 10, 650, 210), 24, "#fff6eeee", col, 14)
    place(img, text_sprite(text, 120, color=col, stroke=0), 330, 110)
    img = img.rotate(8, expand=True, resample=Image.BILINEAR)
    place(cv, img, x, y, scale, alpha)


def do_stamp(cv, t, t0, x, y, text="FALSCH!", col=RED):
    if t > t0 - 0.12:
        k = prog(t, t0 - 0.12, t0)
        stamp(cv, x, y, lerp(2.2, 1.0, ease_in_out(k)), min(1, 2 * k), text, col)


def check(p, x, y, r, k=1.0, col=GREEN):
    if k <= 0.02:
        return
    p.circle(x, y, r * k, col)
    p.line([(x - r * 0.45, y), (x - r * 0.1, y + r * 0.35), (x + r * 0.5, y - r * 0.35)], WHITE, r * 0.2 * k)


# ------------------------------------------------------------ Bausteine
def phone(cv, p, x, y, s=1.0, on=0.0, wet=0.0, t=0.0, rot=0.0):
    img = Image.new("RGBA", (int(260 * s) * S, int(480 * s) * S), (0, 0, 0, 0))
    ip = Pen(img)
    w, h = 220 * s, 440 * s
    ox, oy = 20 * s, 20 * s
    ip.rrect((ox, oy, ox + w, oy + h), 36 * s, "#1a1d24", "#5a6270", 5 * s)
    scr = mix("#05070a", "#2a7bd5", on)
    ip.rrect((ox + 12 * s, oy + 12 * s, ox + w - 12 * s, oy + h - 12 * s), 28 * s, scr)
    if on > 0.3:
        for i in range(3):
            for j in range(4):
                ip.rrect((ox + 34 * s + i * 58 * s, oy + 60 * s + j * 70 * s, ox + 78 * s + i * 58 * s,
                          oy + 104 * s + j * 70 * s), 12 * s, mix(scr, WHITE, 0.45 * on))
    ip.rrect((ox + w / 2 - 34 * s, oy + 20 * s, ox + w / 2 + 34 * s, oy + 34 * s), 7 * s, "#000000")
    if wet > 0:
        for u, v, ph in DROPS:
            r = 12 * s * wet * (0.6 + 0.4 * ph)
            if r > 1:
                cx, cy = ox + w / 2 + u * w * 0.45, oy + h / 2 + v * h * 0.45
                ip.circle(cx, cy, r, "#9fd8ff")
                ip.circle(cx - r * 0.3, cy - r * 0.3, r * 0.3, WHITE)
    if rot:
        img = img.rotate(rot, expand=True, resample=Image.BICUBIC)
    place(cv, img, x, y)


def glass(p, x, y, w=380, h=520, level=0.7, back=True):
    if back:
        p.rrect((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 30, "#2a4a60")
    wy = y + h / 2 - h * level
    return wy


def glass_front(cv, x, y, w=380, h=520, level=0.7, t=0.0):
    lay, lp = layer()
    wy = y + h / 2 - h * level
    lp.d.rounded_rectangle([(x - w / 2 + 10) * S, wy * S, (x + w / 2 - 10) * S, (y + h / 2 - 10) * S],
                           radius=int(24 * S), fill=(79, 180, 255, 120))
    for i in range(6):
        u = (t * 0.5 + i / 6) % 1.0
        bx = x - w / 3 + (i * 53) % int(w * 0.66)
        by = lerp(y + h / 2 - 30, wy + 10, u)
        lp.d.ellipse([(bx - 8) * S, (by - 8) * S, (bx + 8) * S, (by + 8) * S], outline=(255, 255, 255, 180),
                     width=int(3 * S))
    cv.alpha_composite(lay)
    p = Pen(cv)
    p.rrect((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 30, None, "#cfe8ff", 8)
    p.line([(x - w / 2 + 30, y - h / 2 + 40), (x - w / 2 + 30, y + h / 2 - 60)], "#e8f6ff", 10)


def table(p):
    p.rrect((-20, 1400, 1100, 1960), 0, TABLE)
    p.rrect((-20, 1400, 1100, 1430), 0, "#8a6444")


def towel(p, x, y, s=1.0):
    p.rrect((x - 160 * s, y - 230 * s, x + 160 * s, y + 230 * s), 24 * s, "#e8eef6")
    for i in range(5):
        yy = y - 190 * s + i * 95 * s
        p.line([(x - 160 * s, yy), (x + 160 * s, yy)], "#a9c4e8", 10 * s, caps=False)


def rice_bowl(p, x, y, s=1.0):
    p.d.pieslice([(x - 170 * s) * S, (y - 120 * s) * S, (x + 170 * s) * S, (y + 200 * s) * S], 0, 180,
                 fill=(212, 120, 70, 255))
    p.ellipse((x - 170 * s, y - 45 * s, x + 170 * s, y + 45 * s), "#f4efe2")
    for u, v, a in RICE[:40]:
        rx, ry = x + u * 150 * s, y + v * 34 * s
        p.line([(rx - 8 * s * math.cos(a), ry - 4 * s * math.sin(a)), (rx + 8 * s * math.cos(a), ry + 4 * s * math.sin(a))],
               "#d8d0bc", 5 * s)


def hairdryer(p, x, y, t, s=1.0):
    p.rrect((x - 110 * s, y - 60 * s, x + 90 * s, y + 60 * s), 50 * s, "#c13a6a")
    p.rrect((x + 70 * s, y - 40 * s, x + 130 * s, y + 40 * s), 14 * s, "#8a2a4a")
    p.rrect((x - 70 * s, y + 30 * s, x - 20 * s, y + 200 * s), 22 * s, "#c13a6a")
    for i in range(4):
        u = (t * 1.5 + i / 4) % 1.0
        xx = x + 140 * s + u * 160 * s
        p.line([(xx + 18 * math.sin(v * 9 + t * 8), y - 50 * s + v * 100 * s) for v in [j / 6 for j in range(7)]],
               mix("#5a2012", ORANGE, 1 - u), 8)


def tag(cv, name, x, y, k=1.0, state=1.0):
    col, letter = PEOPLE[name]
    pill(cv, f"{letter}  {name}", x, y, col, scale=k, size=42, fg=WHITE)
    if state > 0.02:
        pill(cv, STATE[name], x, y + 66, WHITE, scale=state, size=34)


def stations(t, show=None, tags=1.0, results=None):
    """Alle drei Varianten nebeneinander. results: {name: 'ok'|'bad'}."""
    show = show or {n: 1.0 for n in COLX}
    results = results or {}
    cv = canvas(BG)
    p = Pen(cv)
    table(p)
    s = 0.78
    for n, x in COLX.items():
        k = show.get(n, 0)
        if k <= 0.02:
            continue
        if n == "Tim":
            towel(p, x, ST_Y, 0.95)
            phone(cv, p, x, ST_Y, s, on=1.0 if results.get(n) == "ok" else 0.0, wet=0.6)
        elif n == "Lea":
            phone(cv, p, x, ST_Y - 60, s, on=0.0, wet=0.6, rot=-12)
            rice_bowl(p, x, ST_Y + 80, 0.95)
        else:
            phone(cv, p, x - 40, ST_Y, s, on=0.0, wet=0.3)
            hairdryer(p, x - 30, ST_Y - 300, t, 0.7)
            place(cv, glow(120, ORANGE, 0.35), x - 30, ST_Y)
        if tags > 0:
            tag(cv, n, x, 1540, k * tags, k * tags)
        r = results.get(n)
        if r == "bad":
            p.circle(x + 100, ST_Y - 220, 44, RED)
            p.line([(x + 80, ST_Y - 240), (x + 120, ST_Y - 200)], WHITE, 10)
            p.line([(x + 80, ST_Y - 200), (x + 120, ST_Y - 240)], WHITE, 10)
        elif r == "ok":
            check(p, x + 100, ST_Y - 220, 44)
    return cv, p


# ------------------------------------------------------------ Szenen
def splash_scene(t, fall=(0.15, 0.55), label=True):
    cv = canvas(BG)
    p = Pen(cv)
    table(p)
    gx, gy = 540, 1180
    glass(p, gx, gy)
    f = prog(t, *fall)
    py = lerp(800, gy + 40, f * f)
    rot = lerp(-25, 8, f)
    phone(cv, p, gx, py, 0.95, on=1.0 if f < 1 else max(0, 1 - prog(t, fall[1], fall[1] + 0.6)), t=t, rot=rot)
    glass_front(cv, gx, gy, level=0.7 + 0.08 * (f >= 1), t=t)
    if f >= 1:
        u = prog(t, fall[1], fall[1] + 0.8)
        for dx, dy, r in SPLASH:
            x = gx + dx * 300 * u
            y = gy - 200 - dy * 380 * math.sin(u * math.pi) - 60 * u
            if u < 1:
                p.circle(x, y, r * (1 - u * 0.5), WATER)
        if label:
            place(cv, text_sprite("*PLATSCH!*", 150, hl=WATER), 540, 850, ease_out_back(prog(t, fall[1], fall[1] + 0.3)))
    return cv, p, f


def s1_hook(t):
    cv, p, f = splash_scene(t)
    if t > 1.6:
        pill(cv, "Wer rettet es?", 540, 1620, GOLD, scale=ease_out_back(prog(t, 1.6, 1.95)), size=62)
    sh = 18 * (1 - prog(t, 0.55, 1.1)) if t > 0.55 else 0
    return punch(cv, t, 0.5, 1.12, sh)


def s2_wahl(t):
    show = {"Tim": ease_out_back(prog(t, 0.3, 0.7)), "Lea": ease_out_back(prog(t, 2.3, 2.7)),
            "Max": ease_out_back(prog(t, 3.3, 3.7))}
    cv, p = stations(t, show)
    return punch(cv, t)


def s3_countdown(t):
    cv, p = stations(t)
    if t < 1.9:
        place(cv, text_sprite("?", 200, color=GOLD), 540, 1760, ease_out_back(prog(t, 0.0, 0.35)))
    return punch(cv, t)


def countdown_overlay(base):
    """Countdown-Zahlen exakt zu den gesprochenen Wörtern „Drei, zwei, eins“."""
    from ev.shorts import _approx_words

    def overlay(cv, ta, t):
        base(cv, ta, t)
        words = tts.LAST_WORDS if (ta is not None and tts.LAST_WORDS) else _approx_words(VIDEO)
        now = ta if (ta is not None and tts.LAST_WORDS) else t
        idx = [i for i, (_, _, w) in enumerate(words[:-1])
               if w.strip(",.…!").lower() == "drei" and words[i + 1][2].lower().startswith("zwei")]
        if not idx:
            return
        nums = words[idx[0]:idx[0] + 3]
        for k, (s0, s1, w) in enumerate(nums):
            nxt = nums[k + 1][0] if k + 1 < len(nums) else s1 + 0.35
            if s0 - 0.05 <= now < nxt:
                u = prog(now, s0 - 0.05, s0 + 0.2)
                place(cv, glow(140, GOLD, 0.4), 540, 1760)
                place(cv, text_sprite(str(3 - k), 220, color=GOLD), 540, 1760, lerp(1.5, 1.0, ease_out(u)))
    return overlay


def s4_lea(t):
    cv = canvas(BG)
    p = Pen(cv)
    # Nahaufnahme: Unterkante des Handys mit Ladebuchse
    p.rrect((140, 700, 940, 1260), 80, "#1a1d24", "#5a6270", 8)
    p.rrect((170, 730, 910, 1230), 60, "#05070a")
    p.rrect((140, 1180, 940, 1320), 50, "#2a2e38")
    p.rrect((440, 1240, 640, 1290), 25, "#05070a")
    for i in range(5):
        p.circle(240 + i * 28, 1265, 8, "#05070a")
        p.circle(760 + i * 28, 1265, 8, "#05070a")
    # Reis + Staub fliegen in die Öffnungen
    for i, (u, v, ph) in enumerate(DUST):
        f = prog(t, 0.3 + ph * 0.8, 1.3 + ph * 0.8)
        if f <= 0:
            continue
        tx = 540 + u * 90 if i % 3 else (250 + (i % 5) * 28 if u < 0 else 770 + (i % 5) * 28)
        x = lerp(540 + u * 420, tx, ease_in_out(f))
        y = lerp(1700 - v * 200, 1265, ease_in_out(f))
        if i % 2:
            p.line([(x - 12, y - 5), (x + 12, y + 5)], "#f4efe2", 9)
        else:
            p.circle(x, y, 5, "#c9c0a8")
    pill(cv, "Reis-Staub in der Buchse", 540, 1500, "#f4efe2", scale=ease_out_back(prog(t, 1.0, 1.35)), size=46)
    tag(cv, "Lea", 540, 1620, 1.0, 0)
    do_stamp(cv, t, 1.9, 540, 960)
    return punch(cv, t)


def s5_max(t):
    cv = canvas(HOT)
    p = Pen(cv)
    x, y = 540, 1150
    p.rrect((x - 230, y - 420, x + 230, y + 420), 70, "#1a1d24", "#5a6270", 8)
    swell = ease_out(prog(t, 0.3, 1.6))
    w, h = 170 + 26 * swell, 300 + 20 * swell
    col = mix("#3a8a4a", RED, swell)
    place(cv, glow(260, RED, 0.5 * swell), x, y)
    p.rrect((x - w, y - h, x + w, y + h), 40 + 40 * swell, col, WHITE, 6)
    place(cv, text_sprite("AKKU", 70, color=WHITE), x, y)
    hairdryer(p, 160, 760, t, 0.8)
    if swell > 0.6:
        k = ease_out_back(prog(t, 1.2, 1.5))
        p.poly([(860, 700 - 90 * k), (860 + 90 * k, 700 + 70 * k), (860 - 90 * k, 700 + 70 * k)], GOLD)
        place(cv, text_sprite("!", 90, color=INK, stroke=0), 860, 715, k)
    tag(cv, "Max", 540, 1660, 1.0, 0)
    do_stamp(cv, t, 1.8, 540, 1150)
    return punch(cv, t, shake=6 * swell if t < 1.8 else 0)


def s6_tim(t):
    cv = canvas(BG)
    p = Pen(cv)
    table(p)
    towel(p, 540, 1150)
    dry = ease_in_out(prog(t, 0.2, 1.6))
    on = ease_out(prog(t, 1.7, 2.2))
    phone(cv, p, 540, 1150, 0.95, on=on, wet=1.0 - dry)
    for i in range(6):
        u = (t * 0.6 + i / 6) % 1.0
        if dry < 1:
            xx = 380 + i * 64
            p.line([(xx + 10 * math.sin(v * 7 + t * 3), 880 - u * 160 - v * 50) for v in [j / 6 for j in range(7)]],
                   mix("#0c2a3c", "#9fd8ff", (1 - u) * (1 - dry)), 6)
    if on > 0.5:
        place(cv, glow(260, "#2a7bd5", 0.4 * on), 540, 1150)
    tag(cv, "Tim", 540, 1560, 1.0, 0)
    do_stamp(cv, t, 2.1, 540, 900, "RICHTIG!", GREEN)
    if t > 2.6:
        pill(cv, "so empfehlen es die Hersteller", 540, 1680, GREEN, scale=ease_out_back(prog(t, 2.6, 2.95)),
             fg=WHITE, size=44)
    return punch(cv, t)


def s7_laden(t):
    cv = canvas(BG)
    p = Pen(cv)
    table(p)
    phone(cv, p, 540, 1000, 0.8, on=0.0, wet=0.7)
    py = lerp(1700, 1320, ease_out(prog(t, 0.2, 1.0)))
    p.rrect((520, py, 560, 1960), 14, WHITE)
    p.rrect((500, py - 40, 580, py + 60), 16, "#d9dde6")
    p.rrect((525, py - 70, 555, py - 40), 6, "#b0b6c2")
    k = ease_out_back(prog(t, 0.9, 1.25))
    if k > 0.02:
        p.circle(780, 1330, 100 * k, RED)
        p.rrect((780 - 60 * k, 1330 - 16 * k, 780 + 60 * k, 1330 + 16 * k), 8 * k, WHITE)
    pill(cv, "Erst laden, wenn trocken!", 540, 1780, GOLD, scale=ease_out_back(prog(t, 1.2, 1.55)), size=52)
    return punch(cv, t)


def s8_ende(t):
    cv, p, f = splash_scene(t, fall=(0.05, 0.45), label=False)
    pill(cv, "Für wen hättest du dich entschieden?", 540, 1620, GOLD, scale=ease_out_back(prog(t, 0.4, 0.75)),
         size=46)
    sh = 12 * (1 - prog(t, 0.45, 0.9)) if t > 0.45 else 0
    return punch(cv, t, shake=sh)


SCENES = [
    (3.0, s1_hook, [(0.0, "Platsch! Dein Handy liegt im Wasser. Wer rettet es richtig?")]),
    (4.6, s2_wahl, [(0.1, "Tim schaltet es aus, trocknet es ab und lässt es liegen. Lea packt es in Reis. Und Max föhnt es richtig heiß.")]),
    (3.2, s3_countdown, [(0.1, "Was glaubst du? Schreib's in die Kommentare! Drei, zwei, eins …")]),
    (4.4, s4_lea, [(0.1, "Lea: falsch! Reis zieht kaum Wasser aus dem Handy – und Krümel und Staub können in die Öffnungen geraten.")]),
    (3.0, s5_max, [(0.1, "Max: auch falsch! Heiße Luft kann Akku und Kleber beschädigen.")]),
    (4.2, s6_tim, [(0.1, "Tim: richtig! Ausschalten, abtrocknen, an der Luft trocknen lassen. Das empfehlen sogar die Hersteller.")]),
    (2.8, s7_laden, [(0.1, "Und ganz wichtig: Erst laden, wenn es wieder trocken ist.")]),
    (2.4, s8_ende, [(0.1, "Speicher dir das! Und folge für mehr.")]),
]


def _sfx():
    starts = [sum(d for d, _, _ in SCENES[:i]) for i in range(len(SCENES))]
    out = [(s, "whoosh", 0.3) for s in starts[1:]]
    out += [(starts[0] + 0.5, "splash", 0.8),
            (starts[1] + 0.3, "pop", 0.4), (starts[1] + 2.3, "pop", 0.4), (starts[1] + 3.3, "pop", 0.4),
            (starts[3] + 1.9, "stamp", 0.7),
            (starts[4] + 1.8, "stamp", 0.7),
            (starts[5] + 2.1, "ding", 0.6),
            (starts[6] + 1.0, "wrong", 0.4),
            (starts[7] + 0.4, "splash", 0.6)]
    return out


VIDEO = Video(SCENES, sfx=_sfx())
VIDEO.overlay = countdown_overlay(word_captions(VIDEO, y=520))

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=0.9)
