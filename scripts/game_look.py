#!/usr/bin/env python3
# Made by Seif Hashish.
"""Looks at a picture taken in the game and names what gives it away. For any engine: it needs only the screenshot.

  python3 game_look.py shot.png [marked.png]            the faults, with the places marked
  python3 game_look.py shot.png before.png              two pictures of one place: what became better, what worse

It measures, it does not understand: a blind has stripes too. Look at the marked places, then at guides/game/faults.md for the reason and the cure."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd

WHAT = {
    'stripes': ('even bands across a surface', (255, 70, 60), 'the shadow map writes on the surface itself: more slope bias, or a bump that is too deep for its distance'),
    'grain':   ('one size of speckle and nothing larger', (255, 190, 40), 'sizes from sand to a hand, and a second layer of tracks, patches and stains'),
    'holes':   ('black inside the leaves', (190, 90, 255), 'no dark shell inside a crown; leaves let light through; cards seen from the side fade out'),
    'bare':    ('ground or wall with nothing on it', (70, 170, 255), 'a repeating surface with a large pattern over it, and things that lie where a cause put them'),
    'loud':    ('color stronger than any paint or petal', (255, 60, 190), 'petals and paint stay under 80 % of full color; shade and a second hue inside the mass'),
}

def cells(h, w, s): return [(y, x) for y in range(0, h - s + 1, s // 2) for x in range(0, w - s + 1, s // 2)]
def plane(a):
    h, w = a.shape; y, x = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]; return a - a.mean() - (a * x).mean() / (x * x).mean() * x - (a * y).mean() / (y * y).mean() * y
def bands(c):
    """How much of a cell is stripes: the two halves must agree on them, there must be several, and little else."""
    best = 0
    for a in (c, c.T):
        n = a.shape[1] // 3; P = [plane(a[:, i * n:(i + 1) * n]).mean(1) for i in range(3)]; p = np.mean(P, 0); p = p - nd.gaussian_filter1d(p, len(p) / 5)
        if p.std() < .012: continue
        Q = [q - nd.gaussian_filter1d(q, len(q) / 5) for q in P]; same = min(np.corrcoef(Q[0], Q[1])[0, 1], np.corrcoef(Q[1], Q[2])[0, 1], np.corrcoef(Q[0], Q[2])[0, 1]); e = p.std() * .55; g = [q for q in np.sign(p) * (np.abs(p) > e) if q]; turns = int((np.diff(g) != 0).sum()); share = p.var() / max(1e-9, (a - nd.gaussian_filter(a, len(p) / 5)).var())
        if turns >= 5 and same > .8 and np.abs(p).max() < p.std() * 2.7: best = max(best, share)
    return best
def look(path):
    im = Image.open(path).convert('RGB'); k = 720 / im.height; k < 1 and (im := im.resize((round(im.width * k), 720), Image.LANCZOS)); A = np.asarray(im, 'f4') / 255; lin = np.where(A <= .04045, A / 12.92, ((A + .055) / 1.055) ** 2.4); Y = lin @ np.array([.2126, .7152, .0722]); L = np.log(Y + .01); h, w = Y.shape; s = max(48, h // 9)
    mx, mn = A.max(2), A.min(2); sat = (mx - mn) / np.maximum(mx, 1e-3); leaf = (A[..., 1] >= A[..., 2] * 1.12) & (A[..., 1] >= A[..., 0] * .93) & (sat > .18); sky = (A[..., 2] >= A[..., 0]) & (mx > .6) & (sat < .5); G = [L] + [nd.gaussian_filter(L, q) for q in (1, 2, 4, 8, 16)]; D = [(a - b) ** 2 for a, b in zip(G, G[1:])]; day = np.median(Y) > .05; dark = nd.binary_opening((Y < .022) & (np.sqrt(np.maximum(0, nd.uniform_filter(D[0] + D[1], 5))) < .16), iterations=2); green = nd.uniform_filter(leaf.astype('f4'), s // 2)
    hit = {q: [] for q in WHAT}
    for y, x in cells(h, w, s):
        c = np.s_[y:y + s, x:x + s]; air = sky[c].mean() > .5; l = leaf[c].mean(); v = np.array([d[c].mean() for d in D])
        if not air and l < .35 and bands(L[c]) > .30: hit['stripes'].append((y, x))
        if not air and l < .5 and y > h * .25 and v[:3].sum() > .0035 and v[:2].sum() / v.sum() > .74: hit['grain'].append((y, x))
        if day and (dark[c] & (green[c] > .22)).mean() > .05: hit['holes'].append((y, x))
        if not air and y > h * .35 and v.sum() < .00035 and .02 < Y[c].mean() < .85: hit['bare'].append((y, x))
        if ((sat[c] > .82) & (mx[c] > .55)).mean() > .22: hit['loud'].append((y, x))
    n = len(cells(h, w, s)); return dict(share={q: round(len(v) / n, 3) for q, v in hit.items()}, hit=hit, s=s, im=im, light=round(float(np.median(Y)), 3))
def mark(r, out):
    a = np.asarray(r['im'], 'f4').copy(); n = r['s']
    for q, v in r['hit'].items():
        m = np.zeros(a.shape[:2], bool); [m.__setitem__(np.s_[y + n // 6:y + n - n // 6, x + n // 6:x + n - n // 6], True) for y, x in v]; m = nd.binary_closing(m, iterations=n // 4); rim = m & ~nd.binary_erosion(m, iterations=3); c = np.array(WHAT[q][1], 'f4'); a[m] = a[m] * .82 + c * .18; a[rim] = c
    im = Image.fromarray(a.clip(0, 255).astype('u1')); d = ImageDraw.Draw(im); y = 10
    for q, v in r['hit'].items():
        if r['share'][q] >= LEAST[q]: d.rectangle((10, y, 24, y + 14), fill=WHAT[q][1]); d.text((31, y), WHAT[q][0], fill='white', stroke_width=2, stroke_fill='black', font=ImageFont.load_default(14)); y += 22
    im.save(out, quality=90)
LEAST = dict(stripes=.012, grain=.05, holes=.02, bare=.05, loud=.02)

if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    r = look(sys.argv[1]); two = len(sys.argv) > 2 and os.path.exists(sys.argv[2]) and not os.path.basename(sys.argv[2]).startswith('marked'); old = look(sys.argv[2]) if two else None; bad = 0
    for q, (what, _, cure) in WHAT.items():
        a = r['share'][q]; b = old and old['share'][q]; seen = a >= LEAST[q]; bad += seen
        if old: (seen or b >= LEAST[q]) and print(f'  {"better" if a < b * .8 else "worse " if a > b * 1.25 else "same  "}  {what}: {b:.0%} of the picture before, {a:.0%} now')
        elif seen: print(f'  look   {what}, {a:.0%} of the picture: {cure}')
    if not old: print('  nothing that gives it away' if not bad else f'  {bad} to look at'); len(sys.argv) > 2 and mark(r, sys.argv[2])
    sys.exit(0)
