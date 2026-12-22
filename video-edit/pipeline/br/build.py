import subprocess, os, json, sys
from PIL import Image, ImageFilter, ImageDraw, ImageOps
U = '/root/.claude/uploads/fc32da69-0f1b-57bf-beb2-e2b66ec9ddf6/'
E = '/tmp/claude-0/s/606798749270/scratchpad/edit/'
B = E + 'br/'
FPS = 30
TOTAL = 2451
R = B + 'R.mp4'  # relit talking base, no captions

def F(t): return int(round(t * FPS))
def run(c): subprocess.run(c, check=True)

# (start, end, kind, source, extra)  kind: photo | video(in-point) | logo
EDL = [
    (7.7, 9.6, 'video', '287a8c53', 3.1),   # "for the IAC 2026" - main stage selfie
    (12.4, 13.5, 'video', '782c42c7', 2.0), # "having to see all"
    (13.5, 14.9, 'video', 'dca67367', 1.5), # "different abstracts"
    (14.9, 16.1, 'photo', '006663fd', None),# "the projects" Korea pavilion
    (16.1, 17.3, 'photo', 'c74a229d', None),# Roketsan
    (17.3, 18.6, 'photo', 'ebc69aa6', None),# hands-on table
    (18.6, 20.0, 'video', 'a5f18550', 3.6), # "senior leaders" keynote
    (20.0, 21.6, 'photo', '839e3ba5', None),# "fueled my" JWST wall
    (21.6, 23.0, 'photo', '7dd77061', None),# "passion" NASA
    (23.0, 24.1, 'photo', 'ee8ac003', None),# "aeronautical" Artemis
    (24.1, 25.4, 'photo', '2fb551e6', None),# "astronautical engineering" satellite
    (30.4, 32.0, 'photo', '436eb3a0', None),# "networking / having that" group selfie
    (32.0, 33.5, 'photo', 'bc730f4d', None),# "face-to-face interaction"
    (33.5, 34.4, 'photo', '7781f123', None),# "engineers"
    (34.4, 35.3, 'photo', 'b357b678', None),# "experts"
    (35.3, 36.4, 'photo', '7e621a7f', None),# "astronauts"
    (36.4, 37.6, 'photo', '8906a027', None),
    (37.6, 38.7, 'photo', '6514d47e', None),
    (38.7, 39.6, 'photo', '55ce650f', None),
    (41.4, 42.6, 'logo', 'e71f6899', None), # TÜBİTAK
    (42.6, 45.0, 'logo', '12ddad9a', None), # T3
    (45.0, 48.0, 'logo', '4c87e865', None), # IAF
    (51.0, 52.8, 'photo', '30ef2528', None),# "honor to work with them" podium
    (54.7, 55.8, 'photo', '9f7826b4', None),# "thank all the students"
    (55.8, 56.8, 'photo', '84762bb2', None),# "peers"
    (56.8, 57.4, 'photo', 'cd3f2fcf', None),
    (57.4, 58.6, 'photo', '97c6b292', None),# "professors"
    (58.6, 60.4, 'video', '474f6475', 1.2), # "helped my journey" walking with friend
    (64.3, 66.4, 'video', '259b03c6', 9.0), # "come back next year" keynote hall
    (67.2, 68.6, 'photo', 'e7f7f26c', None),# "aerospace" aselsan
    (72.0, 74.0, 'photo', 'b4f158de', None),# "recommend you to come" pointing
    (74.0, 76.0, 'photo', '7b388b3e', None),# "see you there"
    (76.0, 77.7, 'photo', 'fdd46ed0', None),# "my friends"
]

def src(id_):
    return U + [f for f in os.listdir(U) if f.startswith(id_)][0]

