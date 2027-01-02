"""Book-summary video in the "cover + typing captions" style (one static scene for the whole video):
dark background with a warm glow, the book cover on the left (gently floating), orange embers flying,
big Hindi captions on the right that appear word by word (*key* words in a magenta box), and a white
voice waveform bottom right. Plus a matching 1280x720 thumbnail.

    python tools/book_video.py voice DIR     # Sarvam TTS per segment -> DIR/voice/NN.mp3  (~Rs 3 per 1000 chars)
    python tools/book_video.py build DIR     # -> DIR/video.mp4 (+ DIR/check/*.jpg)
    python tools/book_video.py thumb DIR     # -> DIR/thumbnail.jpg

DIR/script.json:
  {"book_en": "UNWINDING ANXIETY", "author_en": "JUDSON BREWER", "tagline_en": "...", "voice": "sarvam:anand_hi_documentary",
   "model": "bulbul:v4-flash", "pace": 1.1, "thumb": ["line 1 (yellow)", "line 2 (white)", "line 3 (cyan)"],
   "segments": [{"text": "देवनागरी लाइन, *ख़ास* शब्द सितारों में"}, ...]}
  Optional DIR/cover.jpg (the real cover); without it a cover is drawn from book_en / author_en / tagline_en.
  Per-book look (rule 6 Dec 2026, every book different): "cover_theme": {"palette": teal|midnight|coral|forest|plum|crimson|gold,
   "art": hills|path|waves|steps|target|bubbles, "layout": classic|band|bottom, "thumb": right|left|classic}. Thumb lines: big outlined
   hook, white line, last line in a coloured patti. With cover_theme the drawn cover is used even if cover.jpg exists.
   No cover_theme = the old yellow look of books #2-#5.
Hindi is shaped by Chrome (Playwright with the installed Chrome), since Pillow here has no libraqm.
"""
import html
import json
import math
import os
import re
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(__file__))
from story_video import sarvam_tts, duration  # noqa: E402

W, H, FPS, SR = 1920, 1080, 30, 44100
GAP = 0.35                      # silence between segments
CAP_BOX = (990, 300, 880, 430)  # x, y, w, h of the caption area
WAVE_BOX = (1330, 930, 420, 90)
COVER_H = 700
FONT = "'Nirmala UI','Noto Sans Devanagari',sans-serif"


def load(d):
    return json.load(open(os.path.join(d, "script.json"), encoding="utf-8"))


def run(cmd):
    subprocess.run(cmd, check=True)


def clean(t):
    return t.replace("*", "")


# ---------------------------------------------------------------- voice
def voice(d):
    s = load(d)
    out = os.path.join(d, "voice")
    os.makedirs(out, exist_ok=True)
    spk = s.get("voice", "sarvam:anand_hi_documentary").split(":", 1)[1]
    for i, seg in enumerate(s["segments"], 1):
        mp3 = os.path.join(out, f"{i:02d}.mp3")
        if not os.path.exists(mp3):
            sarvam_tts(clean(seg["text"]), mp3, spk, model=s.get("model", "bulbul:v4-flash"), pace=float(s.get("pace", 1.1)))
        print(f"{i:02d}: {duration(mp3):.1f}s")


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def speech_span(a):
    """first/last sample above a quiet threshold (seconds)."""
    env = np.convolve(np.abs(a), np.ones(441) / 441, "same")
    idx = np.where(env > 0.02)[0]
    return (idx[0] / SR, idx[-1] / SR) if idx.size else (0, a.size / SR)


def word_times(text, t0, t1):
    """spread the segment's speech span over its words by length; punctuation adds pause weight."""
    words = text.split()
    wts = []
    for w in words:
        c = len(clean(w).strip(",.?!।"))
        p = 5 if re.search(r"[।?!.]$", w) else 3 if w.endswith(",") or w.endswith(":") else 0
        wts.append((c + 1.5, p))
    tot = sum(a + b for a, b in wts)
    acc, out = t0, []
    for w, (a, b) in zip(words, wts):
        d = (t1 - t0) * a / tot
        out.append([w, round(acc, 3), round(acc + d, 3)])
        acc += d + (t1 - t0) * b / tot
    return out


# ---------------------------------------------------------------- images (Chrome)
class Painter:
    def __init__(self):
        from playwright.sync_api import sync_playwright
        self.p = sync_playwright().start()
        self.b = self.p.chromium.launch(channel="chrome")
        self.pg = self.b.new_page(viewport={"width": W, "height": H})

    def shot(self, doc, png, w, h, transparent=True):
        self.pg.set_viewport_size({"width": w, "height": h})
        src = os.path.abspath(png) + ".html"          # a file page, so file:/// images load
        with open(src, "w", encoding="utf-8") as f:
            f.write(doc)
        self.pg.goto("file:///" + src.replace(os.sep, "/"))
        os.remove(src)
        self.pg.wait_for_timeout(30)
        self.pg.screenshot(path=png, omit_background=transparent)

    def close(self):
        self.b.close()
        self.p.stop()


