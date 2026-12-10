"""Folge 30: Warum haben die Tasten F und J kleine Striche?  (9:16, ~40 s)

„Warum eigentlich?“-Alltagsrätsel im neuen Stil: Wort-für-Wort-Untertitel (ev/shorts.py), Soundeffekte, schnelle Schnitte.

Rendern:   python3 videos/30_tastatur.py
Vorschau:  python3 videos/30_tastatur.py --stills
"""
import math
import os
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

DESK = ((0, "#151a26"), (0.6, "#1c2232"), (1, "#232a3e"))
SEPIA = ((0, "#2e2014"), (0.6, "#4a3420"), (1, "#5a4128"))
KEY = "#2c3244"
KEY_TOP = "#3a4258"
CYAN = "#3ef0ff"
GOLD = "#FFD23F"
RED = "#ff3b3b"
ORANGE = "#ff8a3d"
GREEN = "#2ecc71"
SKIN = "#f6c9a8"
WHITE = "#ffffff"
INK = "#14213d"

ROWS = ["QWERTZUIOPÜ", "ASDFGHJKLÖÄ", "YXCVBNM,.-"]
KS, GAP = 84, 8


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


def check(p, x, y, r, k=1.0, col=GREEN):
    if k <= 0:
        return
    p.circle(x, y, r * k, col)
    p.line([(x - r * 0.45, y), (x - r * 0.1, y + r * 0.35), (x + r * 0.5, y - r * 0.35)], WHITE, r * 0.2 * k)


def stamp(cv, x, y, scale, alpha, text, col):
    img = Image.new("RGBA", (900 * S, 220 * S), (0, 0, 0, 0))
    ip = Pen(img)
    ip.rrect((10, 10, 890, 210), 24, "#fff6eeee", col, 14)
    place(img, text_sprite(text, 110, color=col, stroke=0), 450, 110)
    img = img.rotate(8, expand=True, resample=Image.BILINEAR)
    place(cv, img, x, y, scale, alpha)


def key(p, cv, x, y, ch, s=1.0, hl=None, bump=False, glow_k=0.0):
    w = KS * s
    if glow_k > 0:
        place(cv, glow(w * 1.1, hl or CYAN, 0.6 * glow_k), x, y)
    p.rrect((x - w / 2, y - w / 2 + 6 * s, x + w / 2, y + w / 2 + 6 * s), 12 * s, "#151a26")
    p.rrect((x - w / 2, y - w / 2, x + w / 2, y + w / 2), 12 * s, mix(KEY, hl, 0.55) if hl else KEY)
    p.rrect((x - w / 2 + 6 * s, y - w / 2 + 4 * s, x + w / 2 - 6 * s, y + w / 2 - 10 * s), 10 * s,
            mix(KEY_TOP, hl, 0.55) if hl else KEY_TOP)
    place(cv, text_sprite(ch, int(40 * s), color=WHITE, stroke=0, weight="bold"), x, y - 8 * s)
    if bump:
        p.rrect((x - 16 * s, y + 18 * s, x + 16 * s, y + 24 * s), 3 * s, GOLD if glow_k > 0 else "#8a93a8")


def keyboard(p, cv, t, cx=540, cy=1150, s=1.0, hl=None, glow_fj=0.0, swap=0.0):
    hl = hl or {}
    for r, row in enumerate(ROWS):
        off = [0, 0.3, 0.8][r] * (KS + GAP) * s
        x0 = cx - (11 * (KS + GAP) * s) / 2 + off
        for i, ch in enumerate(row):
            x = x0 + i * (KS + GAP) * s + KS * s / 2
            y = cy + (r - 1) * (KS + GAP) * s
            if swap > 0 and ch in "ZY":
                # Z (oben) und Y (unten) tauschen die Plätze
                if ch == "Z":
                    tx, ty = cx - (11 * (KS + GAP) * s) / 2 + 0.8 * (KS + GAP) * s + KS * s / 2, cy + (KS + GAP) * s
                else:
                    tx, ty = cx - (11 * (KS + GAP) * s) / 2 + 5 * (KS + GAP) * s + KS * s / 2, cy - (KS + GAP) * s
                u = ease_in_out(swap)
                x, y = lerp(x, tx, u), lerp(y, ty, u) - 120 * math.sin(u * math.pi) * (1 if ch == "Z" else -1)
            col = hl.get(ch)
            bump = ch in "FJ"
            key(p, cv, x, y, ch, s, col, bump, glow_fj if bump else (1.0 if col else 0.0))


