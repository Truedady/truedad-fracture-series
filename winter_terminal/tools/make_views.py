"""4 product views from one side-view cutout: left, right (mirror),
and two 3/4 views made by a perspective yaw rotation of the side plane.
usage: python3 make_views.py CUTOUT.png OUT_DIR NAME"""
import sys, math
import numpy as np, cv2
from PIL import Image, ImageFilter, ImageOps

W, H = 1350, 745


def card(c):
    y = np.linspace(0, 1, H)[:, None]
    g = (255 - 10 * y ** 2).repeat(W, 1).astype(np.uint8)
    bg = Image.merge('RGBA', [Image.fromarray(g)] * 3 + [Image.new('L', (W, H), 255)])
    s = min(0.86 * W / c.width, 0.70 * H / c.height)
    c = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)
    x = (W - c.width) // 2; yy = int((H - c.height) * 0.42)
    a = c.split()[3]
    sh = Image.new('RGBA', c.size, (0, 0, 0, 0)); sh.putalpha(a.point(lambda v: int(v * 0.35)))
    sh = sh.resize((c.width, max(1, int(c.height * 0.18))))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); lay.paste(sh, (x, yy + c.height - int(c.height * 0.06)), sh)
    bg.alpha_composite(lay.filter(ImageFilter.GaussianBlur(18)))
    bg.alpha_composite(c, (x, yy))
    return bg.convert('RGB')


def yaw(c, deg, roll=0.0, f=2.2):
    """Rotate the side plane around the vertical axis (deg>0: muzzle/left end toward camera)."""
    a = np.asarray(c.convert('RGBA'))
    h, w = a.shape[:2]
    pad = int(w * 0.5)
    a = cv2.copyMakeBorder(a, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    H2, W2 = a.shape[:2]
    cx, cy = W2 / 2, H2 / 2
    th = math.radians(deg)
    F = f * w
    src_pts, dst_pts = [], []
    for (x, y) in [(pad, pad), (pad + w, pad), (pad + w, pad + h), (pad, pad + h)]:
        X, Y = x - cx, y - cy
        Xr, Zr = X * math.cos(th), -X * math.sin(th)   # left end (X<0) comes toward camera for deg>0
        u = F * Xr / (F + Zr); v = F * Y / (F + Zr)
        r = math.radians(roll)
        u, v = u * math.cos(r) - v * math.sin(r), u * math.sin(r) + v * math.cos(r)
        src_pts.append((x, y)); dst_pts.append((u + cx, v + cy))
    M = cv2.getPerspectiveTransform(np.float32(src_pts), np.float32(dst_pts))
    out = cv2.warpPerspective(a, M, (W2, H2), flags=cv2.INTER_LANCZOS4)
    # depth shading: the far end slightly darker
    xs = np.linspace(-1, 1, W2)[None, :]
    shade = 1 - 0.10 * np.clip(xs * np.sign(deg), 0, 1)
    rgb = out[..., :3].astype(np.float32) * shade[..., None]
    out = np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), out[..., 3]])
    im = Image.fromarray(out)
    al = np.asarray(im)[..., 3]
    ys, xs_ = np.nonzero(al > 20)
    return im.crop((xs_.min(), ys.min(), xs_.max() + 1, ys.max() + 1))



def save_views(views, O, NAME):
    cards = []
    for n, v in views.items():
        im = card(v); im.save(f'{O}/{NAME}_{n}.png'); cards.append(im)
    sheet = Image.new('RGB', (W * 2 + 14, H * 2 + 14), (200, 200, 200))
    for k, im in enumerate(cards):
        sheet.paste(im, ((k % 2) * (W + 14), (k // 2) * (H + 14)))
    sheet.save(f'{O}/{NAME}_все_ракурсы.png')
    return sheet


def standard(src):
    c = Image.open(src).convert('RGBA')
    return {
        '1_слева': c,
        '2_справа': ImageOps.mirror(c),
        '3_три_четверти_спереди': yaw(c, -38, roll=12),
        '4_три_четверти_сзади': yaw(c, 38, roll=-6),
    }


if __name__ == '__main__':
    src, O, NAME = sys.argv[1:4]
    save_views(standard(src), O, NAME).resize((W + 7, H + 7)).save('insp/views_preview.png')
    print('ok')
