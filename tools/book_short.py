"""Vertical promo Short (1080x1920) cut from a book-summary video made by book_video.py.

    python tools/book_short.py DIR NAME FIRST_SEG LAST_SEG "hook line 1|hook line 2" "cta line"

Takes segments FIRST..LAST (1-based, as in script.json) of DIR/video.mp4 and stacks:
hook text (top), the book cover (cropped from the video), the live captions + waveform (cropped),
and a CTA at the bottom. -> DIR/shorts/NAME.mp4 (+ NAME.jpg check frame).
"""
import html
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from book_video import FONT, GAP, Painter, load, page, theme_of  # noqa: E402
from story_video import duration  # noqa: E402

W, H = 1080, 1920


def seg_times(d, first, last):
    s = load(d)
    t = 0.8
    a = b = None
    for i in range(1, len(s["segments"]) + 1):
        dur = duration(os.path.join(d, "voice", f"{i:02d}.mp3"))
        if i == first:
            a = t
        if i == last:
            b = t + dur
        t += dur + GAP
    return a, b


def main(d, name, first, last, hook, cta):
    out = os.path.join(d, "shorts")
    os.makedirs(out, exist_ok=True)
    a, b = seg_times(d, int(first), int(last))
    a, b = max(0, a - 0.25), b + 0.6
    h1, h2 = (html.escape(x) for x in hook.split("|"))
    # colours follow the book's cover_theme (rule 6 Dec 2026); old books keep the yellow look
    s = load(d)
    if s.get("cover_theme"):
        t = theme_of(s)
        hc, cbg, cink = t["hl"], t["box"], t["box_ink"]
    else:
        hc, cbg, cink = "#ffe500", "#ffe500", "#111"
    ov = os.path.join(out, f"{name}_ov.png")
    css = f"""body{{width:{W}px;height:{H}px;position:relative;font-family:{FONT};font-weight:700;text-align:center}}
.h{{position:absolute;left:40px;right:40px;top:70px;line-height:1.15;text-shadow:0 6px 18px rgba(0,0,0,.9)}}
.a{{font-size:86px;color:{hc}}} .b{{font-size:64px;color:#fff;margin-top:10px}}
.c{{position:absolute;left:90px;right:90px;bottom:150px;font-size:46px;color:{cink};background:{cbg};border-radius:60px;padding:22px 30px}}"""
    body = f"<div class='h'><div class='a'>{h1}</div><div class='b'>{h2}</div></div><div class='c'>{html.escape(cta)}</div>"
    p = Painter()
    try:
        p.shot(page(css, body), ov, W, H, transparent=True)
    finally:
        p.close()
    mp4 = os.path.join(out, f"{name}.mp4")
    # cover: x 200..800, y 120..920 of the 1920x1080 frame; captions box: x 960..1900, y 250..790; wave: x 1320..1760, y 915..1035
    # a book with animated panels (book_panels.py) needs the whole 680x860 panel, not only the cover
    left = "crop=680:860:130:95,scale=538:680" if os.path.exists(os.path.join(d, "panels.json")) else "crop=600:800:200:120,scale=510:680"
    fc = ("[0:v]split=3[v1][v2][v3];"
          f"[v1]{left},colorlevels=rimin=0.1:gimin=0.1:bimin=0.1[cov];"
          "[v2]crop=940:540:960:250,scale=1040:598,colorlevels=rimin=0.3:gimin=0.3:bimin=0.3[cap];"
          "[v3]crop=440:120:1320:915,colorlevels=rimin=0.3:gimin=0.3:bimin=0.3[wav];"
          f"color=c=0x060606:s={W}x{H}:r=30[bg];"
          "[bg][cov]overlay=(W-w)/2:300:shortest=1[x1];"
          "[x1][cap]overlay=20:1000[x2];"
          "[x2][wav]overlay=(W-w)/2:1470[x3];"
          "[x3][1:v]overlay=0:0,format=yuv420p[v]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.2f}", "-to", f"{b:.2f}", "-i", os.path.join(d, "video.mp4"),
                    "-i", ov, "-filter_complex", fc, "-map", "[v]", "-map", "0:a",
                    "-af", "afade=t=out:st=%.2f:d=0.5" % (b - a - 0.5),
                    "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-c:a", "aac", "-b:a", "160k",
                    "-movflags", "+faststart", mp4], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{(b - a) * 0.6:.2f}", "-i", mp4, "-frames:v", "1",
                    "-vf", "scale=540:-1", os.path.join(out, f"{name}.jpg")], check=True)
    print(mp4, f"{b - a:.1f}s")


if __name__ == "__main__":
    main(*sys.argv[1:7])