def page(css, body):
    return (f"<!doctype html><html><head><meta charset='utf-8'><style>*{{margin:0;padding:0;box-sizing:border-box}}"
            f"html,body{{background:transparent;overflow:hidden}}{css}</style></head><body>{body}</body></html>")


# ---------------------------------------------------------------- per-book cover look (rule 6 Dec 2026)
# Every book gets its own cover: script.json "cover_theme": {"palette": ..., "art": ..., "layout": ..., "thumb": ...}
# (any palette key can also be overridden there, e.g. "hl": "#ff0"). No cover_theme = the old yellow book #2-#5 look.
# Never repeat the same palette or art 3 books in a row (STYLES.md); `thumb` prints a warning if it happens.
PALETTES = {
    # bg = cover gradient top/mid/bottom; ink = title; sub = tagline; auth = author; a1..a5 = art light..dark; fig = figure
    # glow = background glow tint (r, g, b multipliers); hl = thumbnail big line; box/box_ink = thumbnail patti
    "gold": dict(bg=("#ffd84a", "#ffc928", "#f0a81c"), ink="#20160a", sub="#3a2606", auth="#fff3c4",
                 a1=("#fff7d6", "#ffe27a", "#ffcc33"), a2="#d99a22", a3="#a86b14", a4="#6e4410", a5="#2b1a08",
                 fig="#1a1006", glow=(1.0, 0.70, 0.12), hl="#ffe500", mid="#ffffff", box="#3ee6ff", box_ink="#06202a"),
    "teal": dict(bg=("#1d6b68", "#124a49", "#0a2b2b"), ink="#f6f1e4", sub="#9fe3d6", auth="#f6f1e4",
                 a1=("#fff4d1", "#ffd36b", "#f6b73c"), a2="#2f8f86", a3="#1c6461", a4="#0f3d3c", a5="#071f1f",
                 fig="#041414", glow=(0.12, 0.80, 0.72), hl="#ffd166", mid="#ffffff", box="#ffd166", box_ink="#0b2222"),
    "midnight": dict(bg=("#27306b", "#1a2050", "#0c1030"), ink="#ffffff", sub="#a9b8ff", auth="#dfe5ff",
                     a1=("#ffffff", "#e9edff", "#b9c4ff"), a2="#4a5bb0", a3="#33428f", a4="#222d6a", a5="#121845",
                     fig="#0a0e2a", glow=(0.35, 0.45, 1.0), hl="#8fd3ff", mid="#ffffff", box="#ff6b81", box_ink="#ffffff"),
    "coral": dict(bg=("#fff3e6", "#ffe2cc", "#ffc9a8"), ink="#9b2c1f", sub="#c4533a", auth="#ffffff",
                  a1=("#fffaf2", "#ffd2a8", "#ff9f6e"), a2="#ff8a5c", a3="#e8603c", a4="#b8432a", a5="#7a2617",
                  fig="#4a150c", glow=(1.0, 0.42, 0.30), hl="#ff7a4d", mid="#ffffff", box="#ffffff", box_ink="#9b2c1f"),
    "forest": dict(bg=("#2f5d3a", "#1f4429", "#10261a"), ink="#f3f7e9", sub="#b9e3a0", auth="#f3f7e9",
                   a1=("#fffbe0", "#f2f0a8", "#cfe07a"), a2="#5f9b4c", a3="#3f7a35", a4="#285624", a5="#132b13",
                   fig="#0b1a0b", glow=(0.40, 0.95, 0.35), hl="#d4f56b", mid="#ffffff", box="#f3f7e9", box_ink="#1f4429"),
    "plum": dict(bg=("#5b2a6e", "#3f1c4e", "#220e2c"), ink="#fff0fb", sub="#f0a6e0", auth="#fff0fb",
                 a1=("#fff2fb", "#ffc0ea", "#ff7fd0"), a2="#a3479f", a3="#7c327c", a4="#561f58", a5="#2c0f2e",
                 fig="#1a081b", glow=(0.95, 0.35, 0.90), hl="#ff9de2", mid="#ffffff", box="#ffe066", box_ink="#2c0f2e"),
    "crimson": dict(bg=("#1c1c1c", "#141414", "#0a0a0a"), ink="#ffffff", sub="#ff6b5e", auth="#d9d9d9",
                    a1=("#ffe2dc", "#ff7a66", "#e6372a"), a2="#8a1f17", a3="#5e140f", a4="#3a0c09", a5="#1a0605",
                    fig="#000000", glow=(1.0, 0.18, 0.12), hl="#ff4a3d", mid="#ffffff", box="#ffffff", box_ink="#b3160d"),
}
ARTS = ("hills", "path", "waves", "steps", "target", "bubbles")
LAYOUTS = ("classic", "band", "bottom")
THUMBS = ("classic", "right", "left")


