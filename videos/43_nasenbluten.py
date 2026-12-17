"""Reihe „Wer macht's richtig?“ – Folge 6: Nasenbluten – wer stoppt es richtig?  (9:16, ~38 s)

Rendern:   python3 videos/43_nasenbluten.py
Vorschau:  python3 videos/43_nasenbluten.py --stills
"""
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from PIL import Image  # noqa: E402

from ev import tts  # noqa: E402
from ev.engine import (S, Pen, Video, canvas, cli, ease_in_out, ease_out,  # noqa: E402
                       ease_out_back, glow, lerp, mix, place, prog, rgba, text_sprite)
from ev.shorts import word_captions  # noqa: E402

tts.TEMPO = 1.12
tts.VOICE_SETTINGS = {"stability": 0.3, "similarity_boost": 0.8, "style": 0.5, "use_speaker_boost": True}

BG = ((0, "#1d1424"), (0.55, "#2a1a30"), (1, "#35203a"))
RED = "#ff3b3b"
BLOOD = "#d81e3a"
GREEN = "#2ecc71"
GOLD = "#FFD23F"
ORANGE = "#ff8a3d"
WHITE = "#ffffff"
INK = "#14213d"
SKIN = "#f6c9a8"
SICK = "#b9d98a"
TABLE = "#6a4a32"

PEOPLE = {"Tim": ("#4fa3ff", "A"), "Lea": ("#ff6bd6", "B"), "Max": ("#ff9f3d", "C")}
HAIR = {"Tim": "#3b2a1e", "Lea": "#7a3b8a", "Max": "#a8642a"}
STATE = {"Tim": "Kopf nach vorne", "Lea": "Kopf in den Nacken", "Max": "flach hinlegen"}
# Weg des Blutes (Röntgenblick): Nasenloch → Rachen → Speiseröhre → Magen
PATH = [(112, -405), (60, -402), (20, -372), (0, -336), (0, -200), (6, -150)]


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


def path_part(pts, f):
    """Anfang einer Linie bis zum Anteil f (0..1)."""
    lens = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    goal = sum(lens) * max(0.0, min(1.0, f))
    out = [pts[0]]
    for (a, b), L in zip(zip(pts, pts[1:]), lens):
        if goal <= L:
            u = goal / L if L else 0
            out.append((lerp(a[0], b[0], u), lerp(a[1], b[1], u)))
            return out
        goal -= L
        out.append(b)
    return out


NECK = (0, -335)


def hrot(x, y, head):
    """Kopfpunkt um den Hals drehen (head in Grad, + = nach hinten)."""
    if not head or y > NECK[1]:
        return x, y
    a = math.radians(head)
    dx, dy = x - NECK[0], y - NECK[1]
    return NECK[0] + dx * math.cos(a) + dy * math.sin(a), NECK[1] - dx * math.sin(a) + dy * math.cos(a)


def world(hx, hy, lx, ly, tilt, s, flip, head=0.0):
    lx, ly = hrot(lx, ly, head)
    if flip:
        lx = -lx
    a = math.radians(tilt)
    return hx + (lx * math.cos(a) + ly * math.sin(a)) * s, hy + (-lx * math.sin(a) + ly * math.cos(a)) * s


