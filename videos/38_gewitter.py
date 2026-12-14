"""Neue Reihe „Wer macht's richtig?“ – Folge 1: Gewitter! Wer ist sicher?  (9:16, ~40 s)

Drei Figuren, drei Entscheidungen, Countdown zum Mitraten, dann Auflösung + hilfreicher Tipp.

Rendern:   python3 videos/38_gewitter.py
Vorschau:  python3 videos/38_gewitter.py --stills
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

STORM = ((0, "#07090f"), (0.45, "#141a2a"), (0.78, "#222a40"), (1, "#222a40"))
FLASH = ((0, "#5a6a9a"), (0.45, "#8a9ac8"), (0.78, "#a8b4dc"), (1, "#a8b4dc"))
GROUND = "#1e3a22"
GROUND_L = "#2a4e2e"
RED = "#ff3b3b"
GREEN = "#2ecc71"
GOLD = "#FFD23F"
ZAP = "#bff6ff"
WHITE = "#ffffff"
INK = "#14213d"
SKIN = "#f6c9a8"
CHAR = "#3a3a3e"
CAR = "#3a7bd5"

G = 1560          # Bodenlinie (Füße)
TREE_X = 170
TIM_X, LEA_X, MAX_X = 370, 470, 850
PS, CS, TS = 1.45, 1.2, 1.25
PEOPLE = {"Tim": ("#4fa3ff", "A"), "Lea": ("#ff6bd6", "B"), "Max": ("#ff9f3d", "C")}

rng = random.Random(38)
RAIN = [(rng.uniform(0, 1180), rng.uniform(0, 1), rng.uniform(0.7, 1.2)) for _ in range(70)]
SMOKE = [(rng.uniform(-1, 1), rng.uniform(0, 1)) for _ in range(5)]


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


def bolt(p, x0, y0, x1, y1, t, w=12, seed=0, col=ZAP):
    r = random.Random(int(t * 25) + seed)
    pts = [(x0, y0)]
    n = 9
    for i in range(1, n):
        f = i / n
        pts.append((lerp(x0, x1, f) + r.uniform(-45, 45), lerp(y0, y1, f) + r.uniform(-15, 15)))
    pts.append((x1, y1))
    p.line(pts, col, w * 2.2)
    p.line(pts, WHITE, w * 0.8)


# ------------------------------------------------------------ Welt
def sky(t, flash=False):
    return canvas(FLASH if flash else STORM)


def ground(p):
    p.rrect((-20, G - 60, 1100, 1960), 0, GROUND)
    for i in range(36):
        x = (i * 71) % 1100
        y = G - 40 + (i * 43) % 300
        p.line([(x, y), (x + 8, y - 22)], GROUND_L, 5)


def rain(p, t):
    for x, ph, sp in RAIN:
        y = ((t * 1.6 * sp + ph) % 1.0) * 2000 - 80
        p.line([(x, y), (x - 18, y + 46)], "#8fa6d088", 3, caps=False)


def tree(p, zap=0.0, s=TS):
    x = TREE_X
    p.rrect((x - 34 * s, G - 430 * s, x + 34 * s, G), 14 * s, "#5a3a22")
    col = mix("#1f6a3a", "#3a3a2a", zap)
    for dx, dy, r in ((-90, -470, 140), (90, -480, 140), (0, -600, 170), (-40, -380, 120), (70, -390, 120)):
        p.circle(x + dx * s, G + dy * s, r * s, col)
    if zap > 0:
        for i in range(3):
            p.circle(x + 40 * math.sin(i * 2.3), G - 760 * s - i * 50, 28 + i * 8, "#55555a")


def car_back(p, x, yg, s=CS):
    p.poly([(x - 120 * s, yg - 140 * s), (x - 70 * s, yg - 250 * s), (x + 80 * s, yg - 250 * s),
            (x + 140 * s, yg - 140 * s)], CAR)
    p.poly([(x - 100 * s, yg - 145 * s), (x - 60 * s, yg - 230 * s), (x - 5 * s, yg - 230 * s), (x - 5 * s, yg - 145 * s)],
           "#9fd0ff")
    p.poly([(x + 10 * s, yg - 145 * s), (x + 10 * s, yg - 230 * s), (x + 70 * s, yg - 230 * s),
            (x + 115 * s, yg - 145 * s)], "#9fd0ff")


def car_front(p, x, yg, glow_k=0.0, s=CS):
    p.rrect((x - 190 * s, yg - 150 * s, x + 190 * s, yg - 40 * s), 40 * s, CAR)
    for wx in (x - 110 * s, x + 110 * s):
        p.circle(wx, yg - 40 * s, 44 * s, "#1a1a22")
        p.circle(wx, yg - 40 * s, 18 * s, "#8a94a4")
    p.rrect((x + 160 * s, yg - 130 * s, x + 190 * s, yg - 100 * s), 8 * s, "#fff4c0")
    if glow_k > 0:
        outline = [(x - 190 * s, yg - 60 * s), (x - 190 * s, yg - 140 * s), (x - 120 * s, yg - 140 * s),
                   (x - 70 * s, yg - 250 * s), (x + 80 * s, yg - 250 * s), (x + 140 * s, yg - 140 * s),
                   (x + 190 * s, yg - 140 * s), (x + 190 * s, yg - 60 * s)]
        p.line(outline, mix(CAR, ZAP, glow_k), 14)
        for wx in (x - 110 * s, x + 110 * s):
            p.line([(wx, yg), (wx, yg + 40)], mix(GROUND, ZAP, glow_k), 10)


def car(p, x, yg, glow_k=0.0, driver=None, t=0.0, thumbs=False):
    car_back(p, x, yg)
    if driver:
        person(p, x - 30 * CS, yg - 10, driver, "stand", 0, False, t, thumbs=thumbs, s=0.62 * CS)
    car_front(p, x, yg, glow_k)


def person(p, x, feet, name, pose="stand", charred=0.0, skel=False, t=0.0, thumbs=False, s=1.0):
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


def label(cv, name, x, y, k=1.0):
    col, letter = PEOPLE[name]
    pill(cv, f"{letter}  {name}", x, y, col, scale=k, size=46, fg=WHITE)


TIM_Y, LEA_Y = G, G + 170
LBL = {"Tim": (TIM_X, G - 300 * PS - 80), "Lea": (LEA_X + 40, LEA_Y - 160), "Max": (MAX_X, G - 250 * CS - 70)}


def world(t, flash=False, tim=("stand", 0.0, False), lea=("lie", 0.0, False), thumbs=False, tree_zap=0.0,
          car_glow=0.0, labels=1.0):
    cv = sky(t, flash)
    p = Pen(cv)
    ground(p)
    tree(p, tree_zap)
    pose, ch, sk = tim
    person(p, TIM_X, TIM_Y, "Tim", pose, ch, sk, t, s=PS)
    car(p, MAX_X, G, car_glow, "Max", t, thumbs)
    pose, ch, sk = lea
    person(p, LEA_X, LEA_Y, "Lea", pose, ch, sk, t, s=PS)
    rain(p, t)
    if labels > 0:
        for n, (x, y) in LBL.items():
            label(cv, n, x, y, labels)
    return cv, p


# ------------------------------------------------------------ Szenen
def lineup(p, t, s=1.3):
    for name, x in (("Tim", 300), ("Lea", 520), ("Max", 740)):
        person(p, x, G + 200, name, "stand", 0, False, t, s=s)


def s1_hook(t):
    fl = (0.15 < t < 0.35) or (1.2 < t < 1.3)
    cv = sky(t, fl)
    p = Pen(cv)
    ground(p)
    tree(p)
    car(p, MAX_X + 60, G - 40)
    lineup(p, t)
    if fl:
        bolt(p, 700, 680, 900, 1150, t, 10, seed=1)
    rain(p, t)
    if t > 1.4:
        place(cv, text_sprite("*Wer ist sicher?*", 110, hl=GOLD), 540, 860, ease_out_back(prog(t, 1.4, 1.75)))
    return punch(cv, t, 0.6, 1.2, 12 * (1 - prog(t, 0.15, 0.8)))


def s2_wahl(t):
    cv = sky(t, 0.9 < t < 1.0)
    p = Pen(cv)
    ground(p)
    tree(p)
    a = ease_in_out(prog(t, 0.1, 0.9))
    c = ease_in_out(prog(t, 2.7, 3.4))
    car(p, MAX_X, G, 0, "Max" if c >= 1 else None, t)
    person(p, lerp(300, TIM_X, a), lerp(G + 200, TIM_Y, a), "Tim", "stand", 0, False, t, s=lerp(1.3, PS, a))
    b = prog(t, 1.4, 2.0)
    if b < 0.5:
        person(p, lerp(520, LEA_X, b * 2), G + 200, "Lea", "stand", 0, False, t, s=1.3)
    else:
        person(p, LEA_X, LEA_Y, "Lea", "lie", 0, False, t, s=PS)
    if c < 1:
        person(p, lerp(740, MAX_X - 30, c), lerp(G + 200, G - 120, c), "Max", "stand", 0, False, t, s=lerp(1.3, 0.75, c))
    rain(p, t)
    for n, (t0, t1) in (("Tim", (0.6, 0.95)), ("Lea", (1.9, 2.25)), ("Max", (3.3, 3.65))):
        label(cv, n, *LBL[n], ease_out_back(prog(t, t0, t1)))
    return punch(cv, t)


def s3_countdown(t):
    cv, p = world(t)
    if t < 1.9:
        place(cv, text_sprite("?", 240, color=GOLD), 680, 880, ease_out_back(prog(t, 0.0, 0.35)))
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
        i0 = idx[0]
        nums = words[i0:i0 + 3]
        for k, (s0, s1, w) in enumerate(nums):
            nxt = nums[k + 1][0] if k + 1 < len(nums) else s1 + 0.35
            if s0 - 0.05 <= now < nxt:
                u = prog(now, s0 - 0.05, s0 + 0.2)
                place(cv, glow(160, GOLD, 0.4), 680, 880)
                place(cv, text_sprite(str(3 - k), 260, color=GOLD), 680, 880, lerp(1.5, 1.0, ease_out(u)))
    return overlay


def s4_tim(t):
    hit = 0.4
    zap = hit <= t < hit + 0.5
    ch = 1.0 if t > hit + 0.5 else 0.0
    cv, p = world(t, zap and int(t * 20) % 2 == 0, tim=("stand", ch, zap), tree_zap=ch, labels=0)
    if zap:
        bolt(p, TREE_X + 30, 660, TREE_X, G - 800, t, 12, seed=2)
        bolt(p, TREE_X + 30, G - 450, TIM_X - 20, G - 330, t, 9, seed=5)
        place(cv, glow(150, ZAP, 0.9), TIM_X, G - 300)
    do_stamp(cv, t, 1.1, 640, 860)
    pill(cv, "Blitz springt über!", 540, 1860, RED, scale=ease_out_back(prog(t, 1.4, 1.75)), fg=WHITE, size=50)
    return punch(cv, t, 0.3, 1.06, 16 * (1 - prog(t, hit, hit + 0.7)) if t > hit else 0)


def s5_lea(t):
    hit = 0.4
    zap = hit <= t < hit + 1.2
    ch = 1.0 if t > hit + 1.2 else 0.0
    cv, p = world(t, hit <= t < hit + 0.4 and int(t * 20) % 2 == 0, tim=("stand", 1.0, False),
                  lea=("lie", ch, zap and t > hit + 0.6), tree_zap=1.0, labels=0)
    sx, sy = 880, LEA_Y - 10
    if hit <= t < hit + 0.4:
        bolt(p, sx + 40, 660, sx, sy, t, 12, seed=3)
    if t > hit:
        for i in range(4):
            u = prog(t, hit + i * 0.2, hit + 1.4 + i * 0.2)
            if 0 < u < 1:
                r = 40 + 560 * u
                p.d.ellipse([(sx - r) * S, (sy - r * 0.16) * S, (sx + r) * S, (sy + r * 0.16) * S],
                            outline=(191, 246, 255, int(255 * (1 - u))), width=int(9 * S))
    if zap and t > hit + 0.5:
        p.line([(LEA_X + 270, LEA_Y - 30), (LEA_X - 160, LEA_Y - 55)], ZAP, 12)
        place(cv, glow(170, ZAP, 0.6), LEA_X + 50, LEA_Y - 40)
    if t > 1.8:
        pill(cv, "Strom im Boden!", 540, 1860, RED, scale=ease_out_back(prog(t, 1.8, 2.15)), fg=WHITE, size=50)
    do_stamp(cv, t, 2.3, 640, 860)
    return punch(cv, t, 0.3, 1.06, 12 * (1 - prog(t, hit, hit + 0.8)) if t > hit else 0)


def s6_max(t):
    hit = 0.4
    g = prog(t, hit, hit + 1.4)
    glow_k = (1 - g) if t > hit else 0.0
    cv, p = world(t, hit <= t < hit + 0.4 and int(t * 20) % 2 == 0, tim=("stand", 1.0, False),
                  lea=("lie", 1.0, False), thumbs=t > 1.6, tree_zap=1.0, car_glow=glow_k, labels=0)
    if hit <= t < hit + 0.4:
        bolt(p, MAX_X + 30, 660, MAX_X + 10, G - 300, t, 12, seed=4)
    do_stamp(cv, t, 1.6, 640, 860, "RICHTIG!", GREEN)
    if t > 1.9:
        pill(cv, "Blech leitet außen herum", 540, 1860, GREEN, scale=ease_out_back(prog(t, 1.9, 2.25)), fg=WHITE,
             size=48)
    return punch(cv, t, 0.3, 1.06, 12 * (1 - prog(t, hit, hit + 0.7)) if t > hit else 0)


def s7_hocke(t):
    cv = sky(t)
    p = Pen(cv)
    ground(p)
    rain(p, t)
    person(p, 560, G + 230, "Max", "crouch", 0, False, t, s=2.2)
    for i, (txt, y) in enumerate((("in die Hocke", 800), ("Füße zusammen", 910), ("weg von Bäumen", 1020))):
        pill(cv, txt, 540, y, GOLD if i < 2 else WHITE, scale=ease_out_back(prog(t, 0.3 + i * 0.6, 0.65 + i * 0.6)),
             size=52)
    check(p, 900, 1300, 80, ease_out_back(prog(t, 2.0, 2.35)))
    return punch(cv, t)


def s8_ende(t):
    cv = sky(t)
    p = Pen(cv)
    ground(p)
    tree(p)
    car(p, MAX_X + 60, G - 40)
    lineup(p, t)
    rain(p, t)
    pill(cv, "Für wen hättest du dich entschieden?", 540, 860, GOLD, scale=ease_out_back(prog(t, 0.2, 0.55)),
         size=44)
    return punch(cv, t)


SCENES = [
    (3.0, s1_hook, [(0.0, "Gewitter! Drei Leute, drei Verstecke. Wer ist sicher?")]),
    (4.2, s2_wahl, [(0.1, "Tim stellt sich unter einen Baum. Lea legt sich flach auf den Boden. Und Max springt ins Auto.")]),
    (3.2, s3_countdown, [(0.1, "Was glaubst du? Schreib's in die Kommentare! Drei, zwei, eins …")]),
    (3.8, s4_tim, [(0.1, "Tim: falsch! Blitze schlagen gern in hohe Bäume – und springen von dort auf dich über.")]),
    (4.6, s5_lea, [(0.1, "Lea: auch falsch! Der Strom breitet sich im Boden aus. Wer lang liegt, bietet ihm einen großen Weg durch den Körper.")]),
    (3.8, s6_max, [(0.1, "Max: richtig! Das Blech leitet den Blitz außen herum in den Boden. Drinnen bist du sicher.")]),
    (3.0, s7_hocke, [(0.1, "Kein Auto da? Geh in die Hocke, Füße zusammen, weg von Bäumen.")]),
    (2.4, s8_ende, [(0.1, "Speicher dir das! Und folge für mehr.")]),
]


def _sfx():
    starts = [sum(d for d, _, _ in SCENES[:i]) for i in range(len(SCENES))]
    out = [(s, "whoosh", 0.3) for s in starts[1:]]
    out += [(starts[0] + 0.15, "thunder", 0.8),
            (starts[1] + 0.6, "pop", 0.4), (starts[1] + 1.9, "pop", 0.4), (starts[1] + 3.3, "pop", 0.4),
            (starts[3] + 0.4, "thunder", 0.7), (starts[3] + 0.45, "zap", 0.6), (starts[3] + 1.1, "stamp", 0.7),
            (starts[4] + 0.4, "thunder", 0.7), (starts[4] + 0.9, "zap", 0.6), (starts[4] + 2.3, "stamp", 0.7),
            (starts[5] + 0.4, "thunder", 0.7), (starts[5] + 1.6, "ding", 0.6),
            (starts[6] + 2.0, "ding", 0.45),
            (starts[7] + 0.2, "pop", 0.5)]
    return out


VIDEO = Video(SCENES, sfx=_sfx())
VIDEO.overlay = countdown_overlay(word_captions(VIDEO, y=520))

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=1.9)