def theme_of(s):
    """the book's look: palette colours + art + cover layout + thumbnail layout."""
    ct = s.get("cover_theme") or {}
    t = dict(PALETTES[ct.get("palette", "gold")])
    t.update({k: v for k, v in ct.items() if k not in ("palette", "art", "layout", "thumb")})
    t["palette"] = ct.get("palette", "gold")
    t["art"] = ct.get("art", "hills")
    t["layout"] = ct.get("layout", "classic")
    t["thumb"] = ct.get("thumb", "classic")
    assert t["art"] in ARTS and t["layout"] in LAYOUTS and t["thumb"] in THUMBS, f"cover_theme: {ct}"
    return t


def art_svg(t, fit="xMidYMax slice"):
    """the picture on the cover, drawn in the book's palette (viewBox 500x420)."""
    l1, l2, l3 = t["a1"]
    a2, a3, a4, a5, f = t["a2"], t["a3"], t["a4"], t["a5"], t["fig"]
    sun = (f'<radialGradient id="sun" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{l1}"/>'
           f'<stop offset=".45" stop-color="{l2}" stop-opacity=".9"/><stop offset="1" stop-color="{l3}" stop-opacity="0"/></radialGradient>')
    person = (f'<g fill="{f}" transform="translate({{x}},{{y}}) scale({{k}})"><circle cx="0" cy="-38" r="9"/>'
              f'<path d="M-12 -26 Q0 -32 12 -26 L17 0 L-16 0Z"/><path d="M-16 -2 L17 -2 L26 4 L-22 4Z"/></g>')
    walker = (f'<g fill="{f}" transform="translate({{x}},{{y}}) scale({{k}})"><circle cx="0" cy="-44" r="8"/>'
              f'<path d="M-7 -34 L7 -34 L9 -12 L-9 -12Z"/><path d="M-8 -13 L-2 -13 L-9 0 L-15 0Z"/>'
              f'<path d="M2 -13 L8 -13 L14 0 L8 0Z"/></g>')
    if t["art"] == "hills":
        body = (f'<circle cx="300" cy="200" r="120" fill="url(#sun)"/>'
                f'<path d="M0 250 L70 205 L130 235 L200 180 L270 228 L340 190 L420 232 L500 200 L500 420 L0 420Z" fill="{a2}" opacity=".55"/>'
                f'<path d="M0 290 L90 250 L160 280 L240 240 L320 285 L400 255 L500 285 L500 420 L0 420Z" fill="{a3}" opacity=".75"/>'
                f'<path d="M0 330 L110 300 L190 322 L270 296 L360 330 L440 310 L500 325 L500 420 L0 420Z" fill="{a4}" opacity=".9"/>'
                f'<path d="M0 420 L0 345 Q60 330 120 338 L170 300 Q200 292 215 300 L245 330 Q300 345 340 360 L500 380 L500 420Z" fill="{a5}"/>'
                + person.format(x=192, y=300, k=1))
    elif t["art"] == "path":       # focus: many faint side paths, one bright road to the light
        side = "".join(f'<path d="M250 200 L{x} 420" stroke="{a3}" stroke-width="3" opacity=".45" fill="none"/>'
                       for x in (-120, -20, 60, 440, 520, 620))
        body = (f'<rect width="500" height="200" fill="{a4}" opacity=".35"/><circle cx="250" cy="196" r="130" fill="url(#sun)"/>'
                f'<path d="M0 200 L500 200 L500 420 L0 420Z" fill="{a5}"/>{side}'
                f'<linearGradient id="road" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{l2}"/>'
                f'<stop offset="1" stop-color="{a2}"/></linearGradient>'
                f'<path d="M244 200 L256 200 L360 420 L140 420Z" fill="url(#road)"/>'
                f'<path d="M250 230 L250 250 M250 280 L250 310 M250 345 L250 385" stroke="{a5}" stroke-width="4"/>'
                + walker.format(x=262, y=372, k=1.15))
    elif t["art"] == "waves":      # calm: moon over still water
        body = (f'<rect width="500" height="420" fill="{a5}" opacity=".25"/><circle cx="330" cy="120" r="140" fill="url(#sun)"/>'
                f'<circle cx="330" cy="120" r="46" fill="{l1}"/>'
                f'<path d="M0 230 Q60 215 125 230 T250 230 T375 230 T500 230 L500 420 L0 420Z" fill="{a2}" opacity=".7"/>'
                f'<path d="M0 275 Q70 258 140 275 T280 275 T420 275 T560 275 L500 420 L0 420Z" fill="{a3}" opacity=".85"/>'
                f'<path d="M0 325 Q80 308 160 325 T320 325 T480 325 T640 325 L500 420 L0 420Z" fill="{a4}"/>'
                f'<path d="M0 372 Q90 358 180 372 T360 372 T540 372 L500 420 L0 420Z" fill="{a5}"/>'
                f'<path d="M300 245 L360 245 M310 262 L350 262 M318 290 L342 290" stroke="{l2}" stroke-width="4" opacity=".6"/>'
                + person.format(x=120, y=328, k=0.9))
    elif t["art"] == "steps":      # habits: small steps going up
        blocks = "".join(f'<rect x="{30 + i * 90}" y="{360 - i * 45}" width="92" height="{60 + i * 45}" fill="{c}"/>'
                         for i, c in enumerate((a5, a4, a3, a2, a4)))
        body = (f'<circle cx="400" cy="120" r="120" fill="url(#sun)"/>{blocks}'
                f'<path d="M30 360 L120 360 L120 315 L210 315 L210 270 L300 270 L300 225 L390 225 L390 180 L482 180" '
                f'stroke="{l2}" stroke-width="3" fill="none" opacity=".8"/>' + walker.format(x=255, y=270, k=1.1))
    elif t["art"] == "bubbles":    # talking: a sharp bubble and a soft one meet, a heart where they overlap
        body = (f'<circle cx="255" cy="170" r="200" fill="url(#sun)" opacity=".55"/>'
                f'<path d="M62 60 H262 Q290 60 290 88 V178 Q290 206 262 206 H142 L96 252 L104 206 H62 Q34 206 34 178 V88 Q34 60 62 60Z" fill="{a2}"/>'
                f'<path d="M238 128 H438 Q466 128 466 156 V246 Q466 274 438 274 H396 L404 320 L358 274 H238 Q210 274 210 246 V156 Q210 128 238 128Z" fill="{l2}" opacity=".94"/>'
                f'<path d="M74 104 H180 M74 134 H196 M74 164 H150" stroke="{l1}" stroke-width="9" stroke-linecap="round" opacity=".75"/>'
                f'<path d="M338 240 C292 210 296 168 322 168 Q334 168 338 182 Q342 168 354 168 C380 168 384 210 338 240Z" fill="{a4}"/>'
                f'<path d="M0 420 L0 382 Q250 356 500 382 L500 420Z" fill="{a5}"/>'
                + person.format(x=92, y=380, k=1.25) + person.format(x=408, y=380, k=1.25))
    else:                          # target: rings with one arrow in the centre
        rings = "".join(f'<circle cx="250" cy="210" r="{r}" fill="{c}"/>'
                        for r, c in ((165, a4), (128, a3), (92, a2), (56, l2), (22, a5)))
        body = (f'<circle cx="250" cy="210" r="230" fill="url(#sun)" opacity=".6"/>{rings}'
                f'<path d="M250 210 L450 40" stroke="{f}" stroke-width="7"/>'
                f'<path d="M450 40 L478 26 L470 52 L438 70 L430 46Z" fill="{f}"/>'
                f'<path d="M0 420 L0 385 Q250 360 500 385 L500 420Z" fill="{a5}"/>')
    return (f'<svg viewBox="0 0 500 420" width="100%" height="100%" preserveAspectRatio="{fit}">'
            f'<defs>{sun}</defs>{body}</svg>')


