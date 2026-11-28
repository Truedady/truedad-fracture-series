import numpy as np, cv2
fr = np.load('insp/frames.npy')
T, H, W, _ = fr.shape


def core_mask(f):
    b, g, r = [f[..., i].astype(np.int16) for i in range(3)]
    m = (((r > b + 14) & (r > g + 14) & (r > 45)) | (f.min(2) > 175)).astype(np.uint8)
    m[:330] = 0; m[760:] = 0
    return cv2.dilate(m, np.ones((9, 9), np.uint8))


orb = cv2.SIFT_create(nfeatures=4000)
g0 = cv2.cvtColor(fr[0], cv2.COLOR_BGR2GRAY)
k0, d0 = orb.detectAndCompute(g0, core_mask(fr[0]))
bf = cv2.BFMatcher(cv2.NORM_L2)
Hs = [np.eye(3)]
prevH = np.eye(3)
inl = []
for t in range(1, T):
    g = cv2.cvtColor(fr[t], cv2.COLOR_BGR2GRAY)
    k, d = orb.detectAndCompute(g, core_mask(fr[t]))
    m = bf.knnMatch(d0, d, k=2)
    good = [a for a, b in m if a.distance < 0.75 * b.distance]
    src = np.float32([k0[a.queryIdx].pt for a in good])
    dst = np.float32([k[a.trainIdx].pt for a in good])
    Hm, ok = cv2.findHomography(src, dst, cv2.RANSAC, 3.0)
    if Hm is None or ok.sum() < 25:
        Hm = prevH
    Hs.append(Hm); prevH = Hm
    inl.append(int(ok.sum()) if ok is not None else 0)
print('inliers min/median', min(inl), int(np.median(inl)))
Hs = np.array(Hs)

# smooth via corner trajectories of a reference quad around the gun
quad = np.float32([[200, 380], [1600, 380], [1600, 700], [200, 700]]).reshape(-1, 1, 2)
traj = np.array([cv2.perspectiveTransform(quad, h).reshape(-1) for h in Hs])  # T x 8
k = 7
pad = np.pad(traj, ((k, k), (0, 0)), mode='edge')
ker = np.ones(2 * k + 1) / (2 * k + 1)
sm = np.stack([np.convolve(pad[:, j], ker, mode='valid') for j in range(8)], 1)
Hsm = np.array([cv2.getPerspectiveTransform(quad.reshape(4, 2), s.reshape(4, 2).astype(np.float32)) for s in sm])
np.save('insp/H.npy', Hsm)
print('raw vs smooth max corner dev', np.abs(traj - sm).max())
# visual check: warp frame0 gun outline into a few frames
for t in [60, 140, 200, 226]:
    v = fr[t].copy()
    c = cv2.findContours(core_mask(fr[0]), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]
    for cc in c:
        if cv2.contourArea(cc) < 300: continue
        w = cv2.perspectiveTransform(cc.astype(np.float32), Hsm[t]).astype(np.int32)
        cv2.polylines(v, [w], True, (0, 255, 0), 2)
    cv2.imwrite(f'insp/trk_{t}.png', cv2.resize(v[300:800], (1280, 333)))
