"""Jitter-free version: static clean scene (temporal median of the Flow video)
+ procedural 60 fps ambience (twinkling lights, snowfall, cocoa steam)
+ exact winter UI + cursor from the original recording.

usage: python3 composite_static.py SCENE.png LIGHTS.json ORIGINAL.mp4 OUT.mp4 LAYERS_DIR
"""
import sys, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

scene_p, lights_p, orig, out, L = sys.argv[1:6]
W, H, FPS = 2560, 1440, 60
FR = W * H * 3
rng = np.random.default_rng(7)

scene = np.asarray(Image.open(scene_p).convert("RGB").resize((W, H))).astype(np.float32)
full = np.asarray(Image.open(f"{L}/full.png").convert("RGB")).astype(np.float32)
header = Image.open(f"{L}/header.png").convert("RGBA")

PANEL_Y = int(666 * 1.28)
panel_alpha = np.clip((np.arange(H) - PANEL_Y) / 14, 0, 1)[:, None, None].astype(np.float32)
HX0, HY0, HX1, HY1 = int(560 * 1.28), int(40 * 1.28), int(1440 * 1.28), int(190 * 1.28)
hb = Image.new("L", (W, H), 0); hb.paste(255, (HX0, HY0, HX1, HY1))
hb = np.asarray(hb.filter(ImageFilter.GaussianBlur(28))).astype(np.float32)[..., None] / 255.0

# --- static part: header glass computed once on the static scene
glass = np.asarray(Image.fromarray(scene.astype(np.uint8)).filter(ImageFilter.GaussianBlur(45))).astype(np.float32) * 0.42

# --- twinkling lights: soft glow masks around each bulb
lights = [l for l in json.load(open(lights_p))
          if l[1] < 460 and not (1060 < l[0] < 1380 and 370 < l[1] < 490) and not (640 < l[0] < 740 and 350 < l[1] < 420)]
yy, xx = np.mgrid[0:H, 0:W]
glows = []
for (x, y, s) in lights:
    r = max(14, s * 1.6)
    y0, y1, x0, x1 = max(0, int(y - 3 * r)), min(H, int(y + 3 * r)), max(0, int(x - 3 * r)), min(W, int(x + 3 * r))
    g = np.exp(-(((xx[y0:y1, x0:x1] - x) ** 2 + (yy[y0:y1, x0:x1] - y) ** 2) / (2 * r * r)))[..., None].astype(np.float32)
    glows.append((y0, y1, x0, x1, g, rng.uniform(0, 2 * math.pi), rng.uniform(0.6, 1.6)))
print("lights:", len(glows), flush=True)

# --- snowfall particles (scene area only)
N = 170
sx = rng.uniform(0, W, N); sy = rng.uniform(-50, PANEL_Y, N)
ssize = rng.uniform(1.2, 3.6, N); sspeed = ssize * rng.uniform(0.55, 0.85, N)  # px per frame
sphase = rng.uniform(0, 2 * math.pi, N); salpha = rng.uniform(0.35, 0.85, N)

# --- steam above cocoa mugs
mugs = [(290, 395), (1815, 295)]
steam = []
for mi, (mx, my) in enumerate(mugs):
    for k in range(26):
        steam.append([mi, rng.uniform(0, 1), rng.uniform(-28, 28), rng.uniform(0, 2 * math.pi)])
STEAM_LIFE = 3.2  # seconds


def scene_frame(t):
    img = scene.copy()
    for (y0, y1, x0, x1, g, ph, sp) in glows:
        k = 0.82 + 0.28 * (0.5 + 0.5 * math.sin(2 * math.pi * sp * t * 0.5 + ph))
        img[y0:y1, x0:x1] *= 1 + (k - 1) * g
    pil = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    # steam layer (per-mug crops for speed)
    for mi, (mx, my) in enumerate(mugs):
        ox, oy = mx - 200, my - 330
        st = Image.new("L", (400, 400), 0); d = ImageDraw.Draw(st)
        for smi, off, dx, ph in steam:
            if smi != mi:
                continue
            a = ((t / STEAM_LIFE) + off) % 1.0
            y = my - a * 230 - oy
            x = mx + dx * (1 + a) + 22 * math.sin(ph + a * 5 + t * 0.8) - ox
            r = 10 + a * 34
            alpha = int(70 * math.sin(math.pi * a) ** 1.5)
            d.ellipse((x - r, y - r, x + r, y + r), fill=alpha)
        st = st.filter(ImageFilter.GaussianBlur(16))
        pil.paste((235, 238, 245), (ox, oy), st)
    # snow
    sn = Image.new("L", (W, H), 0); d = ImageDraw.Draw(sn)
    f = t * FPS
    for i in range(N):
        y = (sy[i] + sspeed[i] * f) % (PANEL_Y + 60) - 50
        x = sx[i] + 18 * math.sin(sphase[i] + t * 0.9 + y * 0.004)
        r = ssize[i]
        d.ellipse((x - r, y - r, x + r, y + r), fill=int(255 * salpha[i]))
    sn = sn.filter(ImageFilter.GaussianBlur(0.8))
    pil.paste((255, 255, 255), (0, 0), sn)
    return np.asarray(pil).astype(np.float32)


def frames(path, vf):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf", vf, "-pix_fmt", "rgb24", "-f", "rawvideo", "-"],
                         stdout=subprocess.PIPE, bufsize=FR * 2)
    while True:
        b = p.stdout.read(FR)
        if len(b) < FR:
            return
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)


bg = np.median(np.stack([f.copy() for f in frames(orig, f"fps=4,scale={W}:{H}")]), axis=0).astype(np.int16)


def cursor_mask(fr):
    d = np.abs(fr.astype(np.int16) - bg).max(axis=2)
    lab, n = ndimage.label(ndimage.binary_dilation(d > 45, iterations=3))
    best = None
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if h > 80 or w > 70 or h < 10:
            continue
        sel = lab[sl] == i
        bright = ((fr[sl].min(axis=2) > 215) & sel).sum()
        strong = ((d[sl] > 110) & sel).sum()
        if bright < 15 or strong < 25:
            continue
        if best is None or bright > best[0]:
            best = (bright, i)
    return ndimage.binary_dilation(lab == best[1], iterations=1) if best else None


enc = subprocess.Popen([
    "ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-i", orig, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "16", "-preset", "medium",
    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", out], stdin=subprocess.PIPE)

n = 0
for o in frames(orig, f"scale={W}:{H}"):
    t = n / FPS
    base = scene_frame(t)
    base = base * (1 - hb) + glass * hb
    base = base * (1 - panel_alpha) + full * panel_alpha
    comp = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    comp.alpha_composite(header)
    arr = np.asarray(comp.convert("RGB")).copy()
    m = cursor_mask(o)
    if m is not None:
        arr[m] = o[m]
    enc.stdin.write(arr.tobytes())
    n += 1
    if n % 120 == 0:
        print(n, flush=True)
enc.stdin.close(); enc.wait()
print("done", n)
