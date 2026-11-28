import numpy as np, cv2
fr = np.load('insp/frames.npy')  # T,H,W,3 BGR
T, H, W, _ = fr.shape


def gun_mask(f):
    b, g, r = [f[..., i].astype(np.int16) for i in range(3)]
    red = (r > b + 14) & (r > g + 14) & (r > 45)
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    white = (f.min(2) > 175)
    m = (red | white).astype(np.uint8)
    m[:330] = 0; m[760:] = 0                       # gun lives in this band
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (61, 31)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    keep = np.zeros_like(m)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] > 1500:
            keep[lab == i] = 1
    keep = cv2.dilate(keep, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (75, 75)))
    return keep.astype(bool)


masks = np.stack([gun_mask(f) for f in fr])
np.save('insp/masks.npy', masks)
plate = fr[0].copy()
hole = np.zeros((H, W), bool)
idx = np.arange(0, T, 2)
for y0 in range(330, 760, 20):
    y1 = min(760, y0 + 20)
    sub = fr[idx, y0:y1].astype(np.float32)
    fs = ~masks[idx, y0:y1]
    sub[~fs] = np.nan
    med = np.nanmedian(sub, axis=0)
    hh = np.isnan(med[..., 0])
    plate[y0:y1] = np.nan_to_num(med).astype(np.uint8)
    hole[y0:y1] = hh
print('never-free pixels:', hole.sum())
plate = cv2.inpaint(plate, hole.astype(np.uint8) * 255, 9, cv2.INPAINT_TELEA)
cv2.imwrite('insp/plate.png', plate)
cv2.imwrite('insp/hole.png', hole.astype(np.uint8) * 255)
cv2.imwrite('insp/mask0.png', masks[0].astype(np.uint8) * 255)

# ---- pass 2: refine masks with difference to plate (catches dark metal parts)
for it in range(2):
    p1 = plate.astype(np.int16)
    for t in range(T):
        d = np.abs(fr[t].astype(np.int16) - p1).max(2) > 28
        d[:330] = 0; d[760:] = 0
        d = cv2.morphologyEx(d.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        d = cv2.dilate(d, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))).astype(bool)
        masks[t] |= d
    hole = np.zeros((H, W), bool)
    for y0 in range(330, 760, 20):
        y1 = min(760, y0 + 20)
        sub = fr[idx, y0:y1].astype(np.float32)
        fs = ~masks[idx, y0:y1]
        sub[~fs] = np.nan
        med = np.nanmedian(sub, axis=0)
        hole[y0:y1] = np.isnan(med[..., 0])
        plate[y0:y1] = np.where(np.isnan(med), plate[y0:y1], med).astype(np.uint8)
    print('pass', it, 'never-free', hole.sum())
    plate = cv2.inpaint(plate, hole.astype(np.uint8) * 255, 9, cv2.INPAINT_TELEA)
np.save('insp/masks.npy', masks)
cv2.imwrite('insp/plate.png', plate)