# ------------------------------------------------------------ Szenen
def finger(p, x, y_tip, s=1.0):
    p.rrect((x - 34 * s, y_tip, x + 34 * s, y_tip + 420 * s), 34 * s, SKIN)
    p.ellipse((x - 22 * s, y_tip + 8 * s, x + 22 * s, y_tip + 50 * s), "#ffd9cc")


def s1_hook(t):
    cv = canvas(DESK)
    p = Pen(cv)
    sc = 1.8
    keyboard(p, cv, t, cx=540 + 0.5 * (KS + GAP) * sc, cy=1180, s=sc, glow_fj=0.6 + 0.4 * math.sin(t * 6))
    if t > 0.6:
        fx = 540 + 0.5 * (KS + GAP) * sc - 5.5 * (KS + GAP) * sc + 3.3 * (KS + GAP) * sc + KS * sc / 2
        finger(p, fx, lerp(1800, 1180 + 30 * sc, ease_out(prog(t, 0.6, 1.2))), sc)
    if t > 1.4:
        place(cv, text_sprite("?", 220, color=GOLD), 880, 860, ease_out_back(prog(t, 1.4, 1.8)))
    return punch(cv, t, 0.6, 1.2, 10 * (1 - prog(t, 0.2, 0.8)))


def s2_blind(t):
    cv = canvas(DESK)
    p = Pen(cv)
    keyboard(p, cv, t, cy=1100, glow_fj=1.0)
    k = ease_out(prog(t, 0.4, 1.2))
    x0 = 540 - 5.5 * (KS + GAP) + 0.3 * (KS + GAP) + KS / 2
    for i in (3, 6):
        finger(p, x0 + i * (KS + GAP), lerp(1600, 1125, k), 1.0)
    pill(cv, "Zeigefinger hier", 540, 1700, GOLD, scale=ease_out_back(prog(t, 1.2, 1.55)), size=50)
    return punch(cv, t)


def s3_grundposition(t):
    cv = canvas(DESK)
    p = Pen(cv)
    hl = {}
    n = int(prog(t, 0.3, 2.0) * 8)
    for i, ch in enumerate("ASDFJKLÖ"[:n]):
        hl[ch] = GREEN
    keyboard(p, cv, t, cy=1150, hl=hl, glow_fj=1.0)
    # „ohne hinschauen“: geschlossene Augen
    pill(cv, "ohne hinschauen", 540, 860, WHITE, scale=ease_out_back(prog(t, 0.2, 0.55)), size=52)
    check(p, 540, 1560, 60, ease_out_back(prog(t, 2.2, 2.6)))
    return punch(cv, t)


def s4_numpad(t):
    cv = canvas(DESK)
    p = Pen(cv)
    labs = ["7", "8", "9", "4", "5", "6", "1", "2", "3"]
    for i, ch in enumerate(labs):
        r, c = divmod(i, 3)
        x, y = 540 + (c - 1) * 130, 1080 + (r - 1) * 130
        is5 = ch == "5"
        key(p, cv, x, y, ch, 1.4, GOLD if is5 else None, is5, (0.6 + 0.4 * math.sin(t * 6)) if is5 else 0.0)
    key(p, cv, 475, 1340, "0", 1.4)
    pill(cv, "auch hier: ein Strich!", 540, 1600, GOLD, scale=ease_out_back(prog(t, 0.6, 0.95)), size=50)
    return punch(cv, t)


def s5_schreibmaschine(t):
    cv = canvas(SEPIA)
    p = Pen(cv)
    cx, cy = 540, 1300
    p.rrect((140, 1300, 940, 1700), 40, "#2a2a2a")
    p.rrect((200, 1220, 880, 1310), 20, "#3a3a3a")
    for r in range(3):
        for c in range(9 - r):
            x = 230 + r * 30 + c * 76
            y = 1420 + r * 80
            p.circle(x, y, 26, "#e8e0cc", "#5a5040", 4)
    # Typenhebel im Halbkreis
    jam = prog(t, 1.4, 2.2)
    for i in range(15):
        a = math.pi + math.pi * (i + 1) / 16
        L = 260
        x1, y1 = cx + L * math.cos(a), cy + L * 0.6 * math.sin(a)
        if i in (7, 8) and jam > 0:
            tx, ty = cx, cy - 300
            x1, y1 = lerp(x1, tx + (i - 7.5) * 10, jam), lerp(y1, ty, jam)
        p.line([(cx + 40 * math.cos(a) * 0.3, cy - 40), (x1, y1)], "#b0a890", 8)
    if jam > 0.9:
        place(cv, glow(80, RED, 0.8), cx, cy - 300)
        p.line([(cx - 50, cy - 350), (cx + 50, cy - 250)], RED, 14)
        p.line([(cx - 50, cy - 250), (cx + 50, cy - 350)], RED, 14)
        pill(cv, "Hebel verhaken!", 540, 820, RED, scale=ease_out_back(prog(t, 2.3, 2.6)), fg=WHITE, size=52)
    shake = 14 * (1 - prog(t, 2.2, 2.8)) if t > 2.2 else 0
    return punch(cv, t, shake=shake)