def bust(cv, hx, hy, name, tilt=0.0, s=1.0, flip=False, xray=None, pinch=False, sick=0.0, cloth=False, head=0.0):
    """Oberkörper im Profil (schaut nach rechts), (hx, hy) = Hüfte.
    tilt = ganzer Körper, head = nur Kopf (Grad, + = nach hinten)."""
    R = 600
    img = Image.new("RGBA", (int(2 * R * s * S), int(2 * R * s * S)), (0, 0, 0, 0))
    ip = Pen(img)

    def L(x, y):
        x, y = hrot(x, y, head)
        return (R + x) * s, (R + y) * s

    def box(x0, y0, x1, y1):
        return (*L(x0, y0), *L(x1, y1))
    col = PEOPLE[name][0]
    skin = mix(SKIN, SICK, sick)
    ip.rrect(box(-80, -300, 80, 0), 50 * s, col)
    ip.rrect(box(-28, -330, 28, -285), 12 * s, skin)
    ip.circle(*L(0, -340), 28 * s, skin)
    ip.circle(*L(10, -440), 105 * s, skin)
    ip.poly([L(102, -462), L(152, -402), L(104, -392)], skin)
    ip.circle(*L(-12, -440), 18 * s, mix(skin, "#000000", 0.12))
    hair = [L(10 + 112 * math.cos(math.radians(d)), -441 + 112 * math.sin(math.radians(d))) for d in range(165, 346, 10)]
    ip.poly(hair, HAIR[name])
    if xray is not None:
        ip.line([L(*p) for p in PATH], "#7a2a3a", 22 * s)
        ip.circle(*L(10, -120), 46 * s, "#7a2a3a")
        part = path_part(PATH, xray / 0.8)
        if len(part) > 1:
            ip.line([L(*p) for p in part], BLOOD, 14 * s)
        lvl = prog(xray, 0.8, 1.0)
        if lvl > 0:
            ip.circle(*L(10, -120), 40 * s * (0.4 + 0.6 * lvl), BLOOD)
    ip.circle(*L(58, -462), 10 * s, INK)
    if sick > 0.5:
        ip.line([L(68, -372), L(80, -382), L(92, -370), L(104, -380)], INK, 5 * s)
    else:
        ip.line([L(72, -375), L(98, -378)], INK, 5 * s)
    if pinch:
        ip.line([(R * s + 20 * s, R * s - 270 * s), (R * s + 110 * s, R * s - 330 * s), L(128, -410)], col, 30 * s)
        ip.circle(*L(130, -415), 24 * s, SKIN)
        ip.rrect(box(118, -448, 148, -398), 12 * s, SKIN)
    if cloth:
        ip.rrect(box(-70, -350, 0, -262), 14 * s, "#5ec8ff")
        for k in range(3):
            ip.line([L(-58, -330 + k * 26), L(-12, -330 + k * 26)], WHITE, 4 * s)
    if flip:
        img = img.transpose(Image.FLIP_LEFT_RIGHT)
    if tilt:
        img = img.rotate(tilt, resample=Image.BICUBIC)
    place(cv, img, hx, hy)
    return world(hx, hy, 140, -398, tilt, s, flip, head)


def drops(p, x, y, t, s=1.0, stop=None, fall=300):
    for k in range(4):
        u = (t * 1.2 + k / 4) % 1.0
        if stop is not None and t - u / 1.2 > stop:
            continue
        yy = y + u * u * fall * s
        r = 11 * s
        p.circle(x, yy, r, BLOOD)
        p.poly([(x - r * 0.8, yy - r * 0.4), (x + r * 0.8, yy - r * 0.4), (x, yy - r * 2.2)], BLOOD)


def table(p, y=1700):
    p.rrect((-20, y, 1100, 1960), 0, TABLE)
    p.rrect((-20, y, 1100, y + 26), 0, "#8a6444")


def tag(cv, name, x, y, k=1.0, state=1.0, size=40):
    col, letter = PEOPLE[name]
    pill(cv, f"{letter}  {name}", x, y, col, scale=k, size=size, fg=WHITE)
    if state > 0.02:
        pill(cv, STATE[name], x, y + 62, WHITE, scale=state, size=28)


def couch(p, x0, x1, y):
    p.rrect((x0, y - 40, x1, y + 90), 40, "#5a3e7a")
    p.rrect((x0 - 30, y - 120, x0 + 60, y + 90), 30, "#4a3266")


# ------------------------------------------------------------ Szenen
def single(t, tilt=0.0, sick=0.0, pinch=False, cloth=False, drip=True, stop=None, head=0.0):
    cv = canvas(BG)
    p = Pen(cv)
    nx, ny = bust(cv, 440, 1740, "Tim", tilt, 1.5, pinch=pinch, sick=sick, cloth=cloth, head=head)
    table(p)
    if drip:
        drops(p, nx - 6, ny + 10, t, 1.3, stop=stop, fall=(1700 - ny) / 1.3)
    return cv, p


