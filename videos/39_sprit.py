"""Reihe „Wer macht's richtig?“ – Folge 2: Rote Ampel – wer spart am meisten Sprit?  (9:16, ~38 s)

Rendern:   python3 videos/39_sprit.py
Vorschau:  python3 videos/39_sprit.py --stills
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

BG = ((0, "#0d1016"), (0.5, "#171c26"), (1, "#1e2432"))
ROAD = "#2c313c"
GRASS = "#1d3a24"
RED = "#ff3b3b"
GREEN = "#2ecc71"
GOLD = "#FFD23F"
FUEL = "#ffb02e"
WHITE = "#ffffff"
INK = "#14213d"
SKIN = "#f6c9a8"

PEOPLE = {"Tim": ("#4fa3ff", "A"), "Lea": ("#ff6bd6", "B"), "Max": ("#ff9f3d", "C")}
LANE = {"Tim": 230, "Lea": 540, "Max": 850}
STATE = {"Tim": "Leerlauf (N)", "Lea": "Gang drin", "Max": "Gas + Bremse"}
CAR_Y = 1170          # Startposition (Mitte des Autos)
STOP_Y = 850          # Haltelinie
TUBE_Y = 1850         # Unterkante Tankanzeige
K = 1.35              # Auto-Größe

rng = random.Random(39)
DASH = [i / 6 for i in range(6)]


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


# ------------------------------------------------------------ Welt
def road(p, t, speed=1.0):
    p.rrect((-20, 640, 1100, 1960), 0, GRASS)
    p.rrect((70, 640, 1010, 1960), 0, ROAD)
    for x in (385, 695):
        for u in DASH:
            y = 640 + ((u + t * 0.35 * speed) % 1.0) * 1320
            p.rrect((x - 6, y, x + 6, y + 90), 4, "#c9ced8")
    p.rrect((70, STOP_Y - 14, 1010, STOP_Y + 14), 4, WHITE)


def ampel(cv, p, t):
    x, y = 540, 730
    p.rrect((x - 160, y - 60, x + 160, y + 60), 30, "#111318")
    for i, col in enumerate(("#ff3b3b", "#5a4a1a", "#1a4a2a")):
        lx = x - 100 + i * 100
        if i == 0:
            place(cv, glow(80, RED, 0.6 + 0.3 * math.sin(t * 6)), lx, y)
        p.circle(lx, y, 40, col)


def car(p, cv, x, y, name, brake=0.0, gas=0.0, t=0.0, eco=0.0):
    img = Image.new("RGBA", (400 * S, 640 * S), (0, 0, 0, 0))
    _car(Pen(img), img, 200, 260, name, brake, gas, t, eco)
    img = img.resize((int(img.width * K), int(img.height * K)), Image.BILINEAR)
    place(cv, img, x, y + 60 * K)


def _car(p, cv, x, y, name, brake=0.0, gas=0.0, t=0.0, eco=0.0):
    col, _ = PEOPLE[name]
    w, h = 90, 150
    if eco > 0:
        place(cv, glow(200, GREEN, 0.5 * eco), x, y)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.rrect((x + sx * w - 16, y + sy * 95 - 34, x + sx * w + 16, y + sy * 95 + 34), 10, "#111318")
    p.rrect((x - w, y - h, x + w, y + h), 50, col)
    p.poly([(x - 70, y - 70), (x + 70, y - 70), (x + 58, y - 118), (x - 58, y - 118)], "#22303f")
    p.poly([(x - 66, y + 86), (x + 66, y + 86), (x + 56, y + 120), (x - 56, y + 120)], "#22303f")
    p.rrect((x - 72, y - 62, x + 72, y + 80), 30, mix(col, WHITE, 0.25))
    p.circle(x - 30, y - 20, 30, mix(col, "#000000", 0.35))
    p.rrect((x - 80, y - h + 2, x - 40, y - h + 22), 8, "#fff4c0")
    p.rrect((x + 40, y - h + 2, x + 80, y - h + 22), 8, "#fff4c0")
    bc = mix("#7a1a1a", "#ff2a2a", brake)
    if brake > 0.3:
        place(cv, glow(60, RED, 0.8 * brake), x - 60, y + h - 10)
        place(cv, glow(60, RED, 0.8 * brake), x + 60, y + h - 10)
    p.rrect((x - 80, y + h - 22, x - 40, y + h - 2), 8, bc)
    p.rrect((x + 40, y + h - 22, x + 80, y + h - 2), 8, bc)
    if gas > 0:
        for i in range(5):
            u = (t * 2.2 + i / 5) % 1.0
            p.circle(x + 50 + 10 * math.sin(i), y + h + 20 + u * 160, (16 + 40 * u) * gas,
                     mix("#9aa0aa", "#2c313c", u))


def tube(cv, p, x, level, name, k=1.0, zero=False):
    if k <= 0.02:
        return
    col, _ = PEOPLE[name]
    h = 230
    p.rrect((x - 50, TUBE_Y - h, x + 50, TUBE_Y), 24, "#0f1218", col, 6)
    if level > 0.01:
        p.rrect((x - 40, TUBE_Y - 10 - (h - 20) * min(1, level), x + 40, TUBE_Y - 10), 18, FUEL)
    # Tropfen-Symbol
    dx, dy = x - 90, TUBE_Y - h + 30
    p.circle(dx, dy + 10, 18, FUEL)
    p.poly([(dx - 16, dy + 4), (dx + 16, dy + 4), (dx, dy - 26)], FUEL)
    if zero:
        place(cv, text_sprite("0,0", 64, color=GREEN), x, TUBE_Y - h / 2)


def drops(p, x, y, t, rate):
    for i in range(int(6 * rate) + 1):
        u = (t * (1.2 + rate) + i / (6 * rate + 1)) % 1.0
        dy = y + u * 120
        p.circle(x, dy, 10, FUEL)
        p.poly([(x - 9, dy - 3), (x + 9, dy - 3), (x, dy - 20)], FUEL)


def tag(cv, name, x, y, k=1.0, state=1.0):
    col, letter = PEOPLE[name]
    pill(cv, f"{letter}  {name}", x, y, col, scale=k, size=42, fg=WHITE)
    if state > 0.02:
        pill(cv, STATE[name], x, y + 66, WHITE, scale=state, size=32)


def scene(t, pos=None, brake=None, gas=None, levels=None, zero=False, eco=0.0, tags=1.0, states=1.0, speed=1.0):
    pos = pos or {}
    brake = brake or {}
    gas = gas or {}
    levels = levels or {}
    cv = canvas(BG)
    p = Pen(cv)
    road(p, t, speed)
    ampel(cv, p, t)
    for n, x in LANE.items():
        y = pos.get(n, CAR_Y)
        car(p, cv, x, y, n, brake.get(n, 0), gas.get(n, 0), t, eco if n == "Lea" else 0)
        if tags > 0:
            tag(cv, n, x, y + 255, tags, states)
        tube(cv, p, x, levels.get(n, 0), n, 1.0 if levels else 0.0, zero and n == "Lea")
    return cv, p


# ------------------------------------------------------------ Szenen
def s1_hook(t):
    cv, p = scene(t, pos={n: CAR_Y + 80 * math.sin(t * 2 + i) * 0.2 for i, n in enumerate(LANE)}, tags=0,
                  gas={n: 0.5 for n in LANE}, speed=2.0)
    if t > 1.5:
        place(cv, text_sprite("*Wer spart am meisten?*", 80, hl=GOLD), 540, 1560, ease_out_back(prog(t, 1.5, 1.85)))
    return punch(cv, t, 0.6, 1.2, 10 * (1 - prog(t, 0.1, 0.7)))


def s2_wahl(t):
    cv = canvas(BG)
    p = Pen(cv)
    road(p, t, 1.0)
    ampel(cv, p, t)
    times = {"Tim": (0.5, 0.85), "Lea": (2.0, 2.35), "Max": (3.6, 3.95)}
    for n, x in LANE.items():
        k = ease_out_back(prog(t, *times[n]))
        g = 0.8 if (n == "Max" and t > 3.6) else 0.0
        car(p, cv, x, CAR_Y, n, 0, g, t)
        if k > 0.02:
            tag(cv, n, x, CAR_Y + 255, k, ease_out_back(prog(t, times[n][0] + 0.3, times[n][1] + 0.3)))
    return punch(cv, t)


def s3_countdown(t):
    cv, p = scene(t, speed=0.6)
    if t < 1.9:
        place(cv, text_sprite("?", 240, color=GOLD), 540, 1640, ease_out_back(prog(t, 0.0, 0.35)))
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
                place(cv, glow(160, GOLD, 0.4), 540, 1640)
                place(cv, text_sprite(str(3 - k), 260, color=GOLD), 540, 1640, lerp(1.5, 1.0, ease_out(u)))
    return overlay


END = STOP_Y + 150 * K + 30     # Endposition vor der Haltelinie


def s4_max(t):
    a = prog(t, 0.2, 1.3)
    b = prog(t, 1.3, 1.9)
    y = lerp(CAR_Y, CAR_Y - 90, ease_in_out(a)) if b <= 0 else lerp(CAR_Y - 90, END, ease_out(b))
    lvl = 0.75 * prog(t, 0.2, 1.3) + 0.2 * prog(t, 1.3, 1.9)
    cv, p = scene(t, pos={"Max": y}, brake={"Max": 1.0 if 1.3 < t < 2.6 else 0}, gas={"Max": 1.0 if t < 1.3 else 0},
                  levels={"Max": lvl}, states=0)
    if t < 1.9:
        drops(p, LANE["Max"], TUBE_Y - 380, t, 1.0)
    if 1.3 < t < 2.2:
        for dx in (-60, 60):
            p.line([(LANE["Max"] + dx, y + 160 * K), (LANE["Max"] + dx, y + 160 * K + 120 * b)], "#111318", 14)
    do_stamp(cv, t, 1.9, 540, 1400)
    return punch(cv, t, 0.3, 1.06, 10 * (1 - prog(t, 1.3, 1.9)) if 1.3 < t < 1.9 else 0)


def s5_tim(t):
    y = lerp(CAR_Y, END, ease_out(prog(t, 0.2, 2.6)))
    lvl = 0.25 * prog(t, 0.2, 2.6)
    cv, p = scene(t, pos={"Tim": y, "Max": END}, levels={"Max": 0.95, "Tim": lvl}, states=0)
    drops(p, LANE["Tim"], TUBE_Y - 380, t, 0.15)
    if t > 1.0:
        pill(cv, "Motor braucht Sprit im Leerlauf", 540, 1530, WHITE, scale=ease_out_back(prog(t, 1.0, 1.35)),
             size=38)
    do_stamp(cv, t, 2.0, 540, 1400)
    return punch(cv, t)


def s6_lea(t):
    y = lerp(CAR_Y, END, ease_out(prog(t, 0.2, 2.4)))
    eco = ease_out(prog(t, 0.8, 1.4))
    cv, p = scene(t, pos={"Lea": y, "Tim": END, "Max": END}, levels={"Max": 0.95, "Tim": 0.25, "Lea": 0.0},
                  zero=t > 0.8, eco=eco, states=0)
    do_stamp(cv, t, 1.6, 540, 1400, "RICHTIG!", GREEN)
    if t > 2.2:
        pill(cv, "Spritzufuhr aus = 0 Verbrauch", 540, 1530, GREEN, scale=ease_out_back(prog(t, 2.2, 2.55)),
             fg=WHITE, size=40)
    return punch(cv, t)


def s7_tipp(t):
    cv = canvas(BG)
    p = Pen(cv)
    road(p, t, 0.5)
    ampel(cv, p, t)
    y = lerp(1500, 1250, ease_out(prog(t, 0.0, 2.6)))
    car(p, cv, 540, y, "Lea", 0, 0, t, eco=0.7)
    for i, (txt, yy) in enumerate((("früh vom Gas", 1530), ("im Gang ausrollen", 1640))):
        pill(cv, txt, 540, yy + 100, GOLD, scale=ease_out_back(prog(t, 0.3 + i * 0.7, 0.65 + i * 0.7)), size=54)
    check(p, 880, 1100, 70, ease_out_back(prog(t, 1.9, 2.25)))
    return punch(cv, t)


def s8_ende(t):
    cv, p = scene(t, pos={n: CAR_Y + 80 * math.sin(t * 2 + i) * 0.2 for i, n in enumerate(LANE)}, tags=0,
                  gas={n: 0.5 for n in LANE}, speed=2.0)
    pill(cv, "Für wen hättest du dich entschieden?", 540, 1560, GOLD, scale=ease_out_back(prog(t, 0.2, 0.55)),
         size=46)
    return punch(cv, t)


SCENES = [
    (3.2, s1_hook, [(0.0, "Rote Ampel in 300 Metern. Drei Fahrer – wer spart am meisten Sprit?")]),
    (5.0, s2_wahl, [(0.1, "Tim kuppelt aus und rollt im Leerlauf. Lea lässt den Gang drin und geht vom Gas. Und Max gibt Gas bis kurz vor die Ampel – und bremst.")]),
    (3.2, s3_countdown, [(0.1, "Was glaubst du? Schreib's in die Kommentare! Drei, zwei, eins …")]),
    (3.2, s4_max, [(0.1, "Max: falsch! Erst Gas, dann bremsen – so verbrennst du am meisten.")]),
    (3.6, s5_tim, [(0.1, "Tim: auch falsch! Im Leerlauf braucht der Motor Sprit, nur damit er nicht ausgeht.")]),
    (4.4, s6_lea, [(0.1, "Lea: richtig! Rollt ein modernes Auto mit eingelegtem Gang, stoppt die Spritzufuhr komplett. Null Verbrauch!")]),
    (2.8, s7_tipp, [(0.1, "Tipp: Früh vom Gas gehen und im Gang ausrollen lassen.")]),
    (2.4, s8_ende, [(0.1, "Speicher dir das! Und folge für mehr.")]),
]


def _sfx():
    starts = [sum(d for d, _, _ in SCENES[:i]) for i in range(len(SCENES))]
    out = [(s, "whoosh", 0.3) for s in starts[1:]]
    out += [(starts[0] + 1.5, "pop", 0.5),
            (starts[1] + 0.5, "pop", 0.4), (starts[1] + 2.0, "pop", 0.4), (starts[1] + 3.6, "pop", 0.4),
            (starts[3] + 1.9, "stamp", 0.7),
            (starts[4] + 2.0, "stamp", 0.7),
            (starts[5] + 1.6, "ding", 0.6),
            (starts[6] + 1.9, "ding", 0.45),
            (starts[7] + 0.2, "pop", 0.5)]
    return out


VIDEO = Video(SCENES, sfx=_sfx())
VIDEO.overlay = countdown_overlay(word_captions(VIDEO, y=520))

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=1.9)