def s6_umstritten(t):
    cv = canvas(DESK)
    p = Pen(cv)
    keyboard(p, cv, t, cy=1250, s=0.9)
    k = prog(t, 0.6, 0.8)
    if t > 0.45:
        stamp(cv, 540, 900, lerp(2.2, 1.0, ease_in_out(k)), min(1, 2 * k), "UMSTRITTEN", ORANGE)
    return punch(cv, t, shake=12 * (1 - prog(t, 0.8, 1.3)) if t > 0.8 else 0)


def s7_zy(t):
    cv = canvas(DESK)
    p = Pen(cv)
    sw = prog(t, 1.4, 2.6)
    keyboard(p, cv, t, cy=1150, hl={"Z": GOLD, "Y": GOLD}, swap=1 - sw)
    pill(cv, "QWERTY → QWERTZ", 540, 820, WHITE, scale=ease_out_back(prog(t, 0.3, 0.65)), size=56)
    if sw >= 1:
        pill(cv, "Z brauchen wir viel öfter", 540, 1560, GOLD, scale=ease_out_back(prog(t, 2.6, 2.95)), size=46)
    return punch(cv, t)


def s8_ende(t):
    cv = canvas(DESK)
    p = Pen(cv)
    sc = 1.8
    keyboard(p, cv, t, cx=540 + 0.5 * (KS + GAP) * sc, cy=1180, s=sc, glow_fj=0.6 + 0.4 * math.sin(t * 6))
    pill(cv, "Gerade gefühlt? Schreib's in die Kommentare!", 540, 1650, GOLD,
         scale=ease_out_back(prog(t, 0.4, 0.75)), size=40)
    return punch(cv, t)


SCENES = [
    (3.6, s1_hook, [(0.0, "Fühl mal auf deiner Tastatur: Auf F und J sind kleine Striche. Warum?")]),
    (3.8, s2_blind, [(0.1, "Damit du blind tippen kannst! Deine Zeigefinger gehören genau auf diese zwei Tasten.")]),
    (4.6, s3_grundposition, [(0.1, "So findest du die Grundposition, ohne hinzuschauen – alle anderen Finger liegen dann automatisch richtig.")]),
    (2.8, s4_numpad, [(0.1, "Denselben Trick findest du auf der Fünf am Zahlenblock.")]),
    (5.8, s5_schreibmaschine, [(0.1, "Und warum stehen die Buchstaben so wirr? Die bekannteste Erklärung: Bei alten Schreibmaschinen verhakten sich die Hebel, wenn man zu schnell tippte.")]),
    (2.6, s6_umstritten, [(0.1, "Ob das wirklich der Grund war, ist aber umstritten.")]),
    (4.4, s7_zy, [(0.1, "Sicher ist: In Deutschland sind Z und Y vertauscht – weil wir das Z viel öfter brauchen.")]),
    (3.0, s8_ende, [(0.1, "Hättest du es gewusst? Folge für mehr: Warum eigentlich?")]),
]


def _sfx():
    starts = [sum(d for d, _, _ in SCENES[:i]) for i in range(len(SCENES))]
    out = [(s, "whoosh", 0.35) for s in starts[1:]]
    out += [(starts[0] + 1.4, "pop", 0.5),
            (starts[1] + 1.2, "pop", 0.45),
            (starts[2] + 2.2, "ding", 0.45),
            (starts[3] + 0.6, "pop", 0.45),
            (starts[4] + 2.2, "wrong", 0.4),
            (starts[5] + 0.6, "stamp", 0.75),
            (starts[6] + 2.6, "ding", 0.45),
            (starts[7] + 0.4, "pop", 0.5)]
    return out


VIDEO = Video(SCENES, sfx=_sfx())
VIDEO.overlay = word_captions(VIDEO, y=520)

if __name__ == "__main__":
    cli(VIDEO, __file__, cover_t=1.6)