def s1_hook(t):
    cv, p = single(t)
    place(cv, text_sprite("*TROPF!*", 130, hl=RED), 760, 820, ease_out_back(prog(t, 0.3, 0.6)))
    if t > 1.5:
        pill(cv, "Wer stoppt es richtig?", 540, 1800, GOLD, scale=ease_out_back(prog(t, 1.5, 1.85)), size=58)
    return punch(cv, t, 0.5, 1.12, 8 * (1 - prog(t, 0.0, 1.0)))


COLX = {"Tim": 190, "Lea": 540, "Max": 890}


def overview(t, show=None, results=None):
    show = show or {n: 1.0 for n in COLX}
    results = results or {}
    cv = canvas(BG)
    p = Pen(cv)
    s = 0.7
    for n, x in COLX.items():
        k = show.get(n, 0)
        if k <= 0.02:
            continue
        if n == "Tim":
            nx, ny = bust(cv, x - 40, 1500, n, -8, s * k, pinch=True, head=-14)
        elif n == "Lea":
            nx, ny = bust(cv, x - 50, 1500, n, 0, s * k, head=42)
        else:
            couch(p, 650, 1080, 1440)
            p.rrect((680, 1366, 760, 1404), 14, "#2a2f45")
            nx, ny = bust(cv, 750, 1385, n, -90, 0.58 * k, flip=True)
    table(p, 1500)
    for n, x in COLX.items():
        k = show.get(n, 0)
        if k > 0.02:
            tag(cv, n, x, 1600, k, k, size=36)
            r = results.get(n)
            if r == "bad":
                p.circle(x + 120, 1000, 40, RED)
            elif r == "ok":
                check(p, x + 120, 1000, 40)
    return cv, p


def s2_wahl(t):
    show = {"Tim": ease_out_back(prog(t, 0.3, 0.7)), "Lea": ease_out_back(prog(t, 2.0, 2.4)),
            "Max": ease_out_back(prog(t, 3.4, 3.8))}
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


def s4_lea(t):
    cv = canvas(BG)
    p = Pen(cv)
    fill = prog(t, 0.2, 1.8)
    sick = ease_in_out(prog(t, 2.0, 2.6))
    bust(cv, 420, 1740, "Lea", 0, 1.5, xray=fill, sick=sick, head=42)
    table(p)
    pill(cv, "Röntgenblick", 860, 1150, WHITE, scale=ease_out_back(prog(t, 0.1, 0.4)), size=36)
    do_stamp(cv, t, 1.5, 540, 860)
    if t > 2.3:
        pill(cv, "Blut im Magen = übel", 540, 1800, SICK, scale=ease_out_back(prog(t, 2.3, 2.65)), size=50)
    tag(cv, "Lea", 900, 1640, 1.0, 0)
    return punch(cv, t)


def s5_max(t):
    cv = canvas(BG)
    p = Pen(cv)
    couch(p, 40, 1060, 1360)
    p.rrect((90, 1252, 400, 1312), 24, "#2a2f45")
    fill = prog(t, 0.2, 1.6)
    bust(cv, 390, 1290, "Max", -90, 1.05, flip=True, xray=fill, sick=ease_in_out(prog(t, 1.8, 2.3)))
    do_stamp(cv, t, 1.4, 540, 860)
    tag(cv, "Max", 540, 1560, 1.0, 0)
    if t > 2.0:
        pill(cv, "läuft auch in den Hals", 540, 1700, SICK, scale=ease_out_back(prog(t, 2.0, 2.35)), size=50)
    return punch(cv, t)


def clock(p, x, y, r, t):
    p.circle(x, y, r, WHITE, INK, 6)
    a = -math.pi / 2 + t * 4
    p.line([(x, y), (x + r * 0.7 * math.cos(a), y + r * 0.7 * math.sin(a))], INK, 7)
    p.line([(x, y), (x, y - r * 0.5)], INK, 7)


