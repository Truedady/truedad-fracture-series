"""Split 2x3 skin sheets into cells, find the object bbox, save crops."""
import sys, json
import numpy as np
from PIL import Image

GEN = sys.argv[1]
OUT = sys.argv[2]
sheets = json.loads(sys.argv[3])  # {"sheet1.png": ["id1",...6]}


def find_lines(profile, n_expected, length):
    # dark separator lines: local minima of mean brightness near expected positions
    pos = []
    for k in range(1, n_expected + 1):
        c = int(length * k / (n_expected + 1))
        w = int(length * 0.06)
        seg = profile[c - w:c + w]
        pos.append(c - w + int(np.argmin(seg)))
    return pos


def bounds(lines, length):
    edges = [0] + lines + [length]
    return [(edges[i] + 8, edges[i + 1] - 8) for i in range(len(edges) - 1)]


for name, ids in sheets.items():
    im = Image.open(f"{GEN}/{name}").convert("RGB")
    a = np.asarray(im).astype(np.float32)
    g = a.mean(axis=2)
    H, W = g.shape
    xs = bounds(find_lines(g.mean(axis=0), 1, W), W)
    ys = bounds(find_lines(g.mean(axis=1), 2, H), H)
    k = 0
    for (y0, y1) in ys:
        for (x0, x1) in xs:
            cell = a[y0:y1, x0:x1]
            cg = cell.mean(axis=2)
            # background model: per-row median (vertical gradient)
            bg = np.median(cell, axis=1, keepdims=True)
            diff = np.abs(cell - bg).max(axis=2)
            sat = cell.max(axis=2) - cell.min(axis=2)
            mask = (diff > 28) | (sat > 40)
            # ignore outer 2% border
            m = mask.copy()
            bh, bw = m.shape
            m[: int(bh * .02)] = 0; m[-int(bh * .02):] = 0
            m[:, : int(bw * .01)] = 0; m[:, -int(bw * .01):] = 0
            rows = np.where(m.sum(axis=1) > bw * 0.004)[0]
            cols = np.where(m.sum(axis=0) > bh * 0.006)[0]
            by0, by1 = rows.min(), rows.max()
            bx0, bx1 = cols.min(), cols.max()
            Image.fromarray(cell.astype(np.uint8)).save(f"{OUT}/{ids[k]}_cell.png")
            meta = dict(bbox=[int(bx0), int(by0), int(bx1), int(by1)], size=[bw, bh])
            json.dump(meta, open(f"{OUT}/{ids[k]}_meta.json", "w"))
            print(ids[k], meta)
            k += 1
