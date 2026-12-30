#!/usr/bin/env python3
# Made by Seif Hashish.
"""Surfaces for games, made of numbers: they repeat without a seam, and without anybody noticing. Nothing is photographed or downloaded.

  python3 tiles.py make out/tiles asphalt paving plaster soil bark [size=1024]      color, normal, orm (shade, roughness, metal) for each
  python3 tiles.py road out/tiles/road 7.5 40 [seed=3]       what years do to a road, one picture for the whole length: tracks, patches, cracks, oil, dust at the curb
  python3 tiles.py front out/tiles/front 12 10 front.json    what years do to one wall: rain under each sill, splash at the foot, cracks from the corners of openings
  python3 tiles.py town out/tiles/town [size=1024]           four fronts with windows for houses far away, and which windows burn at night
  python3 tiles.py insides out/tiles/insides                eight rooms to stand behind window glass: curtains, blinds, a lamp far inside
  python3 tiles.py check out/tiles/asphalt                   seam, repeat, sizes, what is left of it far away

A repeating surface holds only what is the same everywhere. What happens once (a crack, a stain, a patch) belongs to the second, large picture:
multiply the color by it (gray .5 changes nothing, so times two), add its alpha to the roughness (.5 changes nothing).
front.json: {"holes": [[x, y, w, h], ...], "ledges": [[x, y, w], ...], "pipes": [x, ...], "age": 0.6}, meters, from the left foot of the wall."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.spatial import cKDTree

SPAN = dict(asphalt=2.0, paving=1.6, plaster=3.0, soil=3.0, bark=1.0)          # meters a side
def hexc(c): return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)])
def lin(c): return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
def step(a, lo, hi): t = np.clip((a - lo) / (hi - lo), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): t = np.asarray(t)[..., None]; return a * (1 - t) + b * t

def cloud(shape, lo, hi, slope=1.0, seed=0, stretch=(1, 1)):
    """Noise that closes on itself: waves between lo and hi to the shorter side, weaker the finer. About -1 to 1."""
    h, w = shape; k = min(h, w); r = np.random.default_rng(seed); f = np.hypot(np.fft.fftfreq(h)[:, None] * k * stretch[0], np.fft.rfftfreq(w)[None] * k * stretch[1]); a = np.where((f >= lo) & (f <= hi), np.maximum(f, 1e-6) ** -(slope + 1), 0); n = np.fft.irfft2(np.fft.rfft2(r.standard_normal((h, w))) * a, (h, w)); return n / (n.std() * 2 + 1e-12)
def scatter(n, count, seed, even=.85):
    """Points spread like gravel, not like dice; they close over the border."""
    r = np.random.default_rng(seed); k = max(1, round(count ** .5)); g = (np.stack(np.meshgrid(np.arange(k), np.arange(k)), -1).reshape(-1, 2) + .5 + (r.random((k * k, 2)) - .5) * even) / k * n; g[:, 0] += 0; return g % n
def cells(n, P):
    y, x = np.mgrid[0:n, 0:n]; d, i = cKDTree(P, boxsize=n).query(np.stack([x + .5, y + .5], -1).reshape(-1, 2) % n, k=2, workers=2); return d[:, 0].reshape(n, n), d[:, 1].reshape(n, n), i[:, 0].reshape(n, n)
def stones(n, mm, span, seed, share=1.0):
    """Pebbles of one size: how high each point stands (0 to 1), and whose it is."""
    r = np.random.default_rng(seed + 99); P = scatter(n, (span * 1000 / mm) ** 2, seed); a, b, i = cells(n, P); rim = np.clip((b - a) / (mm / 1000 / span * n) * 2.2, 0, 1); big = r.uniform(.55, 1, len(P)); on = r.random(len(P)) < share; return np.sqrt(np.clip(rim, 0, 1)) * big[i] * on[i], i, r
def normal(H, meters, span):
    """H in meters, to directions; green points up."""
    k = H.shape[1] / span; gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / 2 * k; gy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / 2 * k; v = np.stack([-gx * meters, gy * meters, np.ones_like(H)], -1); return v / np.linalg.norm(v, axis=-1, keepdims=True) * .5 + .5
def hollow(H, meters, span, reach=.012):
    """Shade in the hollows: how far each point lies under what is around it."""
    q = reach / span * H.shape[1]; d = (nd.gaussian_filter(H, q, mode='wrap') - H) * meters / reach; return np.clip(1 - np.maximum(0, d) * 1.6, .35, 1)

def asphalt(n):
    s = SPAN['asphalt']; tar = lin(hexc('#625c54')); H = np.zeros((n, n)); C = np.ones((n, n, 3)) * tar; top = np.zeros((n, n))
    for k, (mm, share, high) in enumerate(((21, .13, 1.1), (13, .40, 1.0), (8, .60, .82), (4.5, .80, .60))):          # four sizes of gravel, the largest on top
        h, i, r = stones(n, mm, s, 10 + k, share); h = h * high; m = h > H; tone = lin(np.stack([hexc(c) for c in ('#8a8377', '#9a9080', '#77726a', '#a59680', '#7f7d79')]))[r.integers(0, 5, i.max() + 1)] * r.uniform(.88, 1.12, i.max() + 1)[:, None]; H = np.where(m, h, H); worn = step(h, .30, .75) * m; C = mix(C, tone[i], worn * (.62, .62, .50, .34)[k]); top = np.maximum(top, worn)
    H = H + cloud((n, n), 60, n / 3, .2, 3) * .05; C = C * (1 + cloud((n, n), 7, 60, .3, 4) * .085)[..., None]; return C, H * .0040, .92 - .20 * top + cloud((n, n), 4, 60, .5, 5) * .03
def paving(n):
    """Herringbone of blocks 20 by 10 cm, joints filled with sand, no two blocks of one color."""
    s = SPAN['paving']; u = s / 16; y, x = (np.mgrid[0:n, 0:n] + .5) / n * 16; cx, cy = np.floor(x).astype(int), np.floor(y).astype(int); k = (cx - cy) % 4; flat = k < 2; x0 = np.where(flat, np.where(k == 0, cx, cx - 1), cx); y0 = np.where(flat, cy, np.where(k == 3, cy, cy - 1)); w, h = np.where(flat, 2, 1), np.where(flat, 1, 2); dx = np.minimum(x - x0, x0 + w - x); dy = np.minimum(y - y0, y0 + h - y); d = np.minimum(dx, dy) + cloud((n, n), 20, 90, .3, 6) * .012; i = ((x0 % 16) * 16 + (y0 % 16)) * 2 + flat; r = np.random.default_rng(5); top = step(d, .035, .13); tone = lin(np.stack([hexc(c) for c in ('#956858', '#8b6052', '#9d725e', '#845d51', '#976e5b')]))[r.integers(0, 5, 600)] * r.uniform(.93, 1.07, 600)[:, None]
    C = mix(lin(hexc('#8d7d69')) * np.ones((n, n, 3)), tone[i] * (1 + cloud((n, n), 10, n / 3, .35, 7) * .09)[..., None], step(d, .03, .06)); sunk = r.normal(0, .0007, 600)[i]; grit = cloud((n, n), 50, n / 3, .1, 8); return C, top * .0045 + sunk * top + grit * .00025, .93 - .10 * top + grit * .03
def plaster(n):
    s = SPAN['plaster']; sand = cloud((n, n), 90, n / 2.5, 0, 21); trowel = cloud((n, n), 5, 30, .8, 22, (.45, 1.0)); H = sand * .00022 + trowel * .0009; C = lin(hexc('#cdbfa8')) * (1 + trowel * .03 + sand * .022 + cloud((n, n), 8, 60, .6, 23) * .03)[..., None]; return C, H, .90 + sand * .03
def soil(n):
    s = SPAN['soil']; base = cloud((n, n), 5, 80, .8, 31); h1, i, r = stones(n, 26, s, 32, .16); h2, j, q = stones(n, 11, s, 33, .34); g = lin(np.stack([hexc(c) for c in ('#a2937b', '#8c806d', '#b3a48b')])); C = lin(hexc('#8f7a5c')) * (1 + base * .10 + cloud((n, n), 80, n / 3, .1, 34) * .10)[..., None]; C = mix(C, g[q.integers(0, 3, j.max() + 1)][j], step(h2, .3, .6) * .7); C = mix(C, g[r.integers(0, 3, i.max() + 1)][i], step(h1, .25, .55) * .85); return C, base * .006 + np.maximum(h2 * .004, h1 * .009), .94 - step(h1, .3, .6) * .12
def bark(n):
    y = cloud((n, n), 3, 40, .7, 41, (1, .22)); crack = 1 - np.abs(cloud((n, n), 4, 26, .5, 42, (1, .20))); deep = step(crack, .80, .99); H = (1 - deep) * .010 + y * .0035 + cloud((n, n), 40, n / 3, .2, 43) * .0006; C = mix(lin(hexc('#8a7a68')) * (1 + y * .16)[..., None], lin(hexc('#43382e')) * np.ones((n, n, 3)), deep * .85); return C, H, .92 + deep * .05
MAKE = dict(asphalt=asphalt, paving=paving, plaster=plaster, soil=soil, bark=bark)

def write(path, C, H, R, span):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True); put = lambda tag, a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(f'{path}_{tag}.png'); put('color', srgb(C)); put('normal', normal(H, 1, span)); put('orm', np.stack([hollow(H, 1, span), np.clip(R, .04, 1), np.zeros_like(R)], -1))
def check(path):
    """What gives a repeating surface away, in numbers."""
    A = np.asarray(Image.open(path + '_color.png').convert('RGB'), 'f4') / 255; Y = lin(A) @ np.array([.2126, .7152, .0722]); L = np.log(Y + .01); n = len(L); edge = max(np.abs(L[0] - L[-1]).mean() / np.abs(np.diff(L, axis=0)).mean(), np.abs(L[:, 0] - L[:, -1]).mean() / np.abs(np.diff(L, axis=1)).mean()); far = nd.gaussian_filter(L, n / 14, mode='wrap').std(); G = [L] + [nd.gaussian_filter(L, q, mode='wrap') for q in (1, 2, 4, 8, 16, 32)]; v = np.array([(a - b).var() for a, b in zip(G, G[1:])]); one = v.max() / v.sum(); bad = []
    edge > 1.6 and bad.append(f'a seam: the border jumps {edge:.1f} times more than the rest'); far > .045 and bad.append(f'large spots ({far:.0%}) will show the repeat: move them to the large picture'); one > .72 and bad.append(f'one size of grain holds {one:.0%} of it: add smaller and larger ones'); L.std() > .45 and bad.append(f'contrast {L.std():.2f}: it will flicker in the distance'); return dict(seam=round(float(edge), 2), repeat=round(float(far), 3), one_size=round(float(one), 2), contrast=round(float(L.std()), 2)), bad

def line(D, P, width, fill): D.line([tuple(map(float, p)) for p in P], fill=fill, width=max(1, round(width)), joint='curve')
def crack(r, x, y, a, length, k, wander=.35):
    """A crack: it goes one way in small sharp turns, and seldom splits."""
    out, P, n, way = [], [(x, y)], max(3, int(length * k / 4)), a
    for i in range(n):
        way += r.normal(0, wander * .22); a = way + r.normal(0, wander * 1.5) * (r.random() < .55); x += np.cos(a) * 4; y += np.sin(a) * 4; P.append((x, y))
        if r.random() < .8 / n and length > .5: out += crack(r, x, y, way + r.choice((-1, 1)) * r.uniform(.5, 1.0), length * r.uniform(.2, .4), k, wander)
    return [(P, length)] + out
def big(M, rough, path): os.makedirs(os.path.dirname(path) or '.', exist_ok=True); im = Image.fromarray((np.dstack([srgb(np.clip(M * .2140, 0, 1)), np.clip(.5 + rough, 0, 1)]) * 255 + .5).astype('u1'), 'RGBA'); im.resize([min(2048, 2 ** round(np.log2(q))) for q in im.size], Image.LANCZOS).save(path + '_years.png')
def road(path, wide, long, seed=3, k=64):
    """Years on a road, seen from above, long side up. Wheels polish and darken two bands a lane, oil drips between them, dust stays at the curb."""
    r = np.random.default_rng(seed); w, h = round(wide * k), round(long * k); y, x = np.mgrid[0:h, 0:w] / k; M = np.ones((h, w, 3)); R = np.zeros((h, w)); soft = cloud((h, w), 1, 30, .8, seed); fine = cloud((h, w), 8, 160, .3, seed + 1); lane = wide / 2; wob = nd.gaussian_filter1d(r.normal(0, 1, h), k * 3, mode='wrap') * 2.2; u = (x + wob[:, None] * .5) % lane
    track = sum(np.exp(-((u - c * lane) / .30) ** 2) for c in (.26, .74)); M *= (1 - .12 * track * (1 + soft * 1.2))[..., None]; R -= .10 * track; oil = np.exp(-((u - lane / 2) / .28) ** 2) * step(soft + fine * .5, -.1, .9); M = M * mix(np.ones(3), np.array((.80, .79, .80)), oil * .8); R -= .06 * oil; M *= (1 + soft * .13 + fine * .10)[..., None]
    im = Image.new('L', (w, h), 0); D = ImageDraw.Draw(im); rim = Image.new('L', (w, h), 0); E = ImageDraw.Draw(rim)
    for _ in range(max(1, round(long / 14))): a, b = r.uniform(1.0, 2.6), r.uniform(.8, 3.2); px, py = r.uniform(.2, max(.3, wide - a - .2)), r.uniform(0, long - b); q = [((px + dx * a + r.normal(0, .03)) * k, (py + dy * b + r.normal(0, .03)) * k) for dx, dy in ((0, 0), (1, 0), (1, 1), (0, 1))]; D.polygon(q, fill=255); line(E, q + q[:1], .045 * k, 255)          # where somebody dug, and closed it again
    P = np.asarray(im, 'f4') / 255; S = nd.gaussian_filter(np.asarray(rim, 'f4') / 255, .8); M = mix(M, M * np.array((.74, .75, .78)), P); R += .04 * P; c = Image.new('L', (w, h), 0); D = ImageDraw.Draw(c)
    for _ in range(max(2, round(long / 5))): side = r.random() < .5; [line(D, p, max(1, .010 * k), 255) for p, l in crack(r, (0 if side else wide) * k, r.uniform(0, long) * k, 0 if side else np.pi, r.uniform(1, wide * .8), k, .28)]
    for _ in range(max(1, round(long / 16))): [line(D, p, max(1, .010 * k), 255) for p, l in crack(r, wide / 2 * k + r.normal(0, 6), r.uniform(0, long * .8) * k, np.pi / 2, r.uniform(3, 9), k, .10)]
    c = nd.gaussian_filter(np.asarray(c, 'f4') / 255, .6); seal = nd.binary_dilation(c > .3, iterations=2) & (cloud((h, w), .5, 3, 1, seed + 5) > .15); M = mix(M, np.ones(3) * .42, np.maximum(c * .8, S * .7)); M = mix(M, np.ones(3) * .46, nd.gaussian_filter(seal.astype("f4"), .8) * .62); R -= seal * .22
    edge = np.minimum(x, wide - x); dust = np.exp(-np.maximum(0, edge + soft * .10) / .24) * (1 + fine * .5); M = mix(M, np.array((1.75, 1.52, 1.20)), np.clip(dust * .75, 0, .85)); R += dust * .06; big(M, R, path); return M, R
def front(path, wide, high, plan, seed=4, k=64):
    """Years on one wall. Nothing is by chance alone: water runs from ledges and sills, the foot is splashed and salty, paint lets go where it is wet, cracks start at corners."""
    r = np.random.default_rng(seed); w, h = round(wide * k), round(high * k); up, x = np.mgrid[0:h, 0:w] / k; up = high - up - 1 / k; age = plan.get('age', .6); soft = cloud((h, w), 1, 24, .9, seed); fine = cloud((h, w), 10, 120, .3, seed + 1); run = cloud((h, w), 6, 120, .3, seed + 2, (1, .05)); M = np.ones((h, w, 3)) * (1 + soft * .045 + fine * .018)[..., None]; R = np.zeros((h, w)); wet = np.zeros((h, w))
    for X, Y, W in [(a - .06, b, c + .12) for a, b, c, d in plan.get('holes', [])] + [tuple(q) for q in plan.get('ledges', [])]:
        below = Y - up; one = nd.gaussian_filter1d(r.normal(0, 1, w), k * .035, mode='wrap'); one = one / one.std(); long_ = (.25 + .75 * np.clip(one, 0, 2.2) ** 1.5 + .25 * r.random())[None]; few = (.10 + .55 * step(one, .1, 1.7))[None]; inside = step(x, X - .03, X + .04) * (1 - step(x, X + W - .04, X + W + .03)); ends = np.exp(-((x - X) / .07) ** 2) + np.exp(-((x - X - W) / .07) ** 2); wet += np.where(below > 0, np.exp(-np.maximum(below, 0) / long_) * (inside * few * (1 + .5 * run) + ends * .62) * step(below, 0, .03), 0)
    for X in plan.get('pipes', []): wet += np.exp(-((x - X) / .10) ** 2) * (.35 + .4 * np.clip(run + soft, 0, 1))
    climb = .50 + .42 * nd.gaussian_filter1d(soft[-1], k * .25, mode='wrap')[None]; foot = np.exp(-(np.maximum(0, up) / climb) ** 1.6) * age; top = np.exp(-np.maximum(0, high - up) / .30) * .5; wet = np.clip(wet, 0, 1.2) * age + top * age * np.clip(.5 + run, 0, 1); M = mix(M, M * np.array((.60, .565, .50)), np.clip(wet * .85, 0, .9)); M = mix(M, M * np.array((.58, .52, .44)), np.clip(foot * 1.25, 0, .9)); salt = np.exp(-((up - .62 - soft * .10) / .07) ** 2) * step(fine + soft, -.2, .8) * age; M = mix(M, np.ones(3) * 1.18, salt * .35); R += wet * -.08 + salt * .05
    loose = np.clip(wet * .60 + foot * 1.15, 0, 1) + soft * .16 + fine * .05 + cloud((h, w), 3, 40, .5, seed + 3) * .20; bare = step(loose, .96 - .42 * age, .98 - .42 * age); inner = nd.gaussian_filter(bare, .02 * k); lip = np.clip(bare - inner, 0, 1); shade = np.clip(np.roll(bare, (2, 1), (0, 1)) * 0 + (bare - np.roll(bare, 2, 0)), 0, 1); M = mix(M, np.array((.74, .66, .56)) * (1 + fine * .10 + soft * .08)[..., None], bare * .92); M = mix(M, np.ones(3) * .40, shade * .55); M = mix(M, np.ones(3) * 1.12, np.clip(np.roll(shade, -3, 0), 0, 1) * .35); R += bare * .04
    c = Image.new('L', (w, h), 0); D = ImageDraw.Draw(c)
    for a, b, W, H_ in plan.get('holes', []):
        for cx, cy, an in ((a, b + H_, -2.3), (a + W, b + H_, -.85), (a, b, 2.3), (a + W, b, .85)):
            if r.random() < .34 * age + .06: [line(D, p, max(1, .007 * k), 255) for p, l in crack(r, cx * k, (high - cy) * k, an, r.uniform(.4, 1.3), k, .30)]
    c = nd.gaussian_filter(np.asarray(c, 'f4') / 255, .5); M = mix(M, np.ones(3) * .38, np.clip(c * 1.1, 0, .75)); big(M, R, path); return M, bare
def town(path, n=1024):
    """Four fronts side by side for houses nobody reaches: 10 by 12 meters each, three stories. Windows with frames, blinds and depth; a second picture says which are lit."""
    r = np.random.default_rng(8); k = n // 4; C = np.zeros((n, n, 3)); G = np.zeros((n, n, 3)); m = n / 4 / 10; R = np.full((n, n), .9)
    for i, c in enumerate(('#c9b699', '#b89b7c', '#d3cbbb', '#a78772')):
        w = lin(hexc(c)) * (1 + cloud((n, k), 1, 20, .8, i) * .06)[..., None]; g = np.zeros((n, k, 3)); q = np.full((n, k), .9); row = n / 8
        for s in range(8):
            y0 = s * row; w[int(y0):int(y0 + max(1, .10 * m * 1.0))] *= .80; many = (3, 4, 3, 5)[i]
            for j in range(many):
                a = (j + .5) / many * k; ww = (1.35, .95, 1.7, .85)[i] * m / 2; hh = row * .46; t = y0 + row * .24; X0, X1, Y0, Y1 = int(a - ww), int(a + ww), int(t), int(t + hh); w[Y0 - 2:Y1 + 3, X0 - 2:X1 + 2] = lin(hexc('#d9d2c4')); pane = lin(hexc('#2e3438')) * r.uniform(.7, 1.5); w[Y0:Y1, X0:X1] = pane * np.linspace(.55, 1.35, Y1 - Y0)[:, None, None]; q[Y0:Y1, X0:X1] = .25; b = r.random()
                if b < .55: e = Y0 + int((Y1 - Y0) * r.uniform(.2, 1)); w[Y0:e, X0:X1] = lin(hexc(r.choice(['#8f7f68', '#a9a297', '#6f7d78']))) * (1 - .22 * (np.arange(e - Y0) % 3 == 0))[:, None, None]; q[Y0:e, X0:X1] = .8
                w[Y0:Y1, (X0 + X1) // 2] = lin(hexc('#cfc8ba')); w[Y1 + 3:Y1 + 6, X0 - 3:X1 + 3] *= .72
                if r.random() < .34: g[Y0:Y1, X0:X1] = lin(hexc(r.choice(['#ffcf8a', '#ffe2b0', '#dfe8ff', '#ffb866']))) * r.uniform(.35, 1) * np.linspace(1, .55, Y1 - Y0)[:, None, None]
                if i in (0, 2) and j % 2 == s % 2: B = int(Y1 + 1); w[B:B + int(row * .20), max(0, X0 - 5):X1 + 5] = lin(hexc(c)) * 1.12; w[B + int(row * .20):B + int(row * .20) + 4, max(0, X0 - 5):X1 + 5] *= .55
        C[:, i * k:(i + 1) * k] = w; G[:, i * k:(i + 1) * k] = g; R[:, i * k:(i + 1) * k] = q
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True); put = lambda t, a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(f'{path}_{t}.png'); put('color', srgb(C)); put('glow', srgb(G)); put('orm', np.stack([np.ones((n, n)), R, np.zeros((n, n))], -1))

def insides(path, k=256):
    """Four by two rooms, each square: what one sees through a window by day. The second picture says what burns at night."""
    r = np.random.default_rng(12); W, G = [], []
    for i in range(8):
        y, x = np.mgrid[0:k, 0:k] / k; d = np.maximum(np.abs(x - .5), np.abs(y - .45)) * 2; back = lin(hexc(('#6b5f50', '#5a6266', '#7a6a55', '#565049')[i % 4])); c = back * (.10 + .30 * np.exp(-((x - .3) ** 2 + (y - .8) ** 2) * 5))[..., None] * np.where(d > .62, 1.6, 1.0)[..., None]; g = np.zeros((k, k, 3)); lamp = np.exp(-((x - .62) ** 2 + (y - .35) ** 2) * 14)
        if i % 3 == 0: g = lin(hexc('#ffc98a')) * (.25 + lamp)[..., None] * (.4 + .6 * (d < .62))[..., None]
        cloth = lin(hexc(('#c9bda6', '#8d9a94', '#b59a86', '#cfcac0')[r.integers(4)])); a = (.10, .34, .5, .22, .0, .28, .42, .16)[i]; fold = .72 + .28 * np.sin(x * 2 * np.pi * 15 + np.sin(y * 5) * .4); m = (x < a) | (x > 1 - a * .8); c = np.where(m[..., None], cloth * fold[..., None] * (.55 + .45 * y)[..., None], c); g = np.where(m[..., None], g.max((0, 1)) * cloth * fold[..., None] * .5, g)
        if i in (4, 7): e = (.55, .30)[i == 7]; q = (y * 26 % 1); m = y < e; c = np.where(m[..., None], lin(hexc('#b9b2a2')) * (.55 + .5 * q)[..., None], c); g = np.where(m[..., None], g * .15, g)
        W.append(c); G.append(g)
    lay = lambda Q: np.vstack([np.hstack(Q[:4]), np.hstack(Q[4:])]); os.makedirs(os.path.dirname(path) or '.', exist_ok=True); [Image.fromarray((srgb(lay(Q)) * 255 + .5).astype('u1')).save(f'{path}_{t}.png') for t, Q in (('color', W), ('glow', G))]

if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if '=' not in x]; o = dict(x.split('=') for x in sys.argv[1:] if '=' in x)
    if len(a) < 2: sys.exit(__doc__)
    if a[0] == 'make':
        for name in a[2:] or MAKE:
            n = int(o.get('size', 512 if name == 'bark' else 1024)); C, H, R = MAKE[name](n); p = os.path.join(a[1], name); write(p, C, H, R, SPAN[name]); f, bad = check(p); print(f'{name}: {SPAN[name]:g} m a side, {n / SPAN[name]:.0f} dots a meter  {f}'); [print('  LOOK  ' + b) for b in bad]
    elif a[0] == 'road': road(a[1], float(a[2]), float(a[3]), int(o.get('seed', 3))); print(a[1] + '_years.png')
    elif a[0] == 'front': front(a[1], float(a[2]), float(a[3]), json.load(open(a[4])), int(o.get('seed', 4))); print(a[1] + '_years.png')
    elif a[0] == 'town': town(a[1], int(o.get('size', 1024))); print(a[1] + '_color.png, _glow.png, _orm.png')
    elif a[0] == 'insides': insides(a[1]); print(a[1] + '_color.png, _glow.png')
    elif a[0] == 'check': f, bad = check(a[1]); print(f); [print('  LOOK  ' + b) for b in bad]; sys.exit(bool(bad))
    else: sys.exit(__doc__)