ZOOM={'fdd46ed0':1.08,'436eb3a0':1.12,'7b388b3e':1.12,'2fb551e6':1.2,'89692240':1.25,'0e8e1fce':1.12}
def still(id_, out):
    """2160x3840 composite: portrait -> cover crop, landscape -> fit over blurred copy."""
    im = ImageOps.exif_transpose(Image.open(src(id_))).convert('RGB')
    W, H = 2160, 3840
    w, h = im.size
    if w / h <= 0.8 and id_ not in ('97c6b292',):
        s = max(W / w, H / h); im2 = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
        x = 0 if id_ == '7dd77061' else (im2.width - W) // 2; y = (im2.height - H) // 2
        im2.crop((x, y, x + W, y + H)).save(out, quality=95)
    else:
        s = max(W / w, H / h); bg = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
        x = (bg.width - W) // 2; bg = bg.crop((x, 0, x + W, H)).filter(ImageFilter.GaussianBlur(60))
        bg = Image.blend(bg, Image.new('RGB', (W, H), (0, 0, 0)), 0.35)
        zf = ZOOM.get(id_, 1.0 if w / h <= 0.8 else 1.35)
        fw = round(W * zf); fh = round(h * fw / w)
        fg = im.resize((fw, fh), Image.LANCZOS)
        if id_ == '2fb551e6': x0 = fw - W          # keep his face on the right
        else: x0 = (fw - W) // 2
        fg = fg.crop((x0, 0, x0 + W, fh))
        bg.paste(fg, (0, (H - fh) // 2)); bg.save(out, quality=95)

def piece_photo(i, a, b, id_):
    n = F(b) - F(a); png = f'{B}s_{i:02d}.jpg'; still(id_, png)
    z = f"1+0.07*on/{n}"
    run(['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-framerate', '30', '-i', png, '-vf',
         f"zoompan=z='{z}':d=1:s=1080x1920:fps=30:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)',setsar=1,format=yuv420p",
         '-frames:v', str(n), '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', f'{B}p_{i:02d}.mp4'])

def piece_video(i, a, b, id_, inp):
    n = F(b) - F(a)
    run(['ffmpeg', '-y', '-v', 'error', '-ss', str(inp), '-i', src(id_), '-an', '-vf',
         'fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,eq=saturation=1.05,setsar=1,format=yuv420p',
         '-frames:v', str(n), '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', f'{B}p_{i:02d}.mp4'])

def piece_logo(i, a, b, id_):
    """Blurred live talking shot behind a white card holding the logo, popping in."""
    n = F(b) - F(a); d = f'{B}lg{i:02d}/'; os.makedirs(d, exist_ok=True)
    run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{F(a)/FPS:.4f}', '-i', R, '-frames:v', str(n),
         '-vf', 'scale=540:960', f'{d}bg_%04d.png'])
    logo = ImageOps.exif_transpose(Image.open(src(id_))).convert('RGB')
    # trim white margins
    g = ImageOps.invert(logo.convert('L')).point(lambda v: 255 if v > 18 else 0)
    bb = g.getbbox(); logo = logo.crop(bb)
    CW = 860; pad = 70
    lw = CW - 2 * pad; lh = round(logo.height * lw / logo.width)
    if lh > 760: lh = 760; lw = round(logo.width * lh / logo.height)
    logo = logo.resize((lw, lh), Image.LANCZOS)
    CH = lh + 2 * pad
    card = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
    m = Image.new('L', (CW, CH), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, CW - 1, CH - 1), 48, fill=255)
    card.paste(Image.new('RGBA', (CW, CH), (255, 255, 255, 255)), (0, 0), m)
    card.paste(logo, ((CW - lw) // 2, pad))
    sh = Image.new('RGBA', (CW + 120, CH + 120), (0, 0, 0, 0))
    sm = Image.new('L', sh.size, 0); ImageDraw.Draw(sm).rounded_rectangle((60, 75, CW + 59, CH + 74), 48, fill=150)
    sh.putalpha(sm.filter(ImageFilter.GaussianBlur(28)))
    for k in range(n):
        bg = Image.open(f'{d}bg_{k+1:04d}.png').convert('RGB').filter(ImageFilter.GaussianBlur(14)).resize((1080, 1920), Image.BILINEAR)
        bg = Image.blend(bg, Image.new('RGB', bg.size, (236, 242, 245)), 0.30)
        t = k / FPS
        p = min(1, t / 0.28); s = 1 + 0.10 * (1 - p) ** 2 - 0.10 * (1 - p)  # small overshoot
        s = 0.82 + 0.18 * (1 - (1 - p) ** 3) + 0.04 * (p * (1 - p)) * 4
        s *= 1 + 0.03 * t / (n / FPS)                                          # slow push
        a_ = min(1, t / 0.12)
        cw, ch = round(CW * s), round(CH * s)
        c = card.resize((cw, ch), Image.LANCZOS); shd = sh.resize((round(sh.width * s), round(sh.height * s)), Image.LANCZOS)
        if a_ < 1:
            c.putalpha(c.getchannel('A').point(lambda v: int(v * a_))); shd.putalpha(shd.getchannel('A').point(lambda v: int(v * a_)))
        cx, cy = 540, 760
        bg.paste(shd, (cx - shd.width // 2, cy - shd.height // 2 + 10), shd)
        bg.paste(c, (cx - cw // 2, cy - ch // 2), c)
        bg.save(f'{d}f_{k:04d}.png')
    run(['ffmpeg', '-y', '-v', 'error', '-framerate', '30', '-i', f'{d}f_%04d.png', '-vf', 'format=yuv420p',
         '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', f'{B}p_{i:02d}.mp4'])

if __name__ == '__main__':
    only = sys.argv[1:]
    for i, (a, b, k, id_, x) in enumerate(EDL):
        if only and str(i) not in only: continue
        if k == 'photo': piece_photo(i, a, b, id_)
        elif k == 'video': piece_video(i, a, b, id_, x)
        else: piece_logo(i, a, b, id_)
        print(i, k, id_, F(b) - F(a), flush=True)
