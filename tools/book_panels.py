"""Animated chat-bubble panels for a book-summary video: for chosen parts they cover the book cover on the left,
timed to the voice; the live captions on the right stay as they are.

    python tools/book_panels.py DIR [preview]   # after book_video.py build -> DIR/video_panels.mp4 (+ check/panel_*.jpg)
                                                # preview = only the check images, no video
    python tools/book_panels.py DIR part K N    # only the panel clips n % N == K (run N of these side by side) ...
    python tools/book_panels.py DIR join        # ... then lay the finished clips over video.mp4

DIR/panels.json: [{"from": seg, "to": seg, "head": "title", "items": [
   {"at": "3|परवाह", "kind": "L" | "R" | "row" | "big" | "note", "who": "क", "tone": "hot|soft|plain", "text": "...",
    "flip_at": "9|इंतज़ार", "flip": "new text", "flip_tone": "soft"}]}]
"at" = segment number, optionally |word: the moment that word is spoken. Colours follow the book's cover_theme.
"""
import html
import json
import math
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from book_video import FONT, FPS, GAP, SR, Painter, clean, decode, load, page, speech_span, theme_of, word_times  # noqa: E402

PW, PH, PX, PY = 680, 860, 130, 95      # panel size and place in the 1920x1080 frame
HOT, HOT_INK = "#e5484d", "#ffffff"


def timeline(d, s):
    """start, end and word times of every segment, same clock as book_video.build."""
    t, out = 0.8, []
    for i, seg in enumerate(s["segments"], 1):
        a = decode(os.path.join(d, "voice", f"{i:02d}.mp3"))
        s0, s1 = speech_span(a)
        out.append((t, t + a.size / SR, word_times(seg["text"], t + s0, t + s1)))
        t += a.size / SR + GAP
    return out


def when(tl, ref):
    seg, _, word = str(ref).partition("|")
    st, _, words = tl[int(seg) - 1]
    if not word:
        return st
    hit = [w for w in words if word in clean(w[0])]
    assert hit, f"word '{word}' is not in segment {seg}"
    return hit[0][1]


def pop(x):
    """0..1 with a small overshoot."""
    x = min(max(x, 0), 1)
    return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2


def item_html(it, t, c):
    age = t - it["t"]
    flipped = it.get("ft") is not None and t >= it["ft"] + 0.55
    text = it["flip"] if flipped else it["text"]
    tone = it.get("flip_tone", "soft") if flipped else it.get("tone", "plain")
    bg, ink = {"hot": (HOT, HOT_INK), "soft": (c["a1"][1], c["a5"]), "plain": ("rgba(255,255,255,.13)", "#fff")}[tone]
    k = pop(age / 0.35) if age > 0 else 0
    op = min(max(age / 0.15, 0), 1)
    dx = 9 * math.sin(age * 55) * (1 - age / 0.45) if tone == "hot" and 0 < age < 0.45 else 0
    sy, strike = 1.0, 0.0
    if it.get("ft") is not None and t >= it["ft"]:
        u = t - it["ft"]
        if not flipped:
            strike = min(u / 0.3, 1)
            sy = 1 - min(max((u - 0.4) / 0.15, 0), 1)
        else:
            sy = pop((u - 0.55) / 0.3)
    kind, size = it["kind"], it.get("px", 42)
    line = f"<i style='width:{strike * 92:.0f}%'></i>" if strike else ""
    st = f"opacity:{op:.2f};transform:translateX({dx:.1f}px) scale({k:.3f},{k * max(sy, 0.02):.3f});"
    body = html.escape(text).replace("\n", "<br>")
    if kind == "big":
        return f"<div class='big' style='{st}color:{c['hl'] if tone != 'hot' else HOT};font-size:{it.get('px', 110)}px'>{body}{line}</div>"
    if kind == "note":
        return f"<div class='note' style='{st}font-size:{size}px'>{body}</div>"
    if kind == "row":
        return (f"<div class='row' style='{st}transform-origin:left;background:{bg};color:{ink};font-size:{size}px'>"
                f"<b>{html.escape(it.get('who', ''))}</b><span>{body}</span>{line}</div>")
    av = f"<div class='av' style='background:{c['a2']}'>{html.escape(it.get('who', ''))}</div>"
    bub = f"<div class='bub {kind}' style='background:{bg};color:{ink};font-size:{size}px'>{body}{line}</div>"
    return (f"<div class='msg {kind}' style='{st}transform-origin:{'left' if kind == 'L' else 'right'} bottom'>"
            f"{av + bub if kind == 'L' else bub + av}</div>")


