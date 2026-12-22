import os, sys, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from build import src, F, FPS, B, R, run

W, H = 1080, 1920
BEBAS = B + '../bebas.ttf'
CYAN = (45, 205, 230)

# ---------- starfield background ----------
rng = np.random.default_rng(7)
def make_space():
    SW, SH = 1300, 2300
    y = np.linspace(0, 1, SH)[:, None]; x = np.linspace(0, 1, SW)[None, :]
    base = np.zeros((SH, SW, 3), np.float32)
    base[..., 0] = 6 + 10 * y; base[..., 1] = 10 + 14 * y; base[..., 2] = 24 + 26 * y
    def blob(cx, cy, r, col, a):
        d = np.exp(-(((x - cx) ** 2 + ((y - cy) * SH / SW) ** 2) / (2 * r * r)))
        for c in range(3): base[..., c] += d * col[c] * a
    blob(0.2, 0.25, 0.25, (40, 120, 200), 0.55); blob(0.85, 0.7, 0.3, (120, 50, 160), 0.45)
    blob(0.5, 0.95, 0.3, (30, 160, 190), 0.35)
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for _ in range(1400):
        sx, sy = rng.integers(0, SW), rng.integers(0, SH); b = int(rng.integers(90, 256)); r = rng.choice([0, 0, 0, 1, 1, 2])
        d.ellipse((sx - r, sy - r, sx + r, sy + r), fill=(b, b, min(255, b + 20)))
    # faint orbit rings
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    for k, rr in enumerate((520, 760, 1000)):
        od.ellipse((SW / 2 - rr, SH * 0.45 - rr * 0.42, SW / 2 + rr, SH * 0.45 + rr * 0.42), outline=(120, 220, 255, 38 - k * 8), width=3)
    img = Image.alpha_composite(img.convert('RGBA'), ov).convert('RGB')
    return img
SPACE = make_space()

def ease_back(p):
    c1 = 1.9; c3 = c1 + 1
    return 1 + c3 * (p - 1) ** 3 + c1 * (p - 1) ** 2

# ---------- polaroid cards ----------
CROPX = {'2fb551e6': 1.0, '7dd77061': 0.0}
def card(id_, long_side):
    im = ImageOps.exif_transpose(Image.open(src(id_))).convert('RGB')
    w, h = im.size
    ar = 4 / 5 if w < h else 4 / 3
    if w / h > ar:
        nw = round(h * ar); fx = CROPX.get(id_, 0.5); x0 = round((w - nw) * fx); im = im.crop((x0, 0, x0 + nw, h))
    else:
        nh = round(w / ar); y0 = (h - nh) // 3; im = im.crop((0, y0, w, y0 + nh))
    if ar < 1: cw, ch = round(long_side * ar), long_side
    else: cw, ch = long_side, round(long_side / ar)
    im = im.resize((cw, ch), Image.LANCZOS)
    bd = 14
    c = Image.new('RGBA', (cw + 2 * bd, ch + 2 * bd + 10), (250, 250, 247, 255))
    c.paste(im, (bd, bd))
    pad = 50
    out = Image.new('RGBA', (c.width + 2 * pad, c.height + 2 * pad), (0, 0, 0, 0))
    sm = Image.new('L', out.size, 0); ImageDraw.Draw(sm).rectangle((pad + 6, pad + 14, pad + c.width + 6, pad + c.height + 14), fill=150)
    sh = Image.new('RGBA', out.size, (0, 0, 0, 255)); sh.putalpha(sm.filter(ImageFilter.GaussianBlur(18)))
    out = Image.alpha_composite(out, sh); out.alpha_composite(c, (pad, pad))
    return out

LAYOUT = {
    2: [(330, 640, -6), (740, 960, 5)],
    3: [(320, 560, -6), (760, 720, 5), (480, 1060, -3)],
    4: [(310, 540, -7), (770, 600, 6), (320, 1060, 4), (770, 1090, -5)],
    5: [(300, 520, -7), (780, 560, 6), (540, 820, -2), (300, 1090, 5), (790, 1110, -6)],
}
SIZE = {2: 640, 3: 600, 4: 540, 5: 500}

def tag(text):
    f = ImageFont.truetype(BEBAS, 74)
    tw = f.getbbox(text)[2]
    im = Image.new('RGBA', (tw + 120, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, 109), 55, fill=(8, 18, 32, 215), outline=CYAN + (255,), width=4)
    d.ellipse((30, 42, 56, 68), fill=CYAN + (255,))
    d.text((76, 18), text, font=f, fill=(255, 255, 255, 255))
    return im

