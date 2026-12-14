"""Reihe „Wer macht's richtig?“ – Folge 4: Fettbrand in der Pfanne – wer löscht richtig?  (9:16, ~36 s)

Rendern:   python3 videos/41_fettbrand.py
Vorschau:  python3 videos/41_fettbrand.py --stills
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

BG = ((0, "#151827"), (0.55, "#1e2236"), (1, "#272c44"))
HOT = ((0, "#2a0e0a"), (0.55, "#40160e"), (1, "#5a2012"))
RED = "#ff3b3b"
GREEN = "#2ecc71"
GOLD = "#FFD23F"
ORANGE = "#ff8a3d"
WATER = "#4fb4ff"
WHITE = "#ffffff"
INK = "#14213d"
SKIN = "#f6c9a8"
CHAR = "#3a3a3e"
TOP = 1400  # Oberkante der Arbeitsplatte

PEOPLE = {"Tim": ("#4fa3ff", "A"), "Lea": ("#ff6bd6", "B"), "Max": ("#ff9f3d", "C")}
COLX = {"Tim": 190, "Lea": 540, "Max": 890}
STATE = {"Tim": "Wasser", "Lea": "Deckel", "Max": "Mehl"}

rng = random.Random(41)
SMOKE = [(rng.uniform(-1, 1), rng.uniform(0, 1)) for _ in range(5)]
FAT = [(rng.uniform(-1, 1), rng.uniform(0.3, 1), rng.uniform(6, 14)) for _ in range(26)]
FLOUR = [(rng.uniform(-1, 1), rng.uniform(0, 1), rng.uniform(4, 9)) for _ in range(70)]
TONGUES = [(rng.uniform(-0.75, 0.75), rng.uniform(0.55, 1.0), rng.uniform(0, 6.28)) for _ in range(7)]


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


# ------------------------------------------------------------ Figuren
def person(p, x, feet, name, pose="stand", charred=0.0, skel=False, t=0.0, thumbs=False, s=1.0, reach=None):
    col, _ = PEOPLE[name]
    body = mix(col, CHAR, charred)
    skin = mix(SKIN, "#555558", charred)
    pants = mix("#2a2f45", CHAR, charred)
    if skel:
        body = skin = pants = "#111114"
    if pose == "stand":
        p.rrect((x - 30 * s, feet - 110 * s, x - 6 * s, feet), 10 * s, pants)
        p.rrect((x + 6 * s, feet - 110 * s, x + 30 * s, feet), 10 * s, pants)
        p.rrect((x - 44 * s, feet - 235 * s, x + 44 * s, feet - 100 * s), 32 * s, body)
        if reach:
            p.line([(x - 40 * s, feet - 210 * s), reach], body, 20 * s)
            p.circle(reach[0], reach[1], 13 * s, skin)
        else:
            p.line([(x - 40 * s, feet - 210 * s), (x - 66 * s, feet - 125 * s)], body, 20 * s)
        p.line([(x + 40 * s, feet - 210 * s), (x + 66 * s, feet - 125 * s)], body, 20 * s)
        hx, hy = x, feet - 282 * s
    elif pose == "crouch":
        pants = mix("#4a5a9a", CHAR, charred)
        p.ellipse((x - 30 * s, feet - 18 * s, x + 60 * s, feet + 8 * s), "#22263a")
        p.line([(x + 20 * s, feet - 10 * s), (x + 40 * s, feet - 100 * s)], pants, 34 * s)
        p.line([(x + 40 * s, feet - 100 * s), (x - 40 * s, feet - 80 * s)], pants, 38 * s)
        p.line([(x - 45 * s, feet - 95 * s), (x - 5 * s, feet - 200 * s)], body, 76 * s)
        p.line([(x - 5 * s, feet - 180 * s), (x + 45 * s, feet - 105 * s)], body, 22 * s)
        hx, hy = x + 20 * s, feet - 250 * s
    else:  # lie
        p.rrect((x - 70 * s, feet - 62 * s, x + 70 * s, feet - 6 * s), 26 * s, body)
        p.rrect((x + 60 * s, feet - 50 * s, x + 190 * s, feet - 30 * s), 10 * s, pants)
        p.rrect((x + 60 * s, feet - 28 * s, x + 190 * s, feet - 8 * s), 10 * s, pants)
        hx, hy = x - 112 * s, feet - 40 * s
    p.circle(hx, hy, 44 * s, skin)
    if skel:
        p.circle(hx, hy, 40 * s, None, WHITE, 6 * s)
        p.circle(hx - 14 * s, hy - 4 * s, 9 * s, WHITE)
        p.circle(hx + 14 * s, hy - 4 * s, 9 * s, WHITE)
        if pose == "stand":
            p.line([(x, feet - 236 * s), (x, feet - 110 * s)], WHITE, 7 * s)
            for i in range(4):
                yy = feet - 215 * s + i * 26 * s
                p.line([(x - 30 * s, yy), (x + 30 * s, yy)], WHITE, 5 * s)
            p.line([(x - 18 * s, feet - 105 * s), (x - 18 * s, feet)], WHITE, 6 * s)
            p.line([(x + 18 * s, feet - 105 * s), (x + 18 * s, feet)], WHITE, 6 * s)
        else:
            p.line([(x - 70 * s, feet - 34 * s), (x + 180 * s, feet - 34 * s)], WHITE, 7 * s)
            for i in range(4):
                xx = x - 50 * s + i * 28 * s
                p.line([(xx, feet - 56 * s), (xx, feet - 12 * s)], WHITE, 5 * s)
        return
    if charred > 0.5:
        for dx in (-14, 14):
            ex = hx + dx * s
            p.line([(ex - 7 * s, hy - 9 * s), (ex + 7 * s, hy + 5 * s)], WHITE, 4 * s)
            p.line([(ex - 7 * s, hy + 5 * s), (ex + 7 * s, hy - 9 * s)], WHITE, 4 * s)
        for k in range(7):
            a = math.pi + (k + 0.5) * math.pi / 7
            p.line([(hx + 40 * s * math.cos(a), hy + 40 * s * math.sin(a)),
                    (hx + 72 * s * math.cos(a), hy + 72 * s * math.sin(a))], "#222222", 6 * s)
        for i, (u, v) in enumerate(SMOKE):
            f = (t * 0.6 + v) % 1.0
            p.circle(hx + u * 30 * s + 10 * math.sin(t * 3 + i), hy - 70 * s - f * 160 * s, (14 + 26 * f) * s,
                     mix("#777780", "#141a2a", f))
    else:
        p.circle(hx - 14 * s, hy - 4 * s, 6 * s, INK)
        p.circle(hx + 14 * s, hy - 4 * s, 6 * s, INK)
        p.d.arc([(hx - 16 * s) * S, (hy + 4 * s) * S, (hx + 16 * s) * S, (hy + 22 * s) * S], 20, 160,
                fill=(20, 33, 61, 255), width=int(4 * S))
        p.d.chord([(hx - 44 * s) * S, (hy - 46 * s) * S, (hx + 44 * s) * S, (hy + 10 * s) * S], 180, 360,
                  fill=(tuple(int(v) for v in mix(col, "#000000", 0.35)) + (255,))[:4])
    if thumbs:
        p.rrect((hx + 50 * s, hy - 10 * s, hx + 84 * s, hy + 30 * s), 12 * s, SKIN)
        p.rrect((hx + 56 * s, hy - 46 * s, hx + 74 * s, hy - 4 * s), 9 * s, SKIN)



def tag(cv, name, x, y, k=1.0, state=1.0):
    col, letter = PEOPLE[name]
    pill(cv, f"{letter}  {name}", x, y, col, scale=k, size=42, fg=WHITE)
    if state > 0.02:
        pill(cv, STATE[name], x, y + 66, WHITE, scale=state, size=34)


# ------------------------------------------------------------ Küche
def kitchen(p):
    for i in range(0, 1100, 120):
        p.line([(i, 0), (i, TOP)], "#2a2f48", 3, caps=False)
    for j in range(60, TOP, 120):
        p.line([(0, j), (1080, j)], "#2a2f48", 3, caps=False)


def counter(p):
    p.rrect((-20, TOP, 1100, 1960), 0, "#6a4a32")
    p.rrect((-20, TOP, 1100, TOP + 34), 0, "#b07a52")
    for x0 in (30, 390, 750):
        p.rrect((x0, TOP + 80, x0 + 300, 1900), 16, None, "#5a3c28", 6)
        p.rrect((x0 + 130, TOP + 110, x0 + 170, TOP + 124), 7, "#c8a27e")


def knob(p, x, y, on=1.0, s=1.0):
    p.circle(x, y, 34 * s, "#2b2d36", "#8a8f9c", 4 * s)
    a = lerp(-math.pi / 2, math.pi * 0.25, on)
    p.line([(x, y), (x + 26 * s * math.cos(a), y + 26 * s * math.sin(a))], WHITE, 7 * s)
    p.circle(x + 48 * s, y - 26 * s, 9 * s, mix("#444450", RED, on))


def flames(cv, x, by, w, h, t, a=1.0):
    """Lodernde Flammen; by = Unterkante, w = Breite, h = Höhe."""
    if h < 4 or a <= 0.02:
        return
    place(cv, glow(max(w, h) * 0.9, ORANGE, 0.45 * a), x, by - h * 0.35)
    lay, lp = layer()
    for col, k in (("#ff4a1c", 1.0), ("#ff9f1c", 0.72), ("#ffe36a", 0.45)):
        for i, (u, hh, ph) in enumerate(TONGUES):
            th = h * k * hh * (0.82 + 0.18 * math.sin(t * 11 + ph))
            tw = w * k * 0.42
            cx = x + u * w * 0.42 * k
            sway = 0.25 * tw * math.sin(t * 7 + ph * 2)
            pts = []
            n = 10
            for j in range(n + 1):
                v = j / n
                half = tw / 2 * (1 - v) ** 0.8 * min(1, 4 * (v + 0.08))
                pts.append((cx - half + sway * v * v, by - v * th))
            for j in range(n, -1, -1):
                v = j / n
                half = tw / 2 * (1 - v) ** 0.8 * min(1, 4 * (v + 0.08))
                pts.append((cx + half + sway * v * v, by - v * th))
            lp.poly(pts, col)
    if a < 1:
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    cv.alpha_composite(lay)


def pan(p, x, y, s=1.0):
    """Pfanne auf der Arbeitsplatte, y = Oberkante Rand."""
    p.ellipse((x - 150 * s, y + 6 * s, x + 150 * s, y + 46 * s), "#11131a")
    p.rrect((x + 120 * s, y - 2 * s, x + 330 * s, y + 22 * s), 12 * s, "#2b2d36")
    p.d.chord([(x - 150 * s) * S, (y - 30 * s) * S, (x + 150 * s) * S, (y + 70 * s) * S], 0, 180,
              fill=(43, 45, 54, 255))
    p.ellipse((x - 150 * s, y - 22 * s, x + 150 * s, y + 22 * s), "#3a3d48")
    p.ellipse((x - 132 * s, y - 15 * s, x + 132 * s, y + 15 * s), "#c8902a")


def lid(p, x, y, s=1.0):
    """Deckel, y = Unterkante."""
    p.d.chord([(x - 160 * s) * S, (y - 90 * s) * S, (x + 160 * s) * S, (y + 30 * s) * S], 180, 360,
              fill=(170, 178, 192, 255))
    p.ellipse((x - 164 * s, y - 14 * s, x + 164 * s, y + 10 * s), "#8a92a2")
    p.rrect((x - 30 * s, y - 108 * s, x + 30 * s, y - 80 * s), 12 * s, "#2b2d36")
    p.line([(x - 90 * s, y - 50 * s), (x - 40 * s, y - 72 * s)], "#e6eaf2", 8 * s)


def water_glass(p, x, y, s=1.0, rot=0.0, level=0.7):
    """Glas (Mitte x,y), rot in Grad (positiv = nach links kippen)."""
    a = math.radians(rot)

    def R(dx, dy):
        return (x + dx * math.cos(a) + dy * math.sin(a), y - dx * math.sin(a) + dy * math.cos(a))
    w, h = 50 * s, 75 * s
    lv = h - 2 * h * level
    p.poly([R(-w + 4 * s, lv), R(w - 4 * s, lv), R(w * 0.8, h), R(-w * 0.8, h)], WATER)
    p.poly([R(-w, -h), R(w, -h), R(w * 0.8, h), R(-w * 0.8, h)], None)
    p.line([R(-w, -h), R(-w * 0.8, h), R(w * 0.8, h), R(w, -h)], "#d8ecff", 6 * s)


def flour_bag(p, x, y, s=1.0, rot=0.0):
    a = math.radians(rot)

    def R(dx, dy):
        return (x + dx * math.cos(a) + dy * math.sin(a), y - dx * math.sin(a) + dy * math.cos(a))
    p.poly([R(-60 * s, -90 * s), R(60 * s, -90 * s), R(66 * s, 90 * s), R(-66 * s, 90 * s)], "#efe3c8")
    p.poly([R(-60 * s, -90 * s), R(60 * s, -90 * s), R(50 * s, -110 * s), R(-50 * s, -110 * s)], "#d9c9a6")
    p.circle(*R(0, 20 * s), 32 * s, "#c9a24a")


def station(cv, p, name, cx, t, s=0.95, fire=1.0, result=None, part="front"):
    px, pxp = cx + 80, cx - 62
    feet = TOP + 100 * s
    hand = (pxp + 20, TOP - 250)
    charred = 1.0 if result == "bad" else 0.0
    if part == "back":
        person(p, px, feet, name, t=t, s=s, reach=hand, charred=charred * 0.8, thumbs=(result == "ok"))
        return
    pan(p, pxp, TOP - 18, 0.6)
    if name == "Lea":
        if result == "ok":
            lid(p, pxp, TOP - 22, 0.6)
            for i in range(3):
                u = (t * 0.5 + i / 3) % 1
                p.circle(pxp + 10 * math.sin(t * 3 + i), TOP - 70 - u * 140, 10 + 18 * u, mix("#8a8f9c", "#1e2236", u))
        else:
            flames(cv, pxp, TOP - 22, 190, 200 * fire, t + 1)
            lid(p, hand[0] + 20, hand[1] + 40, 0.55)
    elif name == "Tim":
        flames(cv, pxp, TOP - 22, 190, (360 if result == "bad" else 200) * fire, t + 2)
        water_glass(p, hand[0] + 10, hand[1], 1.0, 20)
    else:
        flames(cv, pxp, TOP - 22, 190, (300 if result == "bad" else 200) * fire, t + 3)
        flour_bag(p, hand[0] + 10, hand[1] - 10, 0.75, 20)


def stations(t, show=None, tags=1.0, results=None):
    show = show or {n: 1.0 for n in COLX}
    results = results or {}
    cv = canvas(BG)
    p = Pen(cv)
    kitchen(p)
    for n, x in COLX.items():
        if show.get(n, 0) > 0.02:
            station(cv, p, n, x, t, result=results.get(n), part="back")
    counter(p)
    for n, x in COLX.items():
        k = show.get(n, 0)
        if k <= 0.02:
            continue
        station(cv, p, n, x, t, result=results.get(n), fire=min(1, k))
        if tags > 0:
            tag(cv, n, x, 1560, k * tags, k * tags)
        r = results.get(n)
        if r == "bad":
            cross(p, x + 120, 960, 44)
        elif r == "ok":
            check(p, x + 120, 960, 44)
    return cv, p


# ------------------------------------------------------------ Szenen
def burning_pan(t, grow=(0.0, 0.5), burst=0.6):
    cv = canvas(BG)
    p = Pen(cv)
    kitchen(p)
    counter(p)
    knob(p, 180, 1500, 1.0, 1.4)
    g = ease_out(prog(t, *grow))
    b = math.sin(math.pi * prog(t, burst, burst + 0.9)) if t > burst else 0
    pan(p, 520, TOP - 30, 1.7)
    flames(cv, 520, TOP - 40, 420 + 120 * b, 260 + 420 * g + 300 * b, t)
    return cv, p, b


def s1_hook(t):
    cv, p, b = burning_pan(t)
    if t > 1.4:
        pill(cv, "Wer löscht richtig?", 540, 1620, GOLD, scale=ease_out_back(prog(t, 1.4, 1.75)), size=62)
    return punch(cv, t, 0.5, 1.12, 6 + 12 * b)


def s2_wahl(t):
    show = {"Tim": ease_out_back(prog(t, 0.3, 0.7)), "Lea": ease_out_back(prog(t, 1.8, 2.2)),
            "Max": ease_out_back(prog(t, 3.7, 4.1))}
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


def closeup(name, t, charred=0.0, skel=False, reach=None, thumbs=False):
    cv = canvas(BG)
    p = Pen(cv)
    kitchen(p)
    s = 1.45
    person(p, 760, TOP + 100 * s, name, t=t, s=s, charred=charred, skel=skel, reach=reach, thumbs=thumbs)
    counter(p)
    pan(p, 330, TOP - 26, 1.25)
    return cv, p


def s4_tim(t):
    tip = ease_in_out(prog(t, 0.1, 0.45))
    boom = prog(t, 0.5, 1.7)
    hot = t > 0.55
    skel = 0.55 < t < 0.85 and int(t * 22) % 2 == 0
    hand = (520, 1050)
    cv, p = closeup("Tim", t, charred=1.0 if hot else 0.0, skel=skel, reach=hand)
    if t < 0.5:
        flames(cv, 330, TOP - 40, 300, 240, t)
    if 0.3 < t < 0.6:
        for i in range(5):
            yy = lerp(1080, TOP - 50, (t * 4 + i / 5) % 1)
            p.circle(430 - (yy - 1080) * 0.25, yy, 12, WATER)
    if t >= 0.5:
        h = 1150 * math.sin(math.pi * min(1, boom * 1.15)) ** 0.6 if boom < 0.87 else lerp(260, 200, prog(t, 1.5, 2.5))
        flames(cv, 380, TOP - 40, 380 + 300 * math.sin(math.pi * min(boom, 1)), max(h, 200), t)
        for dx, dy, r in FAT:
            u = prog(t, 0.5, 1.4)
            if 0 < u < 1:
                x = 380 + dx * 480 * u
                y = TOP - 100 - dy * 700 * math.sin(u * math.pi * 0.8) + 300 * u * u
                p.circle(x, y, r * (1 - 0.5 * u), GOLD if dx > 0 else ORANGE)
        if t < 1.5:
            place(cv, text_sprite("*WUSCH!*", 150, hl=ORANGE), 540, 760, ease_out_back(prog(t, 0.5, 0.8)))
    water_glass(p, hand[0] + 20, hand[1] - 20, 1.2, lerp(0, 110, tip), level=lerp(0.7, 0.1, prog(t, 0.3, 0.55)))
    tag(cv, "Tim", 540, 1530, 1.0, 0)
    do_stamp(cv, t, 1.6, 540, 900)
    if t > 2.3:
        pill(cv, "Fett-Explosion!", 540, 1700, ORANGE, scale=ease_out_back(prog(t, 2.3, 2.65)), size=50)
    sh = 18 * (1 - prog(t, 0.5, 1.4)) if t > 0.5 else 0
    return punch(cv, t, shake=sh)


def s5_max(t):
    pour = ease_in_out(prog(t, 0.1, 0.4))
    ign = prog(t, 0.9, 1.7)
    hand = (520, 1020)
    cv, p = closeup("Max", t, charred=0.8 if t > 1.0 else 0.0, reach=hand)
    fire_h = 240 if t < 0.9 else 240 + 520 * math.sin(math.pi * ign)
    flames(cv, 330, TOP - 40, 300 + 300 * math.sin(math.pi * ign) if t > 0.9 else 300, fire_h, t)
    lay, lp = layer()
    for i, (u, v, r) in enumerate(FLOUR):
        f = prog(t, 0.25 + v * 0.5, 0.9 + v * 0.5)
        if f <= 0 or (t > 1.0 and i % 3):
            continue
        x = lerp(470, 330 + u * 280, f)
        y = lerp(1060, TOP - 120 - v * 360 * f, f)
        lp.circle(x, y, r * (1 + 2 * f), (255, 250, 238, int(220 * (1 - 0.6 * f))))
    cv.alpha_composite(lay)
    flour_bag(p, hand[0] + 10, hand[1] - 30, 1.1, lerp(0, 120, pour))
    if 0.9 < t < 1.5:
        place(cv, text_sprite("*PUFF!*", 150, hl=ORANGE), 540, 760, ease_out_back(prog(t, 0.9, 1.2)))
    tag(cv, "Max", 540, 1530, 1.0, 0)
    do_stamp(cv, t, 1.6, 540, 900)
    sh = 14 * (1 - prog(t, 0.9, 1.6)) if t > 0.9 else 0
    return punch(cv, t, shake=sh)


def s6_lea(t):
    off = ease_in_out(prog(t, 0.1, 0.4))
    down = ease_in_out(prog(t, 0.35, 0.75))
    ly = lerp(1020, TOP - 34, down)
    hand = (lerp(520, 400, down), ly - 140)
    cv, p = closeup("Lea", t, reach=hand if t < 1.0 else None, thumbs=t > 1.0)
    out = prog(t, 0.65, 0.95)
    if out < 1:
        flames(cv, 330, min(TOP - 40, ly), 300 * (1 - 0.6 * out), 240 * (1 - out) + 10, t)
    lid(p, 330, ly, 1.3)
    if t > 1.0:
        for i in range(4):
            u = (t * 0.45 + i / 4) % 1
            p.circle(330 + 18 * math.sin(t * 2 + i * 2), TOP - 190 - u * 260, 12 + 26 * u, mix("#8a8f9c", "#1e2236", u))
    knob(p, 180, 1500, 1 - off, 1.4)
    do_stamp(cv, t, 1.3, 540, 820, "RICHTIG!", GREEN)
    if t > 2.0:
        pill(cv, "ohne Luft kein Feuer", 540, 1640, GREEN, scale=ease_out_back(prog(t, 2.0, 2.35)), fg=WHITE, size=48)
    if t > 3.1:
        pill(cv, "Deckel drauflassen!", 540, 1760, GOLD, scale=ease_out_back(prog(t, 3.1, 3.45)), size=48)
    return punch(cv, t)


def s7_decke(t):
    cv = canvas(BG)
    p = Pen(cv)
    kitchen(p)
    bx, by = 540, 1040
    pull = ease_out(prog(t, 0.6, 1.2))
    # Löschdecke (Tuch fällt heraus)
    if pull > 0:
        p.rrect((bx - 200, by + 120, bx + 200, by + 120 + 420 * pull), 18, "#e9e2d4")
        for i in range(4):
            yy = by + 140 + i * 100 * pull
            p.line([(bx - 200, yy), (bx + 200, yy)], "#cfc6b4", 6, caps=False)
    p.rrect((bx - 230, by - 200, bx + 230, by + 160), 30, "#d62828", WHITE, 8)
    place(cv, text_sprite("LÖSCHDECKE", 52, color=WHITE, stroke=0), bx, by - 60)
    for dx in (-110, 110):
        y = by + 170 + 430 * pull
        p.line([(bx + dx, by + 150), (bx + dx, y)], "#1a1a1a", 10)
        p.rrect((bx + dx - 26, y, bx + dx + 26, y + 46), 10, "#1a1a1a")
    check(p, 840, 820, 70, ease_out_back(prog(t, 1.4, 1.75)))
    pill(cv, "in die Küche hängen!", 540, 1760, GOLD, scale=ease_out_back(prog(t, 1.2, 1.55)), size=52)
    return punch(cv, t)


def s8_ende(t):
    cv, p, b = burning_pan(t, grow=(0.0, 0.3), burst=0.3)
    pill(cv, "Für wen hättest du dich entschieden?", 540, 1620, GOLD, scale=ease_out_back(prog(t, 0.4, 0.75)),
         size=46)
    return punch(cv, t, shake=6 + 10 * b)


SCENES = [
    (3.0, s1_hook, [(0.0, "Feuer in der Pfanne! Drei Leute – wer löscht richtig?")]),
    (5.0, s2_wahl, [(0.1, "Tim kippt ein Glas Wasser drauf. Lea macht den Herd aus und legt den Deckel drauf. Und Max streut Mehl drüber.")]),
    (3.2, s3_countdown, [(0.1, "Was glaubst du? Schreib's in die Kommentare! Drei, zwei, eins …")]),
    (4.2, s4_tim, [(0.1, "Tim: falsch! Das Wasser verdampft schlagartig und schleudert brennendes Fett nach oben – eine riesige Stichflamme!")]),
    (3.4, s5_max, [(0.1, "Max: auch falsch! Mehl kann selbst Feuer fangen und die Flammen noch anfachen.")]),
    (4.4, s6_lea, [(0.1, "Lea: richtig! Ohne Luft geht das Feuer aus. Herd aus, Deckel drauf – und drauflassen, bis alles abgekühlt ist.")]),
    (2.8, s7_decke, [(0.1, "Noch besser: Häng dir eine Löschdecke in die Küche.")]),
    (2.6, s8_ende, [(0.1, "Speicher dir das! Und folge für mehr.")]),
]


def _sfx():
    starts = [sum(d for d, _, _ in SCENES[:i]) for i in range(len(SCENES))]
    out = [(s, "whoosh", 0.3) for s in starts[1:]]
    out += [(starts[0] + 0.5, "flame", 0.7),
            (starts[1] + 0.3, "pop", 0.4), (starts[1] + 1.8, "pop", 0.4), (starts[1] + 3.7, "pop", 0.4),
            (starts[3] + 0.5, "flame", 0.9), (starts[3] + 1.6, "stamp", 0.7),
            (starts[4] + 0.9, "flame", 0.7), (starts[4] + 1.6, "stamp", 0.7),
            (starts[5] + 1.3, "ding", 0.6),
            (starts[6] + 1.4, "pop", 0.4),
            (starts[7] + 0.3, "flame", 0.5)]
    return out


VIDEO = Video(SCENES, sfx=_sfx())
VIDEO.overlay = countdown_overlay(word_captions(VIDEO, y=520))

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=1.0)
