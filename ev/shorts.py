"""Bausteine für das Kurz-/Tipp-Format („Du machst das falsch!“):
Wort-für-Wort-Untertitel synchron zur Stimme.

Benutzung im Video-Skript:
    VIDEO = Video([...], sfx=[(t_orig, "whoosh", 0.35), ...])
    VIDEO.overlay = word_captions(VIDEO)
"""
from ev import tts
from ev.engine import ease_out_back, place, prog, text_sprite

PUNCT = ".,!?:;"


def _approx_words(video):
    """Ohne Sprachaufnahme (Vorschau): Wörter gleichmäßig über die Satzdauer verteilen (Originalzeit)."""
    cues = video.cues()
    out = []
    for i, (t0, txt) in enumerate(cues):
        t1 = cues[i + 1][0] if i + 1 < len(cues) else t0 + 3.0
        words = txt.split()
        dur = (t1 - t0 - 0.2) / max(1, len(words))
        for k, w in enumerate(words):
            out.append((t0 + k * dur, t0 + (k + 1) * dur, w))
    return out


def _chunks(words, max_words=3):
    """Wörter zu kurzen Häppchen (1–3 Wörter) gruppieren, Satzzeichen beenden ein Häppchen."""
    out, cur = [], []
    for s, e, w in words:
        if w in ("–", "-"):
            continue
        cur.append((s, e, w))
        if len(cur) >= max_words or w[-1] in PUNCT:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def word_captions(video, y=520, size=112, hl="#FFD23F"):
    cache = {}

    def overlay(cv, ta, t_orig):
        if ta is not None and tts.LAST_WORDS:
            key, now = "audio", ta
            if key not in cache:
                cache[key] = _chunks(tts.LAST_WORDS)
        else:
            key, now = "approx", t_orig
            if key not in cache:
                cache[key] = _chunks(_approx_words(video))
        chunks = cache[key]
        for i, ch in enumerate(chunks):
            start = ch[0][0]
            end = chunks[i + 1][0][0] if i + 1 < len(chunks) else ch[-1][1] + 0.6
            if not (start <= now < end):
                continue
            parts = []
            for s, e, w in ch:
                w = w.replace("*", "")
                parts.append(f"*{w}*" if s <= now < max(e, s + 0.15) else w)
            k = ease_out_back(prog(now, start, start + 0.18))
            place(cv, text_sprite(" ".join(parts), size, hl=hl, max_w=980), 540, y, 0.75 + 0.25 * k)
            break
    return overlay