def panel_html(p, t, c):
    css = f"""body{{width:{PW}px;height:{PH}px;font-family:{FONT};font-weight:700}}
.p{{position:absolute;inset:8px;border-radius:36px;background:linear-gradient(165deg,{c['bg'][1]},{c['bg'][2]} 70%);
 border:3px solid {c['a3']};padding:30px 30px;display:flex;flex-direction:column}}
.hd{{font-size:38px;color:{c['sub']};text-align:center;line-height:1.3;padding-bottom:18px;border-bottom:2px solid {c['a4']}}}
.in{{flex:1;display:flex;flex-direction:column;justify-content:space-evenly}}
.msg{{display:flex;align-items:flex-end;gap:14px}} .msg.R{{justify-content:flex-end}}
.av{{width:66px;height:66px;border-radius:50%;color:#fff;font-size:34px;display:flex;align-items:center;justify-content:center;flex:none}}
.bub{{position:relative;max-width:470px;padding:18px 26px 22px;line-height:1.32;border-radius:30px}}
.bub.L{{border-bottom-left-radius:6px}} .bub.R{{border-bottom-right-radius:6px}}
i{{position:absolute;left:4%;top:50%;height:7px;border-radius:4px;background:#fff;box-shadow:0 0 0 2px rgba(0,0,0,.35)}}
.big{{position:relative;text-align:center;line-height:1.2}} .note{{text-align:center;color:#fff;line-height:1.35}}
.row{{position:relative;display:flex;align-items:center;gap:20px;border-radius:24px;padding:16px 24px 20px;line-height:1.3}}
.row b{{font-size:1.15em;flex:none;min-width:44px;text-align:center}}"""
    return page(css, f"<div class='p'><div class='hd'>{html.escape(p['head'])}</div>"
                     f"<div class='in'>{''.join(item_html(i, t, c) for i in p['items'])}</div></div>")


def main(d, preview=False, part=None, join=False):
    s = load(d)
    c = theme_of(s)
    tl = timeline(d, s)
    panels = json.load(open(os.path.join(d, "panels.json"), encoding="utf-8"))
    tmp, chk = os.path.join(d, "tmp"), os.path.join(d, "check")
    os.makedirs(tmp, exist_ok=True)
    os.makedirs(chk, exist_ok=True)
    painter = Painter()
    painter.pg.set_viewport_size({"width": PW, "height": PH})
    movs, last_end = [], 0
    try:
        for n, p in enumerate(panels, 1):
            a, b = tl[p["from"] - 1][0] - 0.25, tl[p["to"] - 1][1] + 0.2
            a = max(a, last_end)
            last_end = b
            for it in p["items"]:
                it["t"] = when(tl, it["at"])
                it["ft"] = when(tl, it["flip_at"]) if it.get("flip_at") else None
                assert a - 0.3 <= it["t"] <= b and (it["ft"] is None or it["t"] < it["ft"] < b), f"panel {n}: {it}"

            def shot(t, **kw):
                painter.pg.set_content(panel_html(p, t, c))
                over = painter.pg.evaluate("(()=>{const e=document.querySelector('.in');return e.scrollHeight-e.clientHeight})()")
                if over > 2:
                    print(f"WARNING panel {n}: {over}px too tall")
                return painter.pg.screenshot(omit_background=True, **kw)
            if preview:
                flips = [i["ft"] for i in p["items"] if i["ft"]]
                shot((min(flips) if flips else b) - 0.05, path=os.path.join(chk, f"panel_{n:02d}a.png"))
                shot(b, path=os.path.join(chk, f"panel_{n:02d}b.png"))
                print(f"panel {n}: {a:.1f}-{b:.1f}s")
                continue
            mov = os.path.join(tmp, f"panel_{n:02d}.mov")
            if join or (part and n % part[1] != part[0]):     # clips rendered earlier by "part K N" runs
                assert part or os.path.exists(mov), f"{mov} is missing"
                movs.append((mov, a, b))
                continue
            ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-c:v", "png", "-framerate", str(FPS),
                                   "-i", "-", "-c:v", "qtrle", mov], stdin=subprocess.PIPE)
            prev, png = None, None
            for f in range(int((b - a) * FPS)):
                t = a + f / FPS
                key = "".join(item_html(i, t, c) for i in p["items"])
                # nothing moves once every pop/flip is over: reuse the frame
                if all(t - i["t"] > 0.5 or t < i["t"] for i in p["items"]) and \
                        all(i["ft"] is None or t < i["ft"] or t - i["ft"] > 1.0 for i in p["items"]):
                    key = "".join(f"{t > i['t']}{i['ft'] is not None and t > i['ft']}" for i in p["items"])
                if key != prev:
                    png, prev = shot(t), key
                ff.stdin.write(png)
            ff.stdin.close()
            assert ff.wait() == 0
            movs.append((mov, a, b))
            print(f"panel {n}/{len(panels)}: {a:.1f}-{b:.1f}s", flush=True)
    finally:
        painter.close()
    if preview or part:
        return
    cmd, fc, cur = ["ffmpeg", "-v", "error", "-y", "-i", os.path.join(d, "video.mp4")], [], "0:v"
    for k, (mov, a, b) in enumerate(movs, 1):
        cmd += ["-itsoffset", f"{a:.3f}", "-i", mov]
        fc.append(f"[{k}:v]format=rgba,fade=t=in:st={a:.3f}:d=0.35:alpha=1,fade=t=out:st={b - 0.35:.3f}:d=0.3:alpha=1[p{k}]")
        fc.append(f"[{cur}][p{k}]overlay={PX}:{PY}:eof_action=pass:enable='between(t,{a:.3f},{b:.3f})'[v{k}]")
        cur = f"v{k}"
    fc.append(f"[{cur}]format=yuv420p[v]")
    out = os.path.join(d, "video_panels.mp4")
    subprocess.run(cmd + ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-preset", "medium",
                          "-crf", "20", "-c:a", "copy", "-movflags", "+faststart", out], check=True)
    print(out)


if __name__ == "__main__":
    arg = sys.argv[2:]
    main(sys.argv[1], "preview" in arg, (int(arg[1]), int(arg[2])) if arg[:1] == ["part"] else None, "join" in arg)
