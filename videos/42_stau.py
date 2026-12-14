"""Reihe „Wer macht's richtig?“ – Folge 5: Stau, Spur endet – wer kommt am schnellsten durch?  (9:16, ~38 s)

Rendern:   python3 videos/42_stau.py
Vorschau:  python3 videos/42_stau.py --stills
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
                       ease_out_back, glow, lerp, place, prog, text_sprite)
from ev.shorts import word_captions  # noqa: E402

tts.TEMPO = 1.12
tts.VOICE_SETTINGS = {"stability": 0.3, "similarity_boost": 0.8, "style": 0.5, "use_speaker_boost": True}

BG = ((0, "#10141c"), (0.55, "#141a24"), (1, "#18202c"))
RED = "#ff3b3b"
GREEN = "#2ecc71"
GOLD = "#FFD23F"
ORANGE = "#ff8a3d"
WHITE = "#ffffff"
INK = "#14213d"
ROAD = "#30333c"
VERGE = "#1c3326"

PEOPLE = {"Tim": ("#4fa3ff", "A"), "Lea": ("#ff6bd6", "B"), "Max": ("#ff9f3d", "C")}
STATE = {"Tim": "Zickzack", "Lea": "früh rüber", "Max": "bis zum Ende"}
LX, RX = 360, 720          # Fahrspuren (Mitte)
YM = 760                   # hier endet die rechte Spur
CS = 1.25                  # Autogröße
G = 300                    # Abstand im Reißverschluss
GREYS = ["#8a93a6", "#6d7689", "#a9b0bf", "#7c8598", "#c3c8d2"]

rng = random.Random(42)
SHADES = [rng.choice(GREYS) for _ in range(80)]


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


def cross(p, x, y, r):
    p.circle(x, y, r, RED)
    p.line([(x - r * 0.45, y - r * 0.45), (x + r * 0.45, y + r * 0.45)], WHITE, r * 0.22)
    p.line([(x - r * 0.45, y + r * 0.45), (x + r * 0.45, y - r * 0.45)], WHITE, r * 0.22)


# ------------------------------------------------------------ Straße & Autos
def road(cv, p, sign=False, t=0.0):
    p.rrect((-10, -10, 1090, 1970), 0, VERGE)
    p.rrect((180, -10, 900, 1970), 0, ROAD)
    p.line([(190, -10), (190, 1970)], "#d8dbe2", 8, caps=False)
    p.line([(890, YM + 280), (890, 1970)], "#d8dbe2", 8, caps=False)
    for y in range(YM + 300, 1980, 130):
        p.line([(540, y), (540, y + 65)], "#d8dbe2", 8, caps=False)
    # Baustelle: rechte Spur endet
    p.poly([(900, YM + 280), (900, -10), (560, -10), (560, YM - 40)], "#4a3a22")
    for k in range(11):
        y = YM + 270 - k * 31
        x = lerp(888, 566, k / 10)
        p.rrect((x - 13, y - 28, x + 13, y + 28), 6, RED if k % 2 else WHITE)
    for y in range(-10, YM - 60, 70):
        p.rrect((556, y, 576, y + 40), 4, RED)
    if sign:
        sx, sy = 990, YM + 420
        p.line([(sx, sy + 60), (sx, sy + 170)], "#9aa0ad", 10, caps=False)
        p.rrect((sx - 80, sy - 85, sx + 80, sy + 85), 16, GOLD, INK, 6)
        p.line([(sx - 40, sy + 55), (sx - 40, sy - 50)], INK, 16)
        p.line([(sx + 40, sy + 55), (sx + 40, sy), (sx - 10, sy - 40)], INK, 16)
        p.poly([(sx - 40, sy - 70), (sx - 62, sy - 40), (sx - 18, sy - 40)], INK)


def car(cv, x, y, col, ang=0.0, brake=0.0, s=1.0, label=None):
    s *= CS
    w, h = 116 * s, 186 * s
    img = Image.new("RGBA", (int((w + 40) * S), int((h + 40) * S)), (0, 0, 0, 0))
    ip = Pen(img)
    ox, oy = 20, 20
    ip.rrect((ox, oy, ox + w, oy + h), 30 * s, col, "#0b0d12", 4)
    ip.rrect((ox + 14 * s, oy + 36 * s, ox + w - 14 * s, oy + 70 * s), 10 * s, "#1a2230")
    ip.rrect((ox + 16 * s, oy + 140 * s, ox + w - 16 * s, oy + 164 * s), 8 * s, "#1a2230")
    ip.rrect((ox + 18 * s, oy + 76 * s, ox + w - 18 * s, oy + 132 * s), 12 * s, "#ffffff22")
    ip.rrect((ox + 10 * s, oy + 2 * s, ox + 34 * s, oy + 12 * s), 4 * s, "#fff4c2")
    ip.rrect((ox + w - 34 * s, oy + 2 * s, ox + w - 10 * s, oy + 12 * s), 4 * s, "#fff4c2")
    bc = "#ff2a2a" if brake > 0.5 else "#7a1a1a"
    ip.rrect((ox + 8 * s, oy + h - 12 * s, ox + 36 * s, oy + h - 1 * s), 4 * s, bc)
    ip.rrect((ox + w - 36 * s, oy + h - 12 * s, ox + w - 8 * s, oy + h - 1 * s), 4 * s, bc)
    if label:
        place(img, text_sprite(label, 54 * s, color=WHITE), ox + w / 2, oy + h / 2 + 10 * s)
    if brake > 0.5:
        place(cv, glow(70 * s, RED, 0.35), x, y + h / 2 * math.cos(math.radians(ang)))
    if ang:
        img = img.rotate(ang, expand=True, resample=Image.BICUBIC)
    place(cv, img, x, y)


def blink(t, i):
    return 1.0 if (math.sin(t * 5 + i * 1.7) > -0.3) else 0.0


def tag(cv, name, x, y, k=1.0, state=1.0, size=36):
    col, letter = PEOPLE[name]
    pill(cv, f"{letter}  {name}", x, y, col, scale=k, size=size, fg=WHITE)
    if state > 0.02:
        pill(cv, STATE[name], x, y + 58, WHITE, scale=state, size=28)


def zipper(cv, t, v=170, g=G, y0=5.0, special=None, labels=False, brake=False):
    """Reißverschluss: Autos fahren abwechselnd aus linker/rechter Spur in die eine Spur."""
    for i in range(-8, 40):
        y = y0 - v * t + i * g
        if y < -220 or y > 2150:
            continue
        right = i % 2 == 1
        x, ang = LX, 0.0
        if right:
            u = prog(y, YM + 320, YM - 20)
            x = lerp(RX, LX, ease_in_out(u))
            ang = 30 * math.sin(math.pi * u)
        col = SHADES[i % len(SHADES)]
        if special and i in special:
            col = special[i]
        lab = ("L" if not right else "R") if labels and 0 < y < 1900 else None
        car(cv, x, y, col, ang, brake=blink(t, i) if brake else 0.0, label=lab)


# ------------------------------------------------------------ Szenen
def jam(t, shake_scene=True):
    cv = canvas(BG)
    p = Pen(cv)
    road(cv, p, sign=True, t=t)
    crawl = 25 * t
    cars = [(LX, 140 + 262 * k) for k in range(8)] + [(RX, 1170 + 262 * k) for k in range(4)]
    special = {4: PEOPLE["Tim"][0], 9: PEOPLE["Max"][0], 10: PEOPLE["Lea"][0]}
    for i, (x, y) in enumerate(cars):
        car(cv, x, y - crawl, special.get(i, SHADES[i]), brake=blink(t, i))
    return cv, p


def s1_hook(t):
    cv, p = jam(t)
    k = ease_out_back(prog(t, 0.1, 0.45))
    pill(cv, "SPUR ENDET!", 730, 700, RED, scale=k, size=46, fg=WHITE)
    if t > 1.5:
        pill(cv, "Wer kommt schneller durch?", 540, 1640, GOLD, scale=ease_out_back(prog(t, 1.5, 1.85)), size=54)
    return punch(cv, t, 0.5, 1.12, 8 * (1 - prog(t, 0.0, 1.2)))


WAHL = {"Tim": (LX, 1200), "Lea": (RX, 1760), "Max": (RX, 1200)}
TAGPOS = {"Tim": (LX, 1375), "Lea": (LX, 1740), "Max": (RX, 1375)}


def overview(t, show=None, results=None):
    show = show or {n: 1.0 for n in WAHL}
    results = results or {}
    cv = canvas(BG)
    p = Pen(cv)
    road(cv, p)
    for i, (x, y) in enumerate([(LX, 880), (LX, 600)]):
        car(cv, x, y, SHADES[i + 3], brake=blink(t, i))
    for n, (x, y) in WAHL.items():
        k = show.get(n, 0)
        if k <= 0.02:
            continue
        col = PEOPLE[n][0]
        a = min(1, k)
        if n == "Tim":
            pts = [(x + (180 if j % 2 else 0), y - 150 - j * 75) for j in range(5)]
            p.line(pts[:int(1 + 4 * a)], col, 12)
        elif n == "Lea":
            pts = [(lerp(x, LX, ease_in_out(j / 8)), y - 150 - j * 14) for j in range(9)]
            p.line(pts[:int(1 + 8 * a)], col, 12)
            if a >= 1:
                p.arrow(*pts[-2], LX, pts[-1][1] - 30, col, 12, 34)
        else:
            if a >= 1:
                p.line([(x, y - 150), (x, YM + 150)], col, 12)
                p.arrow(x, YM + 150, LX + 60, YM - 40, col, 12, 34)
        car(cv, x, y, col, s=k, brake=1)
        tag(cv, n, *TAGPOS[n], k, k, size=34)
        r = results.get(n)
        if r == "bad":
            cross(p, x + 110, y - 60, 40)
        elif r == "ok":
            check(p, x + 110, y - 60, 40)
    return cv, p


def s2_wahl(t):
    show = {"Tim": ease_out_back(prog(t, 0.3, 0.7)), "Lea": ease_out_back(prog(t, 1.8, 2.2)),
            "Max": ease_out_back(prog(t, 3.5, 3.9))}
    cv, p = overview(t, show)
    return punch(cv, t)


def s3_countdown(t):
    cv, p = overview(t)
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


def s4_tim(t):
    cv = canvas(BG)
    p = Pen(cv)
    road(cv, p)
    v = 50
    for i in range(14):
        lane = LX if i % 2 == 0 else RX
        y = 700 + i * 150 - v * t
        if y > YM + 300 or lane == LX:
            car(cv, lane, y, SHADES[i], brake=blink(t, i))
    ph = t * 3.4
    x = 540 + 180 * math.sin(ph)
    y = lerp(1820, 1300, ease_in_out(prog(t, 0.0, 2.6)))
    ang = -28 * math.cos(ph)
    car(cv, x, y, PEOPLE["Tim"][0], ang)
    if 0.8 < t < 1.6:
        place(cv, text_sprite("*HUP!*", 130, hl=ORANGE), 540, 880, ease_out_back(prog(t, 0.8, 1.05)))
        p.circle(x + 90 * math.copysign(1, math.cos(ph)), y - 60, 34, GOLD)
        place(cv, text_sprite("!", 60, color=INK, stroke=0), x + 90 * math.copysign(1, math.cos(ph)), y - 60)
    tag(cv, "Tim", 90, 1580, 1.0, 0, size=30)
    do_stamp(cv, t, 1.7, 540, 1060)
    if t > 2.4:
        pill(cv, "nur Sekunden schneller", 540, 1760, ORANGE, scale=ease_out_back(prog(t, 2.4, 2.75)), size=48)
    sh = 12 * (1 - prog(t, 0.8, 1.4)) if t > 0.8 else 0
    return punch(cv, t, shake=sh)


def s5_lea(t):
    cv = canvas(BG)
    p = Pen(cv)
    road(cv, p)
    for i in range(6):
        y = 120 + i * 262 - 20 * t
        car(cv, LX, y, SHADES[i + 7], brake=blink(t, i))
    u = ease_in_out(prog(t, 0.1, 0.8))
    lx = lerp(RX, LX, u)
    car(cv, lx, 1720 - 20 * t, PEOPLE["Lea"][0], 30 * math.sin(math.pi * u), brake=1)
    k = ease_out_back(prog(t, 0.7, 1.0))
    if k > 0.02:
        p.line([(RX, 1780), (RX, 1080)], GOLD, 8)
        pill(cv, "leer!", RX, 1360, GOLD, scale=k, size=48)
    tag(cv, "Lea", 990, 1660, 1.0, 0, size=30)
    do_stamp(cv, t, 1.6, 540, 1060)
    if t > 2.3:
        pill(cv, "Stau wird länger", 540, 1870, RED, scale=ease_out_back(prog(t, 2.3, 2.65)), size=48, fg=WHITE)
    return punch(cv, t)


def s6_max(t):
    cv = canvas(BG)
    p = Pen(cv)
    road(cv, p)
    zipper(cv, t, y0=YM + 150 + 170 * 1.1 - 5 * G, special={5: PEOPLE["Max"][0]})
    do_stamp(cv, t, 1.3, 540, 1320, "RICHTIG!", GREEN)
    tag(cv, "Max", 990, 1560, 1.0, 0, size=30)
    if t > 2.6:
        pill(cv, "Reißverschluss = Pflicht", 540, 1760, GREEN, scale=ease_out_back(prog(t, 2.6, 2.95)),
             fg=WHITE, size=48)
    return punch(cv, t)


def s7_tipp(t):
    cv = canvas(BG)
    p = Pen(cv)
    road(cv, p)
    zipper(cv, t, y0=200, labels=True)
    pill(cv, "einer links, einer rechts", 540, 1760, GOLD, scale=ease_out_back(prog(t, 0.6, 0.95)), size=50)
    check(p, 990, 1450, 55, ease_out_back(prog(t, 1.2, 1.5)))
    return punch(cv, t)


def s8_ende(t):
    cv, p = jam(t)
    pill(cv, "Für wen hättest du dich entschieden?", 540, 1640, GOLD, scale=ease_out_back(prog(t, 0.4, 0.75)),
         size=46)
    return punch(cv, t, shake=8 * (1 - prog(t, 0.0, 1.0)))


SCENES = [
    (3.0, s1_hook, [(0.0, "Stau! Die Spur endet. Drei Fahrer – wer kommt am schnellsten durch?")]),
    (5.0, s2_wahl, [(0.1, "Tim wechselt ständig die Spur. Lea wechselt schon ganz früh rüber. Und Max fährt bis zum Ende und fädelt sich dort ein.")]),
    (3.2, s3_countdown, [(0.1, "Was glaubst du? Schreib's in die Kommentare! Drei, zwei, eins …")]),
    (4.4, s4_tim, [(0.1, "Tim: falsch! Ständig Spur wechseln bringt meist nur Sekunden – aber viel mehr Unfallgefahr. Die andere Spur wirkt nur schneller.")]),
    (3.4, s5_lea, [(0.1, "Lea: auch falsch! Wer zu früh wechselt, lässt die freie Spur leer – und der Stau wird länger.")]),
    (4.4, s6_max, [(0.1, "Max: richtig! Bis zum Ende fahren, dann abwechselnd einfädeln. Das ist der Reißverschluss – und in Deutschland sogar Pflicht.")]),
    (2.6, s7_tipp, [(0.1, "Ganz einfach: Immer einer von links, einer von rechts.")]),
    (2.6, s8_ende, [(0.1, "Speicher dir das! Und folge für mehr.")]),
]


def _sfx():
    starts = [sum(d for d, _, _ in SCENES[:i]) for i in range(len(SCENES))]
    out = [(s, "whoosh", 0.3) for s in starts[1:]]
    out += [(starts[0] + 0.1, "pop", 0.5),
            (starts[1] + 0.3, "pop", 0.4), (starts[1] + 1.8, "pop", 0.4), (starts[1] + 3.5, "pop", 0.4),
            (starts[3] + 0.8, "honk", 0.7), (starts[3] + 1.7, "stamp", 0.7),
            (starts[4] + 1.6, "stamp", 0.7),
            (starts[5] + 1.3, "ding", 0.6),
            (starts[6] + 1.2, "pop", 0.4)]
    return out


VIDEO = Video(SCENES, sfx=_sfx())
VIDEO.overlay = countdown_overlay(word_captions(VIDEO, y=520))

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=1.0)