def cover_png(painter, s, path):
    """the book as a 3D-ish object with spine and shadow, transparent PNG."""
    cw, ch = int(COVER_H * 0.68), COVER_H
    t = theme_of(s)
    real = os.path.join(os.path.dirname(path), "cover.jpg")
    if os.path.exists(real) and not s.get("cover_theme"):
        face = f"<img src='file:///{os.path.abspath(real).replace(os.sep, '/')}' style='width:100%;height:100%;object-fit:cover'>"
    else:
        # optional "cover_lines": [["THE TOP FIVE", 40], ["REGRETS", 74], ...] for long titles
        lines = s.get("cover_lines") or [[x, 60] for x in s["book_en"].split()]
        title = "".join(f"<div style='font-size:{px}px;line-height:1.08'>{html.escape(x)}</div>" for x, px in lines)
        th_px = int(sum(px for _, px in lines) * 1.08)
        tag = f"<div class='tag'>{html.escape(s.get('tagline_en', ''))}</div>"
        auth = f"<div class='auth'>{html.escape(s['author_en'])}</div>"
        if t["layout"] == "band":      # art fills the cover, title on a solid band
            face = (f"<div class='art' style='top:0;height:auto'>{art_svg(t, 'xMidYMax slice')}</div>{tag}"
                    f"<div class='band' style='height:{th_px + 56}px'></div>"
                    f"<div class='title' style='top:82px;color:{t['bg'][2]}'>{title}</div>{auth}")
        elif t["layout"] == "bottom":  # art on top, big title low and left-aligned
            face = (f"<div class='art' style='top:0;height:58%'>{art_svg(t, 'xMidYMid slice')}</div>"
                    f"<div class='tag' style='top:auto;bottom:{th_px + 96}px;text-align:left'>{html.escape(s.get('tagline_en', ''))}</div>"
                    f"<div class='title' style='top:auto;bottom:70px;text-align:left'>{title}</div>"
                    f"<div class='rule' style='top:auto;bottom:{th_px + 82}px;left:40px;right:auto;width:90px'></div>"
                    f"<div class='auth' style='text-align:left;color:{t['sub']}'>{html.escape(s['author_en'])}</div>")
        else:                          # classic: title top, art below
            rule_top = max(232, 66 + th_px + 16)
            face = (f"{tag}<div class='title'>{title}</div><div class='rule' style='top:{rule_top}px'></div>"
                    f"<div class='art'>{art_svg(t)}</div>{auth}")
    g = t["glow"]
    gl = f"rgba({int(255 * min(1, g[0]))},{int(255 * min(1, g[1]))},{int(255 * min(1, g[2]))},.28)"
    b0, b1, b2 = t["bg"]
    css = f"""
body{{width:{cw + 120}px;height:{ch + 120}px}}
.book{{position:absolute;left:60px;top:40px;width:{cw}px;height:{ch}px;border-radius:4px 10px 10px 4px;overflow:hidden;
 background:linear-gradient(180deg,{b0} 0%,{b1} 45%,{b2} 100%);
 box-shadow:-14px 26px 40px rgba(0,0,0,.65),0 0 60px {gl}}}
.spine{{position:absolute;left:0;top:0;bottom:0;width:26px;background:linear-gradient(90deg,rgba(0,0,0,.35),rgba(255,255,255,.25) 60%,rgba(0,0,0,.15));z-index:3}}
.gloss{{position:absolute;inset:0;background:linear-gradient(115deg,rgba(255,255,255,.18),rgba(255,255,255,0) 40%);z-index:3}}
.tag{{position:absolute;top:22px;left:40px;right:14px;text-align:center;font:700 13px Arial;letter-spacing:1px;color:{t['sub']};z-index:2}}
.title{{position:absolute;top:66px;left:40px;right:14px;text-align:center;font:900 60px/1.02 'Arial Black',Arial;color:{t['ink']};letter-spacing:1px;z-index:2}}
.rule{{position:absolute;top:232px;left:120px;right:94px;height:3px;background:{t['ink']};z-index:2}}
.band{{position:absolute;top:56px;left:26px;right:0;background:{t['ink']};opacity:.93;z-index:1}}
.art{{position:absolute;left:26px;right:0;bottom:0;height:420px}}
.auth{{position:absolute;bottom:22px;left:40px;right:14px;text-align:center;font:800 20px Arial;letter-spacing:3px;color:{t['auth']};z-index:2}}
"""
    painter.shot(page(css, f"<div class='book'><div class='spine'></div><div class='gloss'></div>{face}</div>"),
                 path, cw + 120, ch + 120)