def rocket_sprite():
    s = Image.new('RGBA', (140, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    d.polygon([(70, 0), (110, 70), (30, 70)], fill=(235, 70, 60))                   # nose
    d.rounded_rectangle((30, 60, 110, 270), 18, fill=(245, 245, 245))                  # body
    d.ellipse((50, 110, 90, 150), fill=CYAN, outline=(30, 60, 90), width=6)           # window
    d.polygon([(30, 190), (0, 290), (30, 270)], fill=(235, 70, 60))                   # fins
    d.polygon([(110, 190), (140, 290), (110, 270)], fill=(235, 70, 60))
    d.rectangle((45, 270, 95, 290), fill=(90, 90, 100))
    return s
ROCKET = rocket_sprite()

def flame(k):
    f = Image.new('RGBA', (140, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(f)
    L = 150 + 40 * math.sin(k * 1.7) + 20 * math.sin(k * 3.1)
    d.polygon([(48, 0), (92, 0), (70, L)], fill=(255, 170, 40, 230))
    d.polygon([(58, 0), (82, 0), (70, L * 0.6)], fill=(255, 245, 200, 255))
    return f.filter(ImageFilter.GaussianBlur(3))

def draw_rocket(frame, t, dur, x0, y0, x1, y1, ang):
    p = min(1, max(0, t / dur)); p = p * p * (3 - 2 * p)
    x = x0 + (x1 - x0) * p; y = y0 + (y1 - y0) * p
    k = int(t * FPS)
    r = Image.new('RGBA', (140, 640), (0, 0, 0, 0)); r.alpha_composite(ROCKET, (0, 0)); r.alpha_composite(flame(k), (0, 288))
    r = r.resize((105, 480), Image.LANCZOS).rotate(ang, expand=True, resample=Image.BICUBIC)
    # smoke trail
    frame.alpha_composite(r, (int(x - r.width / 2), int(y - r.height / 2)))

def scene(idx, a, b, label, items, rocket=None):
    """items: list of (id, appear_time_abs). Renders p_{idx}.mp4 of exact length."""
    n = F(b) - F(a); cnt = len(items)
    cards = []
    for (id_, at), (cx, cy, rot) in zip(items, LAYOUT[cnt]):
        c = card(id_, SIZE[cnt]).rotate(rot, expand=True, resample=Image.BICUBIC)
        cards.append((c, cx, cy, at - a, rot))
    tg = tag(label)
    d = f'{B}cl{idx:02d}/'; os.makedirs(d, exist_ok=True)
    for k in range(n):
        t = k / FPS
        ox = int(40 + 60 * t / max(1, n / FPS)); oy = int(60 + 90 * t / max(1, n / FPS))
        fr = SPACE.crop((ox, oy, ox + W, oy + H)).convert('RGBA')
        # tag slides in
        tp = min(1, t / 0.3); tx = int((W - tg.width) / 2); ty = int(150 - 80 * (1 - ease_back(tp)) if tp < 1 else 150)
        tga = tg.copy(); tga.putalpha(tga.getchannel('A').point(lambda v: int(v * min(1, t / 0.15))))
        fr.alpha_composite(tga, (tx, max(0, ty)))
        for c, cx, cy, at, rot in cards:
            if t < at: continue
            p = min(1, (t - at) / 0.26)
            if p < 1:
                s = 1.45 - 0.45 * ease_back(p)
                cc = c.resize((max(1, round(c.width * s)), max(1, round(c.height * s))), Image.BILINEAR)
                al = min(1, (t - at) / 0.08)
                if al < 1: cc.putalpha(cc.getchannel('A').point(lambda v: int(v * al)))
            else:
                cc = c
            # gentle float
            fy = int(6 * math.sin((t - at) * 2.2 + cx))
            fr.alpha_composite(cc, (int(cx - cc.width / 2), int(cy - cc.height / 2 + fy)))
        if rocket and t >= rocket[0] - a:
            draw_rocket(fr, t - (rocket[0] - a), *rocket[1:])
        # slow push-in on whole frame
        z = 1 + 0.035 * t / (n / FPS)
        if z > 1.001:
            zw, zh = round(W / z), round(H / z)
            fr = fr.crop(((W - zw) // 2, (H - zh) // 2, (W - zw) // 2 + zw, (H - zh) // 2 + zh)).resize((W, H), Image.BILINEAR)
        fr.convert('RGB').save(f'{d}f_{k:04d}.jpg', quality=93)
    run(['ffmpeg', '-y', '-v', 'error', '-framerate', '30', '-i', f'{d}f_%04d.jpg', '-vf', 'format=yuv420p',
         '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', f'{B}c_{idx:02d}.mp4'])

def end_rocket(idx, a, b):
    """Talking shot with a little rocket launching across at the end."""
    n = F(b) - F(a); d = f'{B}er/'; os.makedirs(d, exist_ok=True)
    run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{F(a)/FPS:.4f}', '-i', R, '-frames:v', str(n), f'{d}bg_%04d.png'])
    for k in range(n):
        fr = Image.open(f'{d}bg_{k+1:04d}.png').convert('RGBA')
        draw_rocket(fr, k / FPS, n / FPS, 980, 2050, 760, -300, 12)
        fr.convert('RGB').save(f'{d}f_{k:04d}.jpg', quality=93)
    run(['ffmpeg', '-y', '-v', 'error', '-framerate', '30', '-i', f'{d}f_%04d.jpg', '-vf', 'format=yuv420p',
         '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', f'{B}c_{idx:02d}.mp4'])
