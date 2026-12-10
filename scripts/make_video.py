"""Видео из слайдов презентации. Без текста, кроме титульного слайда.
Запуск: .venv/bin/python scripts/make_video.py [--start N --end M] [--out file.mp4]
Нужны ffmpeg и node. Кадры собираются через Pillow, склейка с затуханием идёт потоком в ffmpeg."""
import json, subprocess, sys, os, argparse, tempfile, itertools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS, FADE = 1920, 1080, 25, 0.7
MARGIN, GAP = 24, 16
ap = argparse.ArgumentParser()
ap.add_argument("--start", type=int, default=1); ap.add_argument("--end", type=int, default=208)
ap.add_argument("--out", default=os.path.join(ROOT, "Yakutia_2026.mp4"))
ap.add_argument("--crf", default="20")
a = ap.parse_args()

tmp = tempfile.mkdtemp()
sj = os.path.join(tmp, "slides.json")
subprocess.run(["node", os.path.join(ROOT, "scripts/video_slides.js"), sj], check=True)
slides = json.load(open(sj))
trip = json.load(open(os.path.join(ROOT, "content.json")))

def load(p):
    return Image.open(os.path.join(ROOT, "site", p)).convert("RGB")

def best_rows(ars, cw, ch, gap):
    """Лучшее разбиение по порядку на ряды: возвращает (масштаб-площадь, ряды с прямоугольниками)."""
    n = len(ars); best = None
    for mask in range(1 << (n - 1)):
        rows, cur = [], [0]
        for i in range(1, n):
            if mask >> (i - 1) & 1: rows.append(cur); cur = [i]
            else: cur.append(i)
        rows.append(cur)
        hs = [(cw - gap * (len(r) - 1)) / sum(ars[i] for i in r) for r in rows]
        tot = sum(hs) + gap * (len(rows) - 1)
        s = min(1.0, ch / tot)
        area = sum(ars[i] * (hs[k] * s) ** 2 for k, r in enumerate(rows) for i in r)
        if best is None or area > best[0]: best = (area, rows, hs, s)
    return best

def layout(ars):
    n = len(ars)
    if n == 1:
        m = 0; cw, ch = W, H; a0 = ars[0]
        w = min(cw, ch * a0); h = w / a0
        return [((W - w) / 2, (H - h) / 2, w, h)]
    cw, ch = W - 2 * MARGIN, H - 2 * MARGIN
    r = best_rows(ars, cw, ch, GAP)
    # столбцы: то же в транспонированном виде
    c = best_rows([1 / x for x in ars], ch, cw, GAP)
    rects = [None] * n
    if r[0] >= c[0]:
        _, rows, hs, s = r
        tot = (sum(hs) + GAP * (len(rows) - 1)) * s
        y = (H - tot) / 2
        for k, row in enumerate(rows):
            h = hs[k] * s
            rw = sum(ars[i] * h for i in row) + GAP * (len(row) - 1)
            x = (W - rw) / 2
            for i in row:
                rects[i] = (x, y, ars[i] * h, h); x += ars[i] * h + GAP
            y += h + GAP
    else:
        _, cols, ws, s = c
        tot = (sum(ws) + GAP * (len(cols) - 1)) * s
        x = (W - tot) / 2
        for k, col in enumerate(cols):
            w = ws[k] * s
            ch_ = sum(w / ars[i] for i in col) + GAP * (len(col) - 1)
            y = (H - ch_) / 2
            for i in col:
                rects[i] = (x, y, w, w / ars[i]); y += w / ars[i] + GAP
            x += w + GAP
    return rects

