"""Quiz „Was machst du?“ – Folge 44: Dein Auto stürzt ins Wasser  (9:16, ~25 s, neues kurzes Quiz-Format)

Rendern:   python3 videos/44_auto_wasser.py
Vorschau:  python3 videos/44_auto_wasser.py --stills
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
                       ease_out_back, glow, layer, lerp, mix, place, prog, rgba, text_sprite)
from ev.shorts import word_captions  # noqa: E402

tts.TEMPO = 1.12
tts.VOICE_SETTINGS = {"stability": 0.3, "similarity_boost": 0.8, "style": 0.5, "use_speaker_boost": True}

SKY = ((0, "#0b1022"), (0.5, "#16223e"), (1, "#1d3050"))
RED = "#ff3b3b"
GREEN = "#2ecc71"
GOLD = "#FFD23F"
ORANGE = "#ff8a3d"
WHITE = "#ffffff"
INK = "#14213d"
SKIN = "#f6c9a8"
WATER = "#1f6fa8"
CARC = "#e04a3a"
SURF = 1000                 # Wasseroberfläche
LETTERS = {"A": "#4fa3ff", "B": "#ff6bd6", "C": "#ff9f3d"}
ANSW = {"A": "Warten, bis es voll ist", "B": "Notruf wählen", "C": "Sofort Fenster auf"}
BTN_Y = {"A": 1190, "B": 1335, "C": 1480}

rng = random.Random(44)
SPLASH = [(rng.uniform(-1, 1), rng.uniform(0.4, 1), rng.uniform(10, 22)) for _ in range(26)]
BUBBLES = [(rng.uniform(-1, 1), rng.uniform(0, 1), rng.uniform(5, 12)) for _ in range(14)]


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
def water(cv, t, y=SURF):
    lay, lp = layer()
    pts = [(x, y + 10 * math.sin(x / 70 + t * 3)) for x in range(-20, 1120, 30)]
    lp.poly(pts + [(1100, 1960), (-20, 1960)], (31, 111, 168, 215))
    lp.line(pts, (160, 215, 255, 255), 8)
    cv.alpha_composite(lay)


def car(cv, x, y, tilt=0.0, fill=0.0, driver=True, s=1.3):
    """Auto von der Seite (fährt nach rechts). fill = Wasser im Innenraum 0..1."""
    W, H = 640, 400
    img = Image.new("RGBA", (int(W * s * S), int(H * s * S)), (0, 0, 0, 0))
    ip = Pen(img)

    def P(px, py):
        return (W / 2 + px) * s, (H / 2 + py) * s

    def B(x0, y0, x1, y1):
        return (*P(x0, y0), *P(x1, y1))
    ip.poly([P(-150, -60), P(-110, -150), P(120, -150), P(190, -60)], CARC)
    win = [P(-128, -66), P(-98, -136), P(20, -136), P(20, -66)]
    win2 = [P(34, -66), P(34, -136), P(112, -136), P(166, -66)]
    ip.poly(win, "#9fd8ff")
    ip.poly(win2, "#9fd8ff")
    if driver:
        ip.circle(*P(-40, -98), 30 * s, SKIN)
        ip.d.chord([v * S for v in B(-72, -132, -8, -80)], 180, 360, fill=rgba("#3b2a1e"))
        ip.circle(*P(-24, -100), 4 * s, INK)
    if fill > 0:
        wy = lerp(-66, -136, fill)
        ip.poly([P(-128, -66), P(-128 + 30 * prog(wy, -66, -136), wy), P(166 - 54 * prog(wy, -66, -136), wy),
                 P(166, -66)], "#3a8fd0cc")
    ip.rrect(B(-260, -70, 260, 70), 40 * s, CARC)
    ip.rrect(B(-262, 0, -220, 24), 8 * s, "#ffe9a8")
    ip.rrect(B(230, 0, 262, 24), 8 * s, "#ff5a5a")
    ip.line([P(-10, -60), P(-10, 60)], "#b83a2e", 5 * s)
    ip.rrect(B(-60, -20, -30, -10), 4 * s, "#b83a2e")
    for wx in (-160, 160):
        ip.circle(*P(wx, 70), 56 * s, "#1a1a20")
        ip.circle(*P(wx, 70), 24 * s, "#9aa0ad")
    img = img.transpose(Image.FLIP_LEFT_RIGHT)  # fährt nach rechts → Front rechts
    if tilt:
        img = img.rotate(tilt, resample=Image.BICUBIC)
    place(cv, img, x, y)


def timer(cv, p, sec, x=920, y=790, r=82):
    frac = max(0.0, sec / 60)
    col = mix(RED, GOLD, min(1, frac * 1.6))
    p.circle(x, y, r, "#0b1022", WHITE, 6)
    if frac > 0:
        p.d.pieslice([(x - r + 14) * S, (y - r + 14) * S, (x + r - 14) * S, (y + r - 14) * S], -90,
                     -90 + 360 * frac, fill=rgba(col))
    p.circle(x, y, r - 32, "#0b1022")
    place(cv, text_sprite(str(int(math.ceil(sec))), 54, color=WHITE), x, y + 2)


def button(cv, letter, y, k=1.0, state=None):
    if k <= 0.02:
        return
    w, h = 880, 112
    img = Image.new("RGBA", (int((w + 20) * S), int((h + 20) * S)), (0, 0, 0, 0))
    ip = Pen(img)
    bg = {"bad": "#ffd9d9", "ok": "#d5f7e2"}.get(state, WHITE)
    ol = {"bad": RED, "ok": GREEN}.get(state, "#c8d0e0")
    ip.rrect((10, 10, 10 + w, 10 + h), h / 2, bg, ol, 8)
    ip.circle(10 + h / 2, 10 + h / 2, 40, LETTERS[letter])
    place(img, text_sprite(letter, 54, color=WHITE, stroke=0), 10 + h / 2, 10 + h / 2 + 2)
    place(img, text_sprite(ANSW[letter], 50, color=INK, stroke=0), 10 + w / 2 + 40, 10 + h / 2 + 2)
    if state == "bad":
        ip.line([(130, 10 + h / 2), (w - 30, 10 + h / 2)], RED, 9)
    if state == "ok":
        ip.circle(w - 40, 10 + h / 2, 36, GREEN)
        ip.line([(w - 58, 10 + h / 2), (w - 44, 10 + h / 2 + 14), (w - 20, 10 + h / 2 - 14)], WHITE, 8)
    place(cv, img, 540, y, k)


def sink_y(T):
    """Sinken über die ganze Folge (T = Zeit seit Videostart)."""
    return 985 + 140 * ease_in_out(prog(T, 1.0, 20.0))


def tilt_at(T):
    return -8 - 17 * ease_in_out(prog(T, 1.0, 20.0))


def bubbles(p, x, y, t):
    for u, v, r in BUBBLES:
        f = (t * 0.5 + v) % 1.0
        p.circle(x + u * 220, y + 60 - f * 120, r * (0.6 + 0.4 * f), None, "#bfe6ff", 3)


def base(T, t, fill=0.0, driver=True):
    cv = canvas(SKY)
    p = Pen(cv)
    for i in range(30):
        sx, sy = (i * 137) % 1080, (i * 89) % 700
        p.circle(sx, sy, 2 + i % 3, "#2a3a60")
    car(cv, 540, sink_y(T), tilt_at(T), fill, driver)
    water(cv, t)
    bubbles(p, 540, SURF + 60, t)
    timer(cv, p, 60 - 2.2 * T)
    return cv, p


def start_of(i):
    return sum(d for d, _, _ in SCENES[:i])


# ------------------------------------------------------------ Szenen
def hook_frame(t):
    cv = canvas(SKY)
    p = Pen(cv)
    for i in range(30):
        sx, sy = (i * 137) % 1080, (i * 89) % 700
        p.circle(sx, sy, 2 + i % 3, "#2a3a60")
    f = prog(t, 0.0, 0.55)
    if f < 1:
        x = lerp(180, 540, f)
        y = lerp(720, sink_y(0), f * f)
        car(cv, x, y, lerp(-8, -30, f) if f < 0.9 else -4)
    else:
        bob = 14 * math.sin((t - 0.55) * 9) * (1 - prog(t, 0.55, 1.6))
        car(cv, 540, sink_y(t) + bob, tilt_at(t))
    water(cv, t)
    if f >= 1:
        u = prog(t, 0.55, 1.4)
        for dx, dy, r in SPLASH:
            if u < 1:
                p.circle(540 + dx * 420 * u, SURF - 40 - dy * 420 * math.sin(u * math.pi) - 80 * u, r * (1 - 0.5 * u),
                         "#bfe6ff")
        place(cv, text_sprite("*PLATSCH!*", 150, hl="#8fd3ff"), 540, 1500, ease_out_back(prog(t, 0.55, 0.85)))
    timer(cv, p, 60 - 2.2 * max(0.0, t - 0.55) if t > 0.55 else 60)
    return cv, p


def s1_hook(t):
    cv, p = hook_frame(t)
    if t > 1.7:
        pill(cv, "Was machst du?", 540, 1700, GOLD, scale=ease_out_back(prog(t, 1.7, 2.0)), size=64)
    sh = 20 * (1 - prog(t, 0.55, 1.2)) if t > 0.55 else 0
    return punch(cv, t, 0.4, 1.1, sh)


APPEAR = {"A": 1.1, "B": 2.6, "C": 3.8}


def s2_quiz(t):
    T = start_of(1) + t
    cv, p = base(T, t)
    for L, t0 in APPEAR.items():
        button(cv, L, BTN_Y[L], ease_out_back(prog(t, t0, t0 + 0.3)))
    return punch(cv, t)


def s3_countdown(t):
    T = start_of(2) + t
    cv, p = base(T, t, fill=0.2)
    for L in "ABC":
        button(cv, L, BTN_Y[L])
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


def s4_falsch(t):
    T = start_of(3) + t
    cv, p = base(T, t, fill=lerp(0.3, 0.55, prog(t, 0, 4)))
    button(cv, "A", BTN_Y["A"], 1.0, "bad" if t > 0.3 else None)
    button(cv, "B", BTN_Y["B"], 1.0, "bad" if t > 2.5 else None)
    button(cv, "C", BTN_Y["C"])
    if 0.3 < t < 2.5:
        place(cv, text_sprite("*MYTHOS!*", 110, hl=RED), 540, 1680, ease_out_back(prog(t, 0.3, 0.55)))
    if t > 2.5:
        place(cv, text_sprite("*zu langsam!*", 100, hl=RED), 540, 1680, ease_out_back(prog(t, 2.5, 2.75)))
    return punch(cv, t, shake=8 * (1 - prog(t, 0.3, 0.8)) if t > 0.3 else 0)


def s5_richtig(t):
    T = start_of(4) + t
    cv = canvas(SKY)
    p = Pen(cv)
    for i in range(30):
        sx, sy = (i * 137) % 1080, (i * 89) % 700
        p.circle(sx, sy, 2 + i % 3, "#2a3a60")
    cy = sink_y(T)
    out = ease_in_out(prog(t, 0.8, 2.0))
    car(cv, 540, cy, tilt_at(T), 0.3, driver=out < 0.05)
    # Person klettert aus dem Fenster aufs Dach
    if out >= 0.05:
        hx, hy = lerp(500, 540, out), lerp(cy - 120, cy - 300, out)
        p.rrect((hx - 34, hy + 30, hx + 34, hy + 130), 26, "#4fa3ff")
        k = ease_out_back(prog(t, 2.0, 2.3))
        p.line([(hx - 26, hy + 50), (hx - 60, hy - 10 - 30 * k)], "#4fa3ff", 18)
        p.line([(hx + 26, hy + 50), (hx + 60, hy - 10 - 30 * k)], "#4fa3ff", 18)
        p.circle(hx, hy, 36, SKIN)
        p.d.chord([(hx - 36) * S, (hy - 38) * S, (hx + 36) * S, (hy + 10) * S], 180, 360, fill=rgba("#3b2a1e"))
        p.circle(hx - 12, hy + 2, 4, INK)
        p.circle(hx + 12, hy + 2, 4, INK)
        p.d.arc([(hx - 14) * S, (hy + 6) * S, (hx + 14) * S, (hy + 22) * S], 20, 160, fill=rgba(INK), width=int(4 * S))
    water(cv, t)
    timer(cv, p, 60 - 2.2 * T)
    button(cv, "A", BTN_Y["A"], 1.0, "bad")
    button(cv, "B", BTN_Y["B"], 1.0, "bad")
    button(cv, "C", BTN_Y["C"], 1.0, "ok" if t > 0.3 else None)
    if t > 0.3:
        place(cv, glow(200, GREEN, 0.35 * (1 - prog(t, 0.3, 1.2))), 540, BTN_Y["C"])
    steps = ["Gurt los", "Fenster auf", "raus!"]
    for i, st in enumerate(steps):
        t0 = 1.0 + i * 0.6
        if t > t0:
            pill(cv, st, 220 + i * 320, 1680, GREEN, scale=ease_out_back(prog(t, t0, t0 + 0.3)), fg=WHITE, size=44)
    return punch(cv, t)


def s6_ende(t):
    if t > 2.25:
        cv, p = hook_frame(0.0)
        return cv
    T = start_of(5) + t
    cv, p = base(T, t, fill=0.3, driver=False)
    pill(cv, "Speicher dir das!", 540, 1300, GOLD, scale=ease_out_back(prog(t, 0.2, 0.55)), size=64)
    pill(cv, "kann Leben retten", 540, 1430, WHITE, scale=ease_out_back(prog(t, 0.8, 1.1)), size=50)
    return punch(cv, t)


SCENES = [
    (3.0, s1_hook, [(0.0, "Dein Auto stürzt ins Wasser. Du hast etwa eine Minute.")]),
    (5.0, s2_quiz, [(0.1, "Was machst du? A: Warten, bis es voll ist. B: Den Notruf wählen. C: Sofort das Fenster auf.")]),
    (3.2, s3_countdown, [(0.1, "Schreib's in die Kommentare! Drei, zwei, eins …")]),
    (4.2, s4_falsch, [(0.1, "A ist ein gefährlicher Mythos – dann ist es zu spät. Und B kostet wertvolle Sekunden.")]),
    (4.0, s5_richtig, [(0.1, "Richtig ist C: Gurt los, Fenster auf, raus! Solange das Auto noch schwimmt.")]),
    (2.6, s6_ende, [(0.1, "Speicher dir das – es kann Leben retten.")]),
]


def _sfx():
    st = [start_of(i) for i in range(len(SCENES))]
    out = [(s, "whoosh", 0.3) for s in st[1:]]
    out += [(st[0] + 0.5, "splash", 0.9),
            (st[1] + 1.1, "pop", 0.4), (st[1] + 2.6, "pop", 0.4), (st[1] + 3.8, "pop", 0.4),
            (st[3] + 0.3, "wrong", 0.5), (st[3] + 2.5, "wrong", 0.5),
            (st[4] + 0.3, "ding", 0.6),
            (st[5] + 2.25, "splash", 0.5)]
    return out


VIDEO = Video(SCENES, sfx=_sfx())
VIDEO.overlay = countdown_overlay(word_captions(VIDEO, y=520))

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=1.0)
