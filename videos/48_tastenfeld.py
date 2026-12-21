"""Warum eigentlich? – Folge 48: Warum ist die 1 beim Handy oben, beim Taschenrechner unten?  (9:16, ~26 s)

Rendern:   python3 videos/48_tastenfeld.py
Vorschau:  python3 videos/48_tastenfeld.py --stills
"""
import math
import os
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

BG = ((0, "#0d1b24"), (0.55, "#10283a"), (1, "#14344a"))
RED = "#ff3b3b"
GREEN = "#2ecc71"
GOLD = "#FFD23F"
WHITE = "#ffffff"
INK = "#14213d"
TEAL = "#2ec4b6"

PHONE = ["123", "456", "789", "*0#"]
CALC = ["789", "456", "123", "0.="]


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


def key_center(x, y, s, r, c, nrows=4):
    kw, gap = 120 * s, 18 * s
    W = 3 * kw + 4 * gap
    H = nrows * kw + (nrows + 1) * gap
    return x - W / 2 + gap + c * (kw + gap) + kw / 2, y - H / 2 + gap + r * (kw + gap) + kw / 2


def keypad(cv, x, y, rows, s=1.0, hl="1", hk=0.0, body="#1c2430", key="#2e3a4c", title=None, press=None, txt=WHITE):
    """Tastenfeld, (x, y) = Mitte. hl = hervorgehobene Taste."""
    kw, gap = 120 * s, 18 * s
    W = 3 * kw + 4 * gap
    H = len(rows) * kw + (len(rows) + 1) * gap
    p = Pen(cv)
    top = y - H / 2
    if title:
        p.rrect((x - W / 2, top - 130 * s, x + W / 2, top + H), 30 * s, body)
        p.rrect((x - W / 2 + gap, top - 110 * s, x + W / 2 - gap, top - 20 * s), 14 * s, "#9fc9a8")
        place(cv, text_sprite(title, 50 * s, color=INK, stroke=0), x + 60 * s, top - 65 * s)
    else:
        p.rrect((x - W / 2, top, x + W / 2, top + H), 30 * s, body)
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            kx = x - W / 2 + gap + c * (kw + gap) + kw / 2
            ky = top + gap + r * (kw + gap) + kw / 2
            on = ch == hl and hk > 0
            pr = press == ch
            col = key
            if on:
                col = GOLD
            if pr:
                col = TEAL
            if on:
                place(cv, glow(kw * 0.9, GOLD, 0.45 * hk), kx, ky)
            p.rrect((kx - kw / 2, ky - kw / 2, kx + kw / 2, ky + kw / 2), 22 * s, col)
            tc = INK if (on or pr) else txt
            if ch == "*":
                for k in range(3):
                    ang = k * math.pi / 3
                    p.line([(kx - 18 * s * math.cos(ang), ky - 18 * s * math.sin(ang)),
                            (kx + 18 * s * math.cos(ang), ky + 18 * s * math.sin(ang))], tc, 7 * s)
            else:
                place(cv, text_sprite(ch, 60 * s, color=tc, stroke=0), kx, ky + 2 * s)


PS = 1.05
LX, RX, PY = 272, 808, 1250


def both(t, hk=1.0):
    cv = canvas(BG)
    keypad(cv, LX, PY, PHONE, PS, "1", hk)
    keypad(cv, RX, PY, CALC, PS, "1", hk)
    pill(cv, "Handy", LX, 1640, WHITE, size=48)
    pill(cv, "Rechner", RX, 1640, WHITE, size=48)
    return cv


def hook_frame(t):
    cv = canvas(BG)
    k2 = ease_out_back(prog(t, 1.3, 1.6))
    keypad(cv, LX, PY, PHONE, PS, "1", 1.0)
    pill(cv, "Handy", LX, 1640, WHITE, size=48)
    if k2 > 0.02:
        keypad(cv, RX, PY, CALC, PS * k2, "1", prog(t, 1.7, 2.0))
        pill(cv, "Rechner", RX, 1640, WHITE, scale=k2, size=48)
    return cv