def s6_tim(t):
    cv = canvas(BG)
    p = Pen(cv)
    nx, ny = bust(cv, 440, 1740, "Tim", -8, 1.5, pinch=True, head=-14)
    table(p)
    drops(p, nx - 10, ny + 20, t, 1.0, stop=0.7, fall=(1700 - ny))
    do_stamp(cv, t, 1.2, 540, 860, "RICHTIG!", GREEN)
    if t > 1.9:
        k = ease_out_back(prog(t, 1.9, 2.25))
        clock(p, 300, 1820, 50 * k, t)
        pill(cv, "10 Minuten zudrücken", 620, 1820, GREEN, scale=k, fg=WHITE, size=46)
    tag(cv, "Tim", 900, 1640, 1.0, 0)
    return punch(cv, t)


def s7_tipp(t):
    cv = canvas(BG)
    p = Pen(cv)
    bust(cv, 440, 1740, "Tim", -8, 1.5, pinch=True, cloth=t > 0.3, head=-14)
    table(p)
    pill(cv, "kalter Lappen in den Nacken", 540, 1780, "#5ec8ff", scale=ease_out_back(prog(t, 0.4, 0.75)), size=44)
    if t > 2.1:
        k = ease_out_back(prog(t, 2.1, 2.45))
        pill(cv, "nach 20 Minuten noch Blut: Arzt!", 540, 1880, RED, scale=k, fg=WHITE, size=40)
    return punch(cv, t)


def s8_ende(t):
    cv, p = single(t)
    pill(cv, "Für wen hättest du dich entschieden?", 540, 1800, GOLD, scale=ease_out_back(prog(t, 0.4, 0.75)),
         size=46)
    return punch(cv, t, shake=8 * (1 - prog(t, 0.0, 1.0)))


SCENES = [
    (3.0, s1_hook, [(0.0, "Nasenbluten! Drei Leute – wer stoppt es richtig?")]),
    (5.0, s2_wahl, [(0.1, "Tim beugt den Kopf nach vorne und drückt die Nase zu. Lea legt den Kopf in den Nacken. Und Max legt sich flach hin.")]),
    (3.2, s3_countdown, [(0.1, "Was glaubst du? Schreib's in die Kommentare! Drei, zwei, eins …")]),
    (4.2, s4_lea, [(0.1, "Lea: falsch! Das Blut läuft in den Rachen. Man schluckt es runter – und davon wird einem schnell übel.")]),
    (3.0, s5_max, [(0.1, "Max: auch falsch! Im Liegen läuft das Blut genauso in den Hals.")]),
    (4.0, s6_tim, [(0.1, "Tim: richtig! Kopf nach vorne und die weichen Nasenflügel zehn Minuten fest zusammendrücken.")]),
    (4.0, s7_tipp, [(0.1, "Noch ein Tipp: Ein kalter Lappen im Nacken kann helfen. Hört es nach zwanzig Minuten nicht auf – ab zum Arzt.")]),
    (2.6, s8_ende, [(0.1, "Speicher dir das! Und folge für mehr.")]),
]


def _sfx():
    starts = [sum(d for d, _, _ in SCENES[:i]) for i in range(len(SCENES))]
    out = [(s, "whoosh", 0.3) for s in starts[1:]]
    out += [(starts[0] + 0.3, "pop", 0.5),
            (starts[1] + 0.3, "pop", 0.4), (starts[1] + 2.0, "pop", 0.4), (starts[1] + 3.4, "pop", 0.4),
            (starts[3] + 1.5, "stamp", 0.7),
            (starts[4] + 1.4, "stamp", 0.7),
            (starts[5] + 1.2, "ding", 0.6),
            (starts[6] + 0.4, "pop", 0.4), (starts[6] + 2.1, "pop", 0.4)]
    return out


VIDEO = Video(SCENES, sfx=_sfx())
VIDEO.overlay = countdown_overlay(word_captions(VIDEO, y=520))

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=1.0)