def background_png(path, w=W, h=H, glow=(470, 540), r=760, tint=(1.0, 0.70, 0.12)):
    """black with a glow (the book's palette colour) behind the cover and a faint floor line."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx - glow[0]) / 1.25) ** 2 + (yy - glow[1]) ** 2) / r
    g = np.clip(1 - d, 0, 1) ** 2.2
    floor = np.exp(-((yy - h * 0.86) / (h * 0.05)) ** 2) * np.clip(1 - np.abs(xx - glow[0]) / (w * 0.6), 0, 1) * 0.35
    v = np.clip(g * 0.85 + floor, 0, 1)
    rgb = np.stack([v * 255 * tint[0], v * 255 * tint[1], v * 255 * tint[2]], -1) + 6
    Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).save(path)


def embers(out, seconds=10.0, n=55, seed=3, tint=None):
    """seamless loop of embers flying up-right, black background (screen-blended later).
    tint None = the old orange; else the book's glow tint (r, g, b multipliers)."""
    w, h = 960, 540
    rng = np.random.default_rng(seed)
    frames = int(seconds * FPS)
    x0, y0 = rng.uniform(0, w, n), rng.uniform(0, h, n)
    laps = rng.integers(1, 3, n)
    drift = rng.uniform(0.2, 0.6, n)           # rightward per upward unit
    size = rng.uniform(0.8, 2.4, n)
    bright = rng.uniform(0.4, 1.0, n)
    tw = rng.integers(1, 4, n)
    ph = rng.uniform(0, 2 * np.pi, n)
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                             "-r", str(FPS), "-i", "-", "-vf", f"scale={W}:{H}:flags=bicubic,format=yuv420p",
                             "-c:v", "libx264", "-crf", "20", "-preset", "fast", out], stdin=subprocess.PIPE)
    for f in range(frames):
        p = f / frames
        im = Image.new("RGB", (w, h))
        dr = ImageDraw.Draw(im)
        dy = laps * h * p
        ys = (y0 - dy) % h
        xs = (x0 + drift * dy * (w / h) * 0.6) % w
        b = bright * (0.55 + 0.45 * np.sin(2 * np.pi * tw * p + ph))
        for x, y, s, bb, dz in zip(xs, ys, size, b, drift):
            ln = 2 + 3 * s
            if tint is None:
                c = (int(255 * bb), int(140 * bb), int(40 * bb))
                core = (255, int(200 * bb), int(90 * bb))
            else:
                c = tuple(int(255 * bb * k) for k in tint)
                core = tuple(int(255 * min(1, 0.45 + 0.55 * k * bb)) for k in tint)
            dr.line([(x, y), (x - ln * dz, y + ln)], fill=c, width=max(1, int(s + 0.5)))
            dr.ellipse([x - s, y - s, x + s, y + s], fill=core)
        glow = np.asarray(im.filter(ImageFilter.GaussianBlur(5))).astype(np.float32)
        arr = np.asarray(im).astype(np.float32) * 0.9 + glow * 2.2
        proc.stdin.write(np.clip(arr, 0, 255).astype(np.uint8).tobytes())
    proc.stdin.close()
    proc.wait()