def s1_hook(t):
    cv = hook_frame(t)
    p = Pen(cv)
    kx, ky = key_center(LX, PY, PS, 0, 0)
    place(cv, text_sprite("*oben!*", 80, hl=GOLD), kx + 40, ky - 150, ease_out_back(prog(t, 0.5, 0.8)))
    if t > 1.9:
        kx, ky = key_center(RX, PY, PS, 2, 0)
        place(cv, text_sprite("*unten?!*", 80, hl=RED), RX, 1780, ease_out_back(prog(t, 1.9, 2.2)))
        p.circle(kx, ky, 80, None, RED, 8)
    return punch(cv, t, 0.4, 1.12, 8 * (1 - prog(t, 1.9, 2.4)) if t > 1.9 else 0)


def adding_machine(cv, x, y, t):
    p = Pen(cv)
    p.rrect((x - 400, y - 380, x + 400, y + 380), 40, "#3a3f48", "#5a6270", 8)
    p.rrect((x - 360, y - 340, x + 360, y - 230), 16, "#e8dcc0")
    place(cv, text_sprite("0 0 1 9 2 5", 60, color=INK, stroke=0), x, y - 285)
    crank = lerp(-40, 40, 0.5 + 0.5 * math.sin(t * 4))
    p.line([(x + 400, y), (x + 480, y - 80 + crank)], "#9aa0ad", 20)
    p.circle(x + 480, y - 80 + crank, 30, RED)
    keypad(cv, x, y + 90, ["789", "456", "123"], 0.95, "7", 1.0, body="#3a3f48", key="#d8d0bc", txt=INK)


def s2_maschine(t):
    cv = canvas(BG)
    adding_machine(cv, 500, 1220, t)
    pill(cv, "alte Rechenmaschine", 540, 1720, WHITE, scale=ease_out_back(prog(t, 0.2, 0.5)), size=48)
    place(cv, text_sprite("*7-8-9 oben*", 90, hl=GOLD), 540, 740, ease_out_back(prog(t, 1.6, 1.9)))
    return punch(cv, t)


def telephone(cv, x, y, s=1.0, press=None):
    p = Pen(cv)
    p.rrect((x - 300 * s, y - 120 * s, x + 300 * s, y + 380 * s), 60 * s, "#d64545")
    p.rrect((x - 340 * s, y - 230 * s, x + 340 * s, y - 120 * s), 50 * s, "#b83a3a")
    p.circle(x - 300 * s, y - 175 * s, 70 * s, "#b83a3a")
    p.circle(x + 300 * s, y - 175 * s, 70 * s, "#b83a3a")
    keypad(cv, x, y + 140 * s, PHONE, 0.72 * s, None, 0, body="#b83a3a", key="#f4efe2", press=press, txt=INK)


def s3_telefon(t):
    cv = canvas(BG)
    keys = "1593"
    press = keys[int(t * 3) % 4] if t > 0.6 else None
    telephone(cv, 500, 1260, 1.05, press)
    p = Pen(cv)
    if t > 1.4:
        k = ease_out_back(prog(t, 1.4, 1.7))
        cx, cy = 930, 880
        p.rrect((cx - 100 * k, cy - 130 * k, cx + 100 * k, cy + 130 * k), 16, WHITE)
        for i in range(4):
            p.line([(cx - 65 * k, cy + (i * 45 - 80) * k), (cx + 65 * k, cy + (i * 45 - 80) * k)], "#9aa0ad", 8)
        check(p, cx + 70 * k, cy + 100 * k, 40 * k)
    pill(cv, "1960er: Tests", 540, 1720, GOLD, scale=ease_out_back(prog(t, 0.3, 0.6)), size=52)
    return punch(cv, t)


