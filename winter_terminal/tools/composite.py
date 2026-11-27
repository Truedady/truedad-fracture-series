"""Fix a Flow V2V result: keep its animated scene, overlay the exact winter UI,
and restore the mouse cursor from the original recording.

usage: python3 composite.py FLOW.mp4 ORIGINAL.mp4 OUT.mp4 LAYERS_DIR
"""
import sys, subprocess
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

flow, orig, out, L = sys.argv[1:5]
W, H, FPS = 2560, 1440, 60
FR = W * H * 3

full = np.asarray(Image.open(f"{L}/full.png").convert("RGB")).astype(np.float32)
header = Image.open(f"{L}/header.png").convert("RGBA")

PANEL_Y = int(666 * 1.28)            # bottom UI panel starts here
FEATHER = 14
panel_alpha = np.clip((np.arange(H) - PANEL_Y) / FEATHER, 0, 1)[:, None, None].astype(np.float32)

# header glass box (covers the old / garbled title text)
HX0, HY0, HX1, HY1 = int(560 * 1.28), int(40 * 1.28), int(1440 * 1.28), int(190 * 1.28)
hb = Image.new("L", (W, H), 0)
hb.paste(255, (HX0, HY0, HX1, HY1))
hb = np.asarray(hb.filter(ImageFilter.GaussianBlur(28))).astype(np.float32)[..., None] / 255.0


def reader(path, vf):
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-vf", vf, "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]
    return subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=FR * 2)


def frames(p):
    while True:
        b = p.stdout.read(FR)
        if len(b) < FR:
            return
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)


# pass 1: static background of the original (median of sampled frames)
samp = reader(orig, f"fps=4,scale={W}:{H}")
stack = [f.copy() for f in frames(samp)]
bg = np.median(np.stack(stack), axis=0).astype(np.int16)
del stack
print("median from samples ok", flush=True)


def cursor_mask(fr):
    d = np.abs(fr.astype(np.int16) - bg).max(axis=2)
    m = d > 45
    lab, n = ndimage.label(ndimage.binary_dilation(m, iterations=3))
    keep = np.zeros_like(m)
    best = None
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if h > 80 or w > 70 or h < 10:
            continue
        reg = fr[sl]
        bright = ((reg.min(axis=2) > 215) & (lab[sl] == i)).sum()
        strong = ((d[sl] > 110) & (lab[sl] == i)).sum()
        if bright < 15 or strong < 25:
            continue
        score = bright
        if best is None or score > best[0]:
            best = (score, i)
    if best:
        keep = ndimage.binary_dilation(lab == best[1], iterations=1)
    return keep


fr_o = frames(reader(orig, f"scale={W}:{H}"))
fr_f = frames(reader(flow, f"scale={W}:{H}:flags=lanczos,fps={FPS}"))
enc = subprocess.Popen([
    "ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-i", orig, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "16", "-preset", "medium",
    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", out], stdin=subprocess.PIPE)

last_f = None
n = 0
found = 0
for o in fr_o:
    f = next(fr_f, None)
    if f is None:
        f = last_f
    last_f = f
    img = Image.fromarray(f)
    # header: blurred dark glass + crisp new text
    blur = np.asarray(img.filter(ImageFilter.GaussianBlur(45))).astype(np.float32) * 0.42
    base = f.astype(np.float32)
    base = base * (1 - hb) + blur * hb
    # bottom UI panel from the exact render
    base = base * (1 - panel_alpha) + full * panel_alpha
    comp = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    comp.alpha_composite if False else None
    comp = comp.convert("RGBA")
    comp.alpha_composite(header)
    arr = np.asarray(comp.convert("RGB")).copy()
    # cursor from original
    m = cursor_mask(o)
    if m.any():
        found += 1
        arr[m] = o[m]
    enc.stdin.write(arr.tobytes())
    n += 1
    if n % 60 == 0:
        print(n, "frames, cursor found in", found, flush=True)
enc.stdin.close()
enc.wait()
print("done", n, "frames; cursor found in", found)