def caption_states(painter, chunks, outdir):
    """one transparent PNG per (chunk, words shown). Returns [(png, start, end)]."""
    x, y, w, h = CAP_BOX
    css = f"""body{{width:{w}px;height:{h}px;display:flex;align-items:center;justify-content:center}}
.c{{width:{w}px;text-align:center;font-family:{FONT};font-weight:700;font-size:90px;line-height:1.3;color:#fff;
 text-shadow:0 4px 14px rgba(0,0,0,.8)}}
.w{{display:inline-block;margin:0 9px}} .h{{background:#c3178f;border-radius:10px;padding:0 12px;margin:0 6px}}
.x{{visibility:hidden}}"""
    states = []
    for ci, ch in enumerate(chunks):
        for k in range(1, len(ch["words"]) + 1):
            spans = "".join(
                f"<span class='w{' h' if '*' in wd else ''}{' x' if j >= k else ''}'>{html.escape(clean(wd))}</span>"
                for j, (wd, a, b) in enumerate(ch["words"]))
            png = os.path.join(outdir, f"c{ci:04d}_{k:02d}.png")
            painter.shot(page(css, f"<div class='c'>{spans}</div>"), png, w, h)
            st = ch["words"][k - 1][1]
            en = ch["words"][k][1] if k < len(ch["words"]) else ch["end"]
            states.append((png, st, en))
    return states


def chunks_of(words_by_seg, seg_ends, maxc=44):
    """per segment: clauses (split at , । ? !) packed up to maxc chars; a long clause is cut into even parts."""
    L = lambda ws: sum(len(clean(w[0])) + 1 for w in ws)  # noqa: E731
    chunks = []
    for words, end in zip(words_by_seg, seg_ends):
        clauses, cur = [], []
        for wd in words:
            cur.append(wd)
            if re.search(r"[,।?!:]$", wd[0]):
                clauses.append(cur)
                cur = []
        if cur:
            clauses.append(cur)
        packed = []
        for cl in clauses:
            if packed and L(packed[-1]) + L(cl) <= maxc:
                packed[-1] = packed[-1] + cl
            elif L(cl) > maxc:
                k = math.ceil(L(cl) / maxc)
                per, part, acc = L(cl) / k, [], 0
                for wd in cl:
                    if part and acc >= per and len(packed) < 10 ** 6:
                        packed.append(part)
                        part, acc = [], 0
                    part.append(wd)
                    acc += len(clean(wd[0])) + 1
                packed.append(part)
            else:
                packed.append(cl)
        for p in packed:
            chunks.append({"words": p, "seg_end": end})
    for i, c in enumerate(chunks):
        last = i + 1 == len(chunks) or chunks[i + 1]["seg_end"] != c["seg_end"]
        nxt = chunks[i + 1]["words"][0][1] if i + 1 < len(chunks) else c["seg_end"] + 1.0
        c["end"] = min(nxt, c["seg_end"] + 0.3) if last else nxt
        c["end"] = max(c["end"], c["words"][-1][2])
    return chunks