def s4_test(t):
    cv = canvas(BG)
    keypad(cv, 540, 1220, PHONE, 1.35, "1", 1.0)
    p = Pen(cv)
    f = ease_in_out(prog(t, 0.4, 2.0))
    # Lese-Richtung: Zeile für Zeile von oben nach unten
    pts = []
    for r in range(3):
        pts += [key_center(540, 1220, 1.35, r, 0), key_center(540, 1220, 1.35, r, 2)]
    n = int(f * (len(pts) - 1))
    u = f * (len(pts) - 1) - n
    path = pts[:n + 1]
    if n < len(pts) - 1:
        path = path + [(lerp(pts[n][0], pts[n + 1][0], u), lerp(pts[n][1], pts[n + 1][1], u))]
    if len(path) > 1:
        p.line(path, TEAL, 12)
        p.circle(*path[-1], 20, TEAL)
    if t > 2.0:
        pill(cv, "wie beim Lesen", 540, 1720, TEAL, scale=ease_out_back(prog(t, 2.0, 2.3)), size=52, fg=INK)
        check(p, 900, 780, 55, ease_out_back(prog(t, 2.2, 2.5)))
    return punch(cv, t)


def s5_hirn(t):
    cv = both(t, hk=1.0)
    p = Pen(cv)
    a = t * 3
    cx, cy = 540, 860
    p.circle(cx, cy, 100, "#ff9fb4")
    for i in range(5):
        aa = i * 1.2
        p.d.arc([(cx - 80 + 20 * math.cos(aa)) * S, (cy - 60 + 20 * math.sin(aa)) * S,
                 (cx + 20 + 20 * math.cos(aa)) * S, (cy + 40 + 20 * math.sin(aa)) * S], 200, 340,
                fill=(200, 90, 120, 255), width=int(8 * S))
    for k in range(3):
        ang = a + k * 2.09
        p.circle(cx + 150 * math.cos(ang), cy + 150 * math.sin(ang) * 0.5, 12, GOLD)
    place(cv, text_sprite("*?!*", 90, hl=GOLD), cx + 150, cy - 110, ease_out_back(prog(t, 0.4, 0.7)))
    return punch(cv, t)


def s6_ende(t):
    if t > 2.3:
        return hook_frame(0.0)
    cv = both(t)
    pill(cv, "Hättest du's gewusst?", 540, 830, GOLD, scale=ease_out_back(prog(t, 0.2, 0.5)), size=58)
    return punch(cv, t)


SCENES = [
    (3.0, s1_hook, [(0.0, "Schau auf dein Handy: Die 1 ist oben. Beim Taschenrechner? Unten! Warum eigentlich?")]),
    (3.6, s2_maschine, [(0.1, "Taschenrechner haben das von alten Rechenmaschinen geerbt. Da war die 7-8-9 schon oben.")]),
    (3.6, s3_telefon, [(0.1, "Als in den Sechzigern Tastentelefone kamen, testeten Forscher verschiedene Anordnungen.")]),
    (3.6, s4_test, [(0.1, "Mit der 1 oben kamen die Leute gut zurecht – so wie man liest: von oben nach unten.")]),
    (3.0, s5_hirn, [(0.1, "Seitdem gibt's zwei Welten – und dein Gehirn muss umdenken.")]),
    (2.6, s6_ende, [(0.1, "Hättest du's gewusst? Folge für mehr!")]),
]


def _sfx():
    st = [sum(d for d, _, _ in SCENES[:i]) for i in range(len(SCENES))]
    out = [(s, "whoosh", 0.3) for s in st[1:]]
    out += [(st[0] + 0.6, "pop", 0.5), (st[0] + 1.9, "wrong", 0.4),
            (st[1] + 1.6, "ding", 0.5),
            (st[2] + 0.6, "pop", 0.3), (st[2] + 1.0, "pop", 0.3), (st[2] + 1.4, "pop", 0.3),
            (st[3] + 2.2, "ding", 0.5)]
    return out


VIDEO = Video(SCENES, sfx=_sfx())
VIDEO.overlay = word_captions(VIDEO, y=520)

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=2.4)
