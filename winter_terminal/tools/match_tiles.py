"""Place each new skin cutout in its tile with the same angle, size and position
as the original CS2 icon in that slot (measured from the original video)."""
import sys, math, json
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, '.')
from cutout import cutout
from make_tiles import bg

TW, TH = 552, 400
ids = ["m249", "m4a4", "ump45", "sawedoff", "fiveseven", "usps", "bizon", "deagle", "m4a1s", "mp7", "galil",
       "mp9", "ak47", "p250", "p90", "awp", "glock"]


def geom(alpha):
    ys, xs = np.nonzero(alpha > 128)
    pts = np.stack([xs, ys], 1).astype(np.float64)
    c = pts.mean(0)
    cov = np.cov((pts - c).T)
    w, v = np.linalg.eigh(cov)
    ax = v[:, 1]
    if ax[0] < 0:
        ax = -ax                      # major axis pointing right
    ang = math.degrees(math.atan2(ax[1], ax[0]))
    proj = (pts - c) @ ax
    length = np.percentile(proj, 99.5) - np.percentile(proj, 0.5)
    return c, ang, length


ANG = {'m249': 27, 'mp7': 26, 'deagle': 29, 'awp': 21}
SCL = {'fiveseven': 0.85, 'deagle': 0.86, 'm249': 0.88}
meta = {}
for i in ids:
    o = Image.open(f'orig_tiles/{i}.png').convert('RGB')
    o = o.crop((6, 4, TW - 6, TH - 4)).resize((TW, TH))
    oc = cutout(o, sat_t=30, grad_t=4.0)
    # cutout() trims; recover its offset by matching bbox in the untrimmed mask
    full = np.zeros((TH, TW), np.uint8)
    # redo without trim to keep coordinates
    import cutout as C
    trim = C.trim
    C.trim = lambda x: x
    oc_full = cutout(o, sat_t=30, grad_t=4.0)
    C.trim = trim
    oa = np.asarray(oc_full)[..., 3]
    c0, a0, l0 = geom(oa)

    n = Image.open(f'cut/{i}.png').convert('RGBA')
    na = np.asarray(n)[..., 3]
    c1, a1, l1 = geom(na)
    s = l0 / l1 * SCL.get(i, 1.0)
    rot = ANG.get(i, a0) - a1                      # degrees, image coords (y down)
    # scale, then rotate around centroid, then translate centroid to c0
    n2 = n.resize((max(1, int(n.width * s)), max(1, int(n.height * s))), Image.LANCZOS)
    c1s = c1 * s
    big = Image.new('RGBA', (n2.width * 3, n2.height * 3), (0, 0, 0, 0))
    off = np.array([n2.width, n2.height])
    big.paste(n2, tuple(off))
    piv = off + c1s
    big = big.rotate(-rot, resample=Image.BICUBIC, center=tuple(piv))
    tile = bg(TW, TH).convert('RGBA')
    dx, dy = (c0 - piv).round().astype(int)
    lay = Image.new('RGBA', (TW, TH), (0, 0, 0, 0))
    lay.alpha_composite(big, dest=(0, 0), source=(-dx, -dy) if dx < 0 or dy < 0 else (0, 0)) if False else None
    lay = Image.new('RGBA', (TW, TH), (0, 0, 0, 0))
    lay.paste(big, (int(dx), int(dy)), big)
    sh = Image.new('RGBA', (TW, TH), (0, 0, 0, 0))
    sh.putalpha(lay.split()[3].point(lambda v: int(v * 0.45)))
    sh = sh.transform((TW, TH), Image.AFFINE, (1, 0, -3, 0, 1, -10)).filter(ImageFilter.GaussianBlur(5))
    tile.alpha_composite(sh)
    tile.alpha_composite(lay)
    tile.convert('RGB').save(f'thumbs/{i}.png')
    meta[i] = dict(orig_angle=round(a0, 1), new_angle=round(a1, 1), scale=round(s, 3), center=[round(c0[0]), round(c0[1])])
    print(i, meta[i])
json.dump(meta, open('thumbs/_match.json', 'w'), indent=1)

g = Image.new('RGB', (6 * 560, 6 * 205), (20, 22, 28))
for k, i in enumerate(ids):
    r, c = divmod(k, 6)
    g.paste(Image.open(f'orig_tiles/{i}.png').resize((276, 200)), (c * 560, r * 410))
    g.paste(Image.open(f'thumbs/{i}.png').resize((276, 200)), (c * 560 + 280, r * 410))
g.save('thumbs/_compare.png')
