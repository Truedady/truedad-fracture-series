"""Cut items out of smooth neutral backgrounds -> RGBA PNG trimmed to content."""
import sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage


def cutout(im, sat_t=24, grad_t=5.0, dist_t=26):
    if im.mode == "RGBA":
        a = np.asarray(im)
        alpha = a[..., 3]
        rgba = Image.fromarray(a)
        return trim(rgba)
    rgb = np.asarray(im.convert("RGB")).astype(np.float32)
    H, W, _ = rgb.shape
    g = np.asarray(im.convert("L").filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)
    gy, gx = np.gradient(g)
    G = np.hypot(gx, gy)
    sat = rgb.max(2) - rgb.min(2)
    cand = (sat < sat_t) & (G < grad_t)
    lab, n = ndimage.label(cand)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    # background colour model: smooth fill from known background
    est = rgb.copy()
    w = bg.astype(np.float32)
    k = 101
    num = np.stack([ndimage.uniform_filter(rgb[..., c] * w, k) for c in range(3)], -1)
    den = ndimage.uniform_filter(w, k)[..., None] + 1e-6
    est = num / den
    # enclosed holes that look like background (thumbholes, trigger guards)
    d = np.abs(rgb - est).max(2)
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if i in border or sl is None:
            continue
        sel = lab[sl] == i
        if sel.sum() < 150:
            continue
        if np.median(d[sl][sel]) < dist_t:
            bg[sl] |= sel
    fg = ~bg
    fg = ndimage.binary_opening(fg, iterations=2)
    lab2, n2 = ndimage.label(fg)
    if n2:
        sizes = ndimage.sum(fg, lab2, range(1, n2 + 1))
        keep = [i + 1 for i, s in enumerate(sizes) if s > max(1500, sizes.max() * 0.01)]
        fg = np.isin(lab2, keep)
    fg = ndimage.binary_fill_holes(fg) & ~(bg & ~ndimage.binary_fill_holes(fg) == 0) if False else fg
    alpha = Image.fromarray((fg * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.9))
    out = im.convert("RGB").copy()
    out.putalpha(alpha)
    return trim(out)


def trim(rgba):
    a = np.asarray(rgba)[..., 3]
    ys, xs = np.where(a > 20)
    return rgba.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    cutout(Image.open(src)).save(dst)