# ---------------------------------------------------------------- build
def build(d):
    s = load(d)
    tmp = os.path.join(d, "tmp")
    capdir = os.path.join(tmp, "cap")
    os.makedirs(capdir, exist_ok=True)
    os.makedirs(os.path.join(d, "check"), exist_ok=True)

    # voice track + word times
    lead = 0.8
    parts, words_by_seg, seg_ends, t = [], [], [], lead
    parts_at = []
    for i, seg in enumerate(s["segments"], 1):
        a = decode(os.path.join(d, "voice", f"{i:02d}.mp3"))
        s0, s1 = speech_span(a)
        words_by_seg.append(word_times(seg["text"], t + s0, t + s1))
        if seg.get("part"):
            parts_at.append((seg["part"], 0.0 if not parts_at else t))
        seg_ends.append(t + s1)
        parts.append(a)
        t += a.size / SR + GAP
    total = round(t + 1.6, 2)
    n = int(total * SR)
    vo = np.zeros(n, np.float32)
    j = int(lead * SR)
    for a in parts:
        vo[j:j + a.size] += a
        j += a.size + int(GAP * SR)
    vo_path = os.path.join(tmp, "voice.wav")
    write_wav(vo_path, vo)

    mus_path = os.path.join(tmp, "music.wav")
    run([sys.executable, os.path.join(os.path.dirname(__file__), "soft_music.py"), mus_path, str(math.ceil(total) + 1)])
    mus = decode(mus_path)[:n]
    mus = np.pad(mus, (0, n - mus.size)) * (0.10 / max(np.abs(mus).max(), 1e-6))
    fade = np.minimum(1, np.minimum(np.arange(n) / SR / 1.0, (n - np.arange(n)) / SR / 1.5))
    mix = vo * 0.95 + mus * fade
    mix /= max(1.0, np.abs(mix).max() / 0.95)
    mix_path = os.path.join(tmp, "mix.wav")
    write_wav(mix_path, mix)

    # images
    painter = Painter()
    try:
        cover = os.path.join(tmp, "cover.png")
        cover_png(painter, s, cover)
        chunks = chunks_of(words_by_seg, seg_ends)
        states = caption_states(painter, chunks, capdir)
    finally:
        painter.close()
    t = theme_of(s)
    bg = os.path.join(tmp, "bg.png")
    background_png(bg, tint=t["glow"])
    themed = bool(s.get("cover_theme"))
    emb = os.path.join(tmp, f"embers_{t['palette']}.mp4" if themed else "embers.mp4")
    if not os.path.exists(emb):
        embers(emb, tint=t["glow"] if themed else None)
    blank = os.path.join(capdir, "blank.png")
    Image.new("RGBA", (CAP_BOX[2], CAP_BOX[3])).save(blank)

    # caption track as an ffconcat image sequence
    lst = os.path.join(capdir, "list.txt")
    with open(lst, "w", encoding="utf-8") as f:
        f.write("ffconcat version 1.0\n")
        cur = 0.0
        for png, st, en in states:
            if st > cur + 0.01:
                f.write(f"file '{os.path.abspath(blank)}'\nduration {st - cur:.3f}\n")
            f.write(f"file '{os.path.abspath(png)}'\nduration {max(en - st, 0.04):.3f}\n")
            cur = en
        f.write(f"file '{os.path.abspath(blank)}'\nduration {max(total - cur, 0.1):.3f}\n")
        f.write(f"file '{os.path.abspath(blank)}'\n")

    cx, cy = 470 - Image.open(cover).width // 2, 540 - Image.open(cover).height // 2 - 10
    wx, wy, ww, wh = WAVE_BOX
    x, y = CAP_BOX[:2]
    fc = (
        f"[0:v]format=gbrp[bg];"
        f"[1:v]format=gbrp[em];[bg][em]blend=all_mode=screen,format=rgb24[b1];"
        f"[2:v]format=rgba[cv];[b1][cv]overlay=x={cx}:y='{cy}+7*sin(t*0.9)':eval=frame[b2];"
        f"[4:a]volume=2,showwaves=s={ww}x{wh}:mode=cline:rate={FPS}:colors=white:scale=sqrt:draw=full,format=rgba,"
        f"colorchannelmixer=aa=0.9[wv];[b2][wv]overlay=x={wx}:y={wy}[b3];"
        f"[3:v]fps={FPS},format=rgba[cp];[b3][cp]overlay=x={x}:y={y}:format=auto,"
        f"fade=t=in:st=0:d=0.8,fade=t=out:st={total - 1.0:.2f}:d=1.0,format=yuv420p[v]"
    )
    out = os.path.join(d, "video.mp4")
    run(["ffmpeg", "-v", "error", "-y",
         "-loop", "1", "-framerate", str(FPS), "-i", bg,
         "-stream_loop", "-1", "-i", emb,
         "-loop", "1", "-framerate", str(FPS), "-i", cover,
         "-f", "concat", "-safe", "0", "-i", lst,
         "-i", vo_path, "-i", mix_path,
         "-filter_complex", fc, "-map", "[v]", "-map", "5:a", "-t", f"{total}",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", str(FPS),
         "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out])
    for k, tt in enumerate([1.5, total * 0.3, total * 0.55, total * 0.8]):
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{tt:.2f}", "-i", out, "-frames:v", "1", "-vf", "scale=960:-1",
             os.path.join(d, "check", f"frame_{k + 1}.jpg")])
    json.dump([c["words"] for c in chunks], open(os.path.join(tmp, "chunks.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=0)
    with open(os.path.join(d, "chapters.txt"), "w", encoding="utf-8") as f:
        for name, at in parts_at:
            f.write(f"{int(at // 60)}:{int(at % 60):02d} {name}\n")
    print(f"{out}: {duration(out):.1f}s, {len(chunks)} caption chunks, {len(states)} caption states")


def write_wav(path, a):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())


# ---------------------------------------------------------------- thumbnail
def repeat_check(d, t):
    """warn when this book's palette or art matches the 2 books before it (no look 3 books in a row)."""
    m = re.search(r"book-(\d+)", os.path.basename(os.path.normpath(d)))
    if not m:
        return
    n = int(m.group(1))
    root = os.path.dirname(os.path.normpath(d))
    prev = []
    for k in (n - 1, n - 2):
        for name in sorted(os.listdir(root)):
            sj = os.path.join(root, name, "script.json")
            if name.startswith(f"book-{k:02d}-") and "sample" not in name and os.path.exists(sj):
                prev.append(theme_of(json.load(open(sj, encoding="utf-8"))))
                break
    for key in ("palette", "art", "thumb"):
        if len(prev) == 2 and all(p[key] == t[key] for p in prev):
            print(f"WARNING: {key} '{t[key]}' would be used 3 books in a row: change cover_theme.{key}")


def fit_px(text, base, chars):
    """shrink a thumbnail line that is longer than `chars` letters."""
    n = len(text.replace(" ", "")) or 1
    return int(base * min(1.0, chars / n))


def thumb(d):
    s = load(d)
    t = theme_of(s)
    repeat_check(d, t)
    tmp = os.path.join(d, "tmp")
    os.makedirs(tmp, exist_ok=True)
    tw, th = 1280, 720
    bg = os.path.join(tmp, "thumb_bg.png")
    cover_left = t["thumb"] != "left"
    background_png(bg, tw, th, glow=(300 if cover_left else 980, 380), r=560, tint=t["glow"])
    painter = Painter()
    try:
        cover = os.path.join(tmp, "cover.png")
        cover_png(painter, s, cover)
        cv_src = f"file:///{os.path.abspath(cover).replace(os.sep, '/')}"
        bg_css = f"background:url('file:///{os.path.abspath(bg).replace(os.sep, '/')}')"
        lines = [html.escape(x) for x in s["thumb"]]
        if t["thumb"] == "classic":    # the old book #2-#5 look
            l1, l2, l3 = lines
            css = f"""body{{width:{tw}px;height:{th}px;position:relative;{bg_css}}}
.cv{{position:absolute;left:18px;top:105px;height:560px}}
.t{{position:absolute;left:520px;right:20px;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center;
 align-items:center;text-align:center;font-family:{FONT};font-weight:700;line-height:1.12;
 text-shadow:0 6px 18px rgba(0,0,0,.9)}}
.a{{font-size:124px;color:#ffe500}} .b{{font-size:84px;color:#fff;margin-top:14px}} .c{{font-size:84px;color:#3ee6ff;margin-top:22px}}"""
            body = (f"<img class='cv' src='{cv_src}'>"
                    f"<div class='t'><div class='a'>{l1}</div><div class='b'>{l2}</div><div class='c'>{l3}</div></div>")
        else:
            # big hook line with a thick outline, a white middle line, the last line in a coloured patti
            *top, last = lines
            a = top[0] if top else ""
            b = top[1] if len(top) > 1 else ""
            cv = "left:6px;transform:rotate(-5deg)" if cover_left else "right:6px;transform:rotate(5deg)"
            tx = "left:500px;right:30px" if cover_left else "left:44px;right:540px"
            css = f"""body{{width:{tw}px;height:{th}px;position:relative;{bg_css}}}
.cv{{position:absolute;top:70px;height:610px;{cv}}}
.t{{position:absolute;{tx};top:0;bottom:0;display:flex;flex-direction:column;justify-content:center;
 align-items:flex-start;font-family:{FONT};font-weight:800;line-height:1.08}}
.t>div{{white-space:nowrap}}
.o{{-webkit-text-stroke:12px #000;paint-order:stroke fill;text-shadow:0 8px 22px rgba(0,0,0,.85)}}
.a{{font-size:{fit_px(a, 140, 9)}px;color:{t['hl']}}}
.b{{font-size:{fit_px(b, 92, 11)}px;color:{t['mid']};margin-top:6px}}
.c{{font-size:{fit_px(last, 96, 10)}px;color:{t['box_ink']};background:{t['box']};padding:4px 30px 14px;margin-top:24px;
 border-radius:16px;transform:rotate(-2deg);box-shadow:0 12px 30px rgba(0,0,0,.6),0 0 0 6px rgba(0,0,0,.55)}}"""
            body = (f"<img class='cv' src='{cv_src}'><div class='t'>"
                    + (f"<div class='a o'>{a}</div>" if a else "")
                    + (f"<div class='b o'>{b}</div>" if b else "")
                    + f"<div class='c'>{last}</div></div>"
                    # shrink any line that is still wider than the text area, so every line stays on one row
                    + "<script>const T=document.querySelector('.t');for(const e of T.children){"
                      "let f=parseFloat(getComputedStyle(e).fontSize);"
                      "while(e.getBoundingClientRect().width>T.clientWidth-20&&f>40){f-=2;e.style.fontSize=f+'px'}}</script>")
        png = os.path.join(tmp, "thumb.png")
        painter.shot(page(css, body), png, tw, th, transparent=False)
    finally:
        painter.close()
    Image.open(png).convert("RGB").save(os.path.join(d, "thumbnail.jpg"), quality=92)
    print(os.path.join(d, "thumbnail.jpg"))


if __name__ == "__main__":
    {"voice": voice, "build": build, "thumb": thumb}[sys.argv[1]](sys.argv[2])
