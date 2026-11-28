"""Replace the AWP in the inspect video with the M249 | Northern Lights.
usage: python3 insp_render.py SRC.mp4 OUT.mp4 [preview]"""
import sys, subprocess
import numpy as np, cv2

src, out = sys.argv[1], sys.argv[2]
preview = 'preview' in sys.argv
fr = np.load('insp/frames.npy')
masks = np.load('insp/masks.npy')
Hs = np.load('insp/H.npy')
plate = cv2.imread('insp/plate.png')
T, H, W, _ = fr.shape

GUN = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3] == 'preview' else 'cut/m249.png'
gun = cv2.imread(GUN, cv2.IMREAD_UNCHANGED)  # BGRA
gh, gw = gun.shape[:2]

# --- colour grade: match the AWP's look in the scene vs its studio source
def core_mask(f):
    b, g, r = [f[..., i].astype(np.int16) for i in range(3)]
    m = ((r > b + 14) & (r > g + 14) & (r > 45)) | (f.min(2) > 175)
    m[:330] = 0; m[760:] = 0
    return m

scene_px = fr[0][core_mask(fr[0])].astype(np.float32)
srcawp = cv2.imread('../images/12.webp', cv2.IMREAD_UNCHANGED)
a = srcawp[..., 3] > 200
sb = srcawp[..., :3][a].astype(np.float32)
ratio = np.clip(scene_px.mean(0) / sb.mean(0), 0.6, 1.15)
print('grade ratio BGR', ratio.round(3))
g = gun[..., :3].astype(np.float32) * ratio
gun = np.dstack([np.clip(g, 0, 255).astype(np.uint8), gun[..., 3]])

# --- placement of the cutout on the frame-0 plane
import os
TARGET_W = int(os.environ.get('TW', 1060))
s = TARGET_W / gw
x0 = 896 - TARGET_W / 2
y0 = int(os.environ.get('Y0', 438))
P = np.array([[s, 0, x0], [0, s, y0], [0, 0, 1]], np.float64)

if preview:
    sel = [0, 110, 170, 226]
else:
    sel = range(T)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                            "-r", "24", "-i", "-", "-i", src, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264",
                            "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", out],
                           stdin=subprocess.PIPE)
prev = []
for t in sel:
    f = fr[t].copy()
    m = masks[t]
    soft = cv2.GaussianBlur(m.astype(np.float32), (31, 31), 0)[..., None]
    base = f * (1 - soft) + plate * soft
    M = Hs[t] @ P
    warped = cv2.warpPerspective(gun, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT)
    al = cv2.GaussianBlur(warped[..., 3].astype(np.float32) / 255.0, (3, 3), 0)[..., None]
    # contact shadow-free; slight ambient darkening at the bottom edge for depth
    comp = base * (1 - al) + warped[..., :3].astype(np.float32) * al
    comp = np.clip(comp, 0, 255).astype(np.uint8)
    if preview:
        prev.append(cv2.resize(comp, (960, 540)))
    else:
        enc.stdin.write(comp.tobytes())
if preview:
    cv2.imwrite('insp/preview.png', np.vstack([np.hstack(prev[:2]), np.hstack(prev[2:])]))
else:
    enc.stdin.close(); enc.wait()
print('ok')
