#!/usr/bin/env python3
# Made by Seif Hashish.
"""Makes a run of pictures calm: no crawling grain, no flicker, from few rays.

  python3 steady.py frames/hall near/hall frames/hall-calm [reach=3]

Every point is looked up in the pictures before and after it, where it truly was then: its distance and the place of the lens are known (blender/near.py wrote them). What agrees is averaged.
What moved by itself or was hidden does not agree and keeps its own picture. Reach: how many pictures to each side."""
import glob, json, os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates, minimum_filter, uniform_filter

def calm(frames, near, out, reach=3):
    F = sorted(int(os.path.basename(p)[:-4]) for p in glob.glob(frames + '/[0-9]*.png') if 'part' not in p); L = json.load(open(near + '/lens.json')); F = [f for f in F if str(f) in L]; os.makedirs(out, exist_ok=True); pics, far, grid = {}, {}, None; said = []
    def pic(f):
        if f not in pics: len(pics) > 2 * reach + 2 and pics.pop(min(pics)); pics[f] = np.asarray(Image.open(f'{frames}/{f:05d}.png').convert('RGB'), 'f4')
        return pics[f]
    def dist(f, size):
        if f not in far: len(far) > 2 * reach + 2 and far.pop(min(far)); v = np.asarray(Image.open(f'{near}/{f:05d}.png')).astype('f4') / 65535; far[f] = .25 / np.maximum(np.asarray(Image.fromarray(v).resize(size, Image.NEAREST)), .0004)
        return far[f]
    for f in F:
        P = pic(f); H, W = P.shape[:2]; k = L['lens'] / 36 * W; Z = dist(f, (W, H)); M = np.array(L[str(f)])
        if grid is None: y, x = np.mgrid[0:H, 0:W].astype('f4'); grid = ((x + .5 - W / 2) / k, -(y + .5 - H / 2) / k)
        own = np.stack([grid[0] * Z, grid[1] * Z, -Z], 2); total, weight = P.copy(), np.ones((H, W, 1), 'f4'); soft = uniform_filter(P, (5, 5, 1))
        for g in F:
            if g == f or abs(g - f) > reach: continue
            T = np.linalg.inv(np.array(L[str(g)])) @ M; q = own @ T[:3, :3].T.astype('f4') + T[:3, 3].astype('f4'); z = -q[..., 2]; zz = np.maximum(z, .05); X, Y = q[..., 0] / zz * k + W / 2 - .5, -q[..., 1] / zz * k + H / 2 - .5; ok = (z > .05) & (X > 1) & (X < W - 2) & (Y > 1) & (Y < H - 2); G = np.stack([map_coordinates(pic(g)[..., c], (Y, X), order=1, mode='nearest') for c in range(3)], 2); there = dist(g, (W, H))[np.clip(np.round(Y), 0, H - 1).astype('i4'), np.clip(np.round(X), 0, W - 1).astype('i4')]
            d = np.abs(uniform_filter(G, (5, 5, 1)) - soft).max(2); w = np.exp(-(d / (5 + .055 * soft.max(2))) ** 2) * ok * (np.abs(there - z) < .035 * z + .02); w = gaussian_filter(minimum_filter(w, 3), 1.0)[..., None] * (1 - .10 * abs(g - f)); total += G * w; weight += w
        Image.fromarray(np.clip(total / weight + np.random.default_rng(f).random((H, W, 1)) - .5, 0, 255).round().astype('u1')).save(f'{out}/{f:05d}.png'); said.append(float(weight.mean()))
    return dict(pictures=len(F), agree=round(float(np.mean(said)), 1))
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if '=' not in x]
    if len(a) < 3: sys.exit(__doc__)
    r = calm(*a[:3], int(next((x[6:] for x in sys.argv if x.startswith('reach=')), 3))); print(f"  {r['pictures']} pictures, on average {r['agree']} agree at each point")