def blurred_bg(im):
    b = im.copy(); b.thumbnail((480, 270)) if False else None
    sc = max(W / im.width, H / im.height)
    small = im.resize((max(1, int(im.width * sc / 4)), max(1, int(im.height * sc / 4))), Image.BILINEAR)
    l = (small.width - W // 4) // 2; t = (small.height - H // 4) // 2
    small = small.crop((l, t, l + W // 4, t + H // 4)).filter(ImageFilter.GaussianBlur(10))
    big = small.resize((W, H), Image.BICUBIC)
    return Image.eval(big, lambda v: int(v * 0.45))

def photo_frame(paths):
    ims = [load(p) for p in paths]
    ars = [im.width / im.height for im in ims]
    rects = layout(ars)
    big = max(range(len(ims)), key=lambda i: rects[i][2] * rects[i][3])
    canvas = blurred_bg(ims[big])
    for im, (x, y, w, h) in zip(ims, rects):
        canvas.paste(im.resize((max(1, round(w)), max(1, round(h))), Image.LANCZOS), (round(x), round(y)))
    return canvas

def cover_frame():
    bg = load("photos/%03d.webp" % trip["cover"])
    sc = max(W / bg.width, H / bg.height)
    bg = bg.resize((round(bg.width * sc), round(bg.height * sc)), Image.LANCZOS)
    l = (bg.width - W) // 2; t = (bg.height - H) // 2
    cv = Image.eval(bg.crop((l, t, l + W, t + H)), lambda v: int(v * 0.4))
    d = ImageDraw.Draw(cv)
    f1 = ImageFont.truetype("/System/Library/Fonts/Supplemental/Georgia Bold.ttf", 112)
    f2 = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 36)
    lines = trip["title"].split("\n")
    sub = trip["subtitle"].upper()
    lh = 128; total = lh * len(lines) + 40 + 44
    y = (H - total) / 2
    for ln in lines:
        w = d.textlength(ln, font=f1); d.text(((W - w) / 2, y), ln, font=f1, fill=(243, 239, 232)); y += lh
    y += 40
    # разрядка подзаголовка
    sp = 4
    sw = sum(d.textlength(c, font=f2) + sp for c in sub) - sp
    x = (W - sw) / 2
    for c in sub:
        d.text((x, y), c, font=f2, fill=(184, 178, 167)); x += d.textlength(c, font=f2) + sp
    return cv

def seconds(s, k):
    if k == 0: return 3
    if s["i"] == 2: return 5  # фото из 7 человек на скамейке
    imgs = s["imgs"]
    if any("map_" in p for p in imgs): return 5
    n = len(imgs)
    return 3 if n == 1 else 4 if n <= 3 else 5

sel = [s for s in slides if a.start <= s["i"] <= a.end and not (len(s["imgs"]) > 50)]
frames = []
for k, s in enumerate(sel):
    fr = cover_frame() if s["i"] == 1 else photo_frame(s["imgs"])
    p = os.path.join(tmp, "f%03d.jpg" % s["i"]); fr.save(p, quality=96); frames.append((p, seconds(s, 0 if s["i"] == 1 else 1)))
    print("frame", s["i"], len(s["imgs"]), frames[-1][1], flush=True)

ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-preset", "medium", "-crf", a.crf, "-pix_fmt", "yuv420p", "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
nf = int(FADE * FPS)
cur = np.asarray(Image.open(frames[0][0]))
total = 0
for k, (p, sec) in enumerate(frames):
    cur = np.asarray(Image.open(p))
    hold = int(sec * FPS) - (nf if k < len(frames) - 1 else 0)
    b = cur.tobytes()
    for _ in range(max(hold, 0)): ff.stdin.write(b)
    total += max(hold, 0)
    if k < len(frames) - 1:
        nxt = np.asarray(Image.open(frames[k + 1][0])).astype(np.float32); c32 = cur.astype(np.float32)
        for j in range(1, nf + 1):
            t = j / (nf + 1)
            ff.stdin.write((c32 * (1 - t) + nxt * t).astype(np.uint8).tobytes())
        total += nf
ff.stdin.close(); ff.wait()
print("done", a.out, "sec", total / FPS)
