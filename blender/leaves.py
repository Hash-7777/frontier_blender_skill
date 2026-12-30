# Made by Seif Hashish.
"""Leaves and petals as they are: an outline of their own, veins that run where they should, green as dark as a true leaf, and light that comes through between the veins.

  A = atlas('cache/leaves')                       one picture of 16 leaves and petals (color, normal, thin), drawn by numbers. 4 seconds, once
  p = Pen(A, seed);  p.leaf(at, way, side, .09, 'broad')       one bent leaf: folded on its rib, hanging, turned, with a wavy rim
  p.bloom((0, 0, 0), (0, 0, 1), .05, 'rose', open=.8, age=.2)  a flower: bract, blossom, rose, daisy, from bud to faded
  o = bloom('Rose', 'rose', .05, seed=2)          a flower as an object, for the lens

Numbers that matter: a leaf throws back 5 % of red, 12 % of green, 4 % of blue, and lets 3, 12 and 1 % through. It looks bright in a photograph because it shines and because
the sun stands behind it, not because its color is bright. Draw it bright and it is plastic."""
import json, math, os
import numpy as np

def lin(h): c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def unit(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def soft(x, a, b): q = np.clip((x - a) / (b - a), 0, 1); return q * q * (3 - 2 * q)

# wide: width by length; base, tip: how full it is there; drip: the point; n: pairs of side veins; angle: they leave the rib at; curve: they turn to the tip; teeth, lobe: the rim
LEAF = dict(
    broad=dict(wide=.50, base=.66, tip=.92, drip=.10, n=9, angle=54, curve=1.0, teeth=0, lobe=0, quilt=.8, color=(.078, .140, .032)),
    small=dict(wide=.46, base=.62, tip=.80, drip=.03, n=6, angle=48, curve=1.4, teeth=0, lobe=0, quilt=.5, color=(.080, .134, .038)),
    toothed=dict(wide=.62, base=.48, tip=.95, drip=.12, n=11, angle=46, curve=.5, teeth=.055, lobe=0, quilt=1.3, color=(.088, .158, .034)),
    lobed=dict(wide=.62, base=.85, tip=.60, drip=0, n=5, angle=44, curve=.4, teeth=0, lobe=.46, quilt=.8, color=(.074, .132, .032)),
    petal=dict(wide=.74, base=.50, tip=.80, drip=.05, n=6, angle=50, curve=1.2, teeth=0, lobe=0, quilt=1.0, color=(.52, .030, .20), paper=True),
    blossom=dict(wide=.82, base=1.25, tip=.42, drip=0, fan=9, notch=.05, color=(.80, .52, .57), pale=(.86, .80, .78)),
    rose=dict(wide=1.05, base=.95, tip=.40, drip=0, fan=13, notch=0, color=(.50, .030, .045), pale=(.62, .30, .16)),
    daisy=dict(wide=.24, base=.80, tip=.34, drip=0, fan=4, notch=.0, color=(.80, .80, .76), pale=(.72, .74, .60)))
CELLS = ['broad', 'broad', 'broad', 'small', 'small', 'toothed', 'toothed', 'lobed', 'lobed', 'petal', 'petal', 'blossom', 'blossom', 'rose', 'daisy', 'stalk']

def _noise(shape, seed, cell):
    """Soft noise, one bump each `cell` dots (y, x)."""
    r = np.random.default_rng(seed); cy, cx = (cell, cell) if np.isscalar(cell) else cell; G = r.random((int(shape[0] / cy) + 3, int(shape[1] / cx) + 3)); y, x = np.arange(shape[0]) / cy, np.arange(shape[1]) / cx; i, j = y.astype(int), x.astype(int); fy, fx = y - i, x - j; fy, fx = (fy * fy * (3 - 2 * fy))[:, None], (fx * fx * (3 - 2 * fx))[None]; g = lambda a, b: G[np.ix_(i + a, j + b)]; return (g(0, 0) * (1 - fy) + g(1, 0) * fy) * (1 - fx) + (g(0, 1) * (1 - fy) + g(1, 1) * fy) * fx - .5
def _cells(Y, X, seed):
    """Distance to the border of small cells, 0 on it: the finest net of a leaf."""
    r = np.random.default_rng(seed); n = 64; J = r.random((n, n, 2)); iy, ix = np.floor(Y).astype(int), np.floor(X).astype(int); a = np.full(Y.shape, 9.0); b = a.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): q = J[(iy + dy) % n, (ix + dx) % n]; d = np.hypot(iy + dy + q[..., 0] - Y, ix + dx + q[..., 1] - X); b = np.where(d < a, a, np.minimum(b, d)); a = np.minimum(a, d)
    return b - a
def _half(q, t):
    """Half the width of the leaf at each place along it."""
    u = np.clip(t, 1e-4, 1 - 1e-4); d = q['drip']; v = np.clip(u / (1 - d * .8), 0, 1 - 1e-4); w = v ** q['base'] * (1 - v) ** q['tip']; a, b = q['base'], q['tip']; m = a / (a + b); w = w / (m ** a * (1 - m) ** b); return (w + d * .35 * np.clip(1 - u, 0, 1) ** .7 * soft(u, .55, .95)) * q['wide'] / 2 * soft(t, 0, .012) * soft(1 - t, 0, .006)
def draw(kind, seed=1, px=512, age=0.0):
    """One leaf in a square, its stalk below: color, alpha, height, thin. age: 0 fresh, 1 about to fall."""
    r = np.random.default_rng(seed); q = LEAF[kind]; W = q['wide'] * 1.12; t = ((np.arange(px) + .5) / px - .015) / .97; x = ((np.arange(px) + .5) / px - .5) * W; T, X = np.meshgrid(t, x, indexing='ij'); big, mid_, fine = _noise(T.shape, seed, px / 4), _noise(T.shape, seed + 1, px / 14), _noise(T.shape, seed + 2, px / 90)
    X = X + r.normal(0, .010) * np.sin(math.pi * np.clip(T, 0, 1)) * W + .006 * big; side = np.sign(X); a = np.abs(X); w = _half(q, T) * (1 + side * r.normal(0, .035)) * (1 + .035 * _noise((px, 2), seed + 3, (px / 7, 1))[:, [0]] * soft(1 - T, 0, .3)); c0 = np.array(q['color'])
    if 'fan' in q:
        p = X / np.maximum(w, 1e-4); f = p * q['fan'] / 2 + .35 * big + .25 * mid_; one = np.abs(f - np.round(f)); two = np.abs(2 * f - np.round(2 * f)); v = np.exp(-(one / .10) ** 2) * (.35 + .65 * (1 - T)) + .6 * np.exp(-(two / .13) ** 2) * soft(T, .25, .5) * (1 - .4 * T); v2 = v3 = v * .5; v1 = np.zeros_like(v); w = w * (1 - q['notch'] * 4 * np.exp(-(X / (.10 * q['wide'])) ** 2) * soft(T, .85, 1)); pale = np.array(q['pale']); k = soft(T + .12 * mid_, .02, .42)[..., None]; c = pale * (1 - k) + c0 * k; c = c * (1 + .10 * big + .06 * mid_)[..., None] * (1 - .16 * v)[..., None] * (1 + .10 * soft(T, .8, 1))[..., None]
        h = .5 * _noise(T.shape, seed + 5, (px / 5, px / 22)) + .22 * fine - .35 * v; thin = 1 - .35 * v - .25 * (1 - soft(T, 0, .3))
    else:
        cot = 1 / math.tan(math.radians(q['angle'])); s = T - a * cot - q['curve'] * a * a / q['wide'] * 1.1 + .010 * mid_; f = s * q['n'] + .5 * (side > 0) + .10 * big; near = np.abs(f - np.round(f)) / q['n'] * math.sin(math.radians(q['angle'])); on = soft(s, .0, .03) * soft(.96 - s, 0, .04); out = np.clip(a / np.maximum(w, 1e-4), 0, 1); v1 = np.exp(-(a / (.0125 * (1.05 - .80 * np.clip(T, 0, 1)))) ** 2); v2 = np.exp(-(near / (.0050 * (1.1 - .7 * out))) ** 2) * on; g = a * 30 + 1.1 * mid_ + 1.6 * _noise(T.shape, seed + 4, px / 30); v3 = np.exp(-(np.abs(g - np.round(g)) / .11) ** 2) * .8; net = np.exp(-(_cells(T * 46, X * 46, seed) / .09) ** 2)
        if q['teeth']: m = q['n'] * 2.5; z = (T * m + .3 * side) % 1; w = w * (1 - q['teeth'] * 2.2 * (1 - z ** 1.3) * soft(T, .06, .2))
        if q['lobe']: m = T * q['n'] * .92 + .15 * side * .5 - .15; w = w * (1 - q['lobe'] * (.5 + .5 * np.cos(2 * math.pi * m)) ** 1.6 * soft(1 - T, .02, .2) * soft(T, 0, .12))
        c = c0 * (1 + .30 * big + .22 * mid_ + .12 * fine)[..., None]; rib = c0 * (2.3, 1.75, 1.9) if 'paper' not in q else c0 * (.62, .5, .6); c = c * (1 - .10 * np.exp(-(near / .016) ** 2))[..., None]; k = np.clip(.85 * v1 + .50 * v2 + .20 * v3 + .10 * net, 0, 1)[..., None]; c = c * (1 - k) + rib * k; h = q['quilt'] * .5 * (1 - np.exp(-(near / .022) ** 2)) * on - 1.0 * v1 - .55 * v2 - .22 * v3 - .10 * net + .3 * mid_; thin = 1 - .80 * v1 - .55 * v2 - .28 * v3 - .16 * net + .25 * mid_
    d = w - a; bad = np.zeros_like(T); halo = bad.copy()
    if age > 0:
        tiny = _noise(T.shape, seed + 8, px / 34); gone = soft(age * 1.2 + .35 * mid_ + .55 * big + .35 * tiny + .10 * fine - .40 * (v1 + v2) - np.clip(d / q['wide'], 0, .4), .10, 1.05)[..., None]; yell = np.array((.42, .30, .035)) if 'fan' not in q and 'paper' not in q else c0 * .55 + np.array((.20, .15, .08)); c = c * (1 - gone) + yell * gone * (1 + .3 * mid_)[..., None]; bad = soft(age * .06 + .05 * mid_ - d, 0, .02) * (age > .25)
        for _ in range(r.integers(0, 2 + int(age * 9))): e = np.hypot(T - r.uniform(.12, .92), X - r.uniform(-.4, .4) * q['wide']) * (1 + .5 * mid_); z = r.uniform(.006, .026); bad = np.maximum(bad, soft(z - e, 0, .004)); halo = np.maximum(halo, np.exp(-((e - z) / .012) ** 2))
    c = c * (1 - .5 * halo[..., None]) + np.array((.26, .20, .03)) * .5 * halo[..., None] * (age > 0); c = c * (1 - bad[..., None]) + np.array((.115, .060, .026)) * bad[..., None] * (1 + mid_)[..., None]; thin = np.clip(thin * (1 - .75 * bad), 0, 1.2)
    if age > .15 and 'fan' not in q:
        for _ in range(r.integers(0, 3)): y0 = r.uniform(.2, .85); s_ = r.choice((-1, 1)); e = np.hypot(T - y0, X - s_ * float(np.interp(y0, t, _half(q, t))) * r.uniform(.8, 1.1)); d = np.minimum(d, e - r.uniform(.012, .05) * (1 + .6 * mid_))
    lean = np.hypot(1, np.gradient(w, axis=0) * px / W * .97); al = np.clip(d / lean * px / W / 1.4 + .5, 0, 1) * soft(w, .0015, .0045) * ((T > 0) & (T < 1)); return dict(color=np.clip(c, 0, 1), alpha=al, high=h, thin=np.clip(thin, 0, 1), wide=q['wide'], cell=W)
def _stalk(px):
    """Left half bark of a twig, right half green stalk, a strip of yellow above for the middle of a flower."""
    y, x = np.mgrid[0:px, 0:px] / px; n, m = _noise((px, px), 5, (px / 9, px / 40)), _noise((px, px), 6, px / 40); c = np.where(x[..., None] < .5, np.array((.115, .078, .046)) * (1 + .7 * n + .4 * m)[..., None], np.array((.105, .135, .045)) * (1 + .4 * n)[..., None]); c = np.where(y[..., None] > .75, np.array((.62, .36, .035)) * (1 + 1.0 * m)[..., None], c); return dict(color=np.clip(c, 0, 1), alpha=np.ones((px, px)), high=n + .5 * m, thin=np.where(y > .75, .25, .05) * np.ones((px, px)), wide=1.0, cell=1.0)
def atlas(folder, size=2048, colors=None, seed=1):
    """colors: another color for a kind, as reflected light, like dict(petal=(.6, .1, .02))."""
    f = f'{folder}/leaves.json'
    if os.path.exists(f): return json.load(open(f))
    import bpy
    os.makedirs(folder, exist_ok=True); n = 4; px = size // n; keep = {k: LEAF[k]['color'] for k in colors or {}}; [LEAF[k].__setitem__('color', v) for k, v in (colors or {}).items()]; C, N, H = np.zeros((size, size, 4)), np.zeros((size, size, 4)), []; seen = {}
    for i, kind in enumerate(CELLS):
        e = seen[kind] = seen.get(kind, -1) + 1; q = _stalk(px) if kind == 'stalk' else draw(kind, seed * 50 + i, px, (0, .30, .55)[e]); a = q['alpha']; col = q['color']
        for _ in range(24): z = (a > .02)[..., None]; near = sum(np.roll(col * z, s, ax) for s, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1))); m = sum(np.roll(z * 1.0, s, ax) for s, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1))); col = np.where(z, col, near / np.maximum(m, 1e-6)); a = np.maximum(a, .021 * (m[..., 0] > 0))
        gy, gx = np.gradient(q['high']); k = px / 512 * 3.2; v = unit(np.dstack([-gx * k, -gy * k, np.ones_like(gx)])); y, x = i // n * px, i % n * px; C[y:y + px, x:x + px] = np.dstack([col, q['alpha']]); N[y:y + px, x:x + px] = np.dstack([v * .5 + .5, q['thin']]); half = np.array([np.max(np.r_[0, np.abs(np.nonzero(row > .4)[0] + .5 - px / 2)]) / px for row in q['alpha']]); g = np.array([half[max(0, int((j - .6) * px / 12)):int((j + .6) * px / 12) + 1].max() for j in range(13)]); H.append(dict(kind=kind, x=i % n / n, y=i // n / n, s=1 / n, wide=q['cell'], half=np.minimum(.5, g + .012).round(4).tolist()))
    [LEAF[k].__setitem__('color', v) for k, v in keep.items()]; files = {}; s = np.where(C[..., :3] <= .0031308, C[..., :3] * 12.92, 1.055 * np.maximum(C[..., :3], 1e-9) ** (1 / 2.4) - .055)
    for tag, px_, color in (('color', np.dstack([s, C[..., 3]]), True), ('normal', N, False)): im = bpy.data.images.new('leaves ' + tag, size, size, alpha=True); im.colorspace_settings.name = 'sRGB' if color else 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(np.clip(px_, 0, 1).astype('f4').ravel()); im.filepath_raw = files[tag] = os.path.abspath(f'{folder}/leaves_{tag}.png'); im.file_format = 'PNG'; im.save()
    A = dict(files=files, cells=H); json.dump(A, open(f, 'w')); return A

class Pen:
    """Collects bent leaves, petals and stalks into one mesh. I: whose leaf a point is, T: how far out on it."""
    def __init__(p, A, seed=1): p.A = A; p.r = np.random.default_rng(seed); p.V, p.F, p.U, p.C, p.I, p.T = [], [], [], [], [], []; p.n = p.own = 0; p.k = None
    def pick(p, kind, old=None):
        c = [q for q in p.A['cells'] if q['kind'] == kind]; return c[min(old, len(c) - 1)] if old is not None else c[int(p.r.choice(len(c), p=(w := np.array((.62, .28, .10))[:len(c)]) / w.sum()))]
    def _put(p, X, U, c, t, own=True): a, b = X.shape[:2]; i = np.arange(a * b).reshape(a, b) + p.n; p.own += own; p.V.append(X.reshape(-1, 3)); p.U.append(U.reshape(-1, 2)); p.C.append(np.broadcast_to(np.asarray(c, float), X.shape).reshape(-1, 3)); p.F.append(np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)); p.I.append(np.full(a * b, p.own if own else 0)); p.T.append(np.broadcast_to(t, (a, b)).ravel()); p.n += a * b
    def leaf(p, at, way, face, L, kind='broad', tint=(1, 1, 1), shade=1.0, fold=.30, hang=.5, twist=0.0, wave=.04, cup=0.0, k=(7, 4), old=None, wide=1.0):
        """way: where it points; face: where its upper side looks. fold: the V on its rib; hang: how far it bends down on its way, in radians; cup: bent across, like a petal."""
        a, b = p.k or k; e = p.pick(kind, old); t = np.linspace(0, 1, a + 1); u = np.linspace(-1, 1, b + 1); way = unit(way); face = np.asarray(face, float); up = unit(face - way * (face @ way)); side = np.cross(way, up); half = np.interp(t, np.linspace(0, 1, 13), e['half']); w = half * e['wide'] * L * wide; ang = hang * t ** 1.4; d = np.cos(ang)[:, None] * way - np.sin(ang)[:, None] * up; n = np.sin(ang)[:, None] * way + np.cos(ang)[:, None] * up; rib = np.asarray(at, float) + np.vstack([[0, 0, 0], np.cumsum((d[1:] + d[:-1]) / 2, 0)]) * L / a; q = twist * t; S = np.cos(q)[:, None] * side + np.sin(q)[:, None] * n; N = np.cross(S, d); f = p.r.uniform(0, 6.3)
        lift = np.abs(u)[None] * math.sin(fold) + cup * (u * u)[None]; x = u[None] * (math.cos(fold)); rim = wave * L * np.sin(t[:, None] * p.r.uniform(8, 13) + f + (u[None] > 0) * 1.9) * (u * u)[None]; X = rib[:, None] + (x * w[:, None])[..., None] * S[:, None] + (lift * w[:, None] + rim)[..., None] * N[:, None]; U = np.stack([e['x'] + (.5 + u[None] * half[:, None]) * e['s'], np.repeat((e['y'] + (.004 + .992 * t) * e['s'])[:, None], b + 1, 1)], -1); p._put(X, U, np.asarray(tint, float) * shade, t[:, None])
    def twig(p, P, w, green=False, thin=.45, shade=1.0, sides=3):
        P = np.asarray(P, float); e = p.A['cells'][-1]; d = unit(np.gradient(P, axis=0)); a = unit(np.cross(d, (.31, .12, .94))); b = np.cross(d, a); th = np.linspace(0, 2 * math.pi, sides + 1); r = w * np.linspace(1, thin, len(P)); X = P[:, None] + (np.cos(th)[None, :, None] * a[:, None] + np.sin(th)[None, :, None] * b[:, None]) * r[:, None, None]; U = np.stack(np.broadcast_arrays(e['x'] + (.06 + .5 * green + .36 * np.linspace(0, 1, sides + 1)[None]) * e['s'], e['y'] + (.03 + .66 * np.linspace(0, 1, len(P))[:, None]) * e['s']), -1); p._put(X, U, (shade,) * 3, 0.0, False)
    def dot(p, at, way, w, high=.6, tint=(1, 1, 1)):
        """The yellow middle of a flower: a low dome."""
        e = p.A['cells'][-1]; way = unit(way); a = unit(np.cross(way, (.3, .9, .2))); b = np.cross(way, a); th = np.linspace(0, 2 * math.pi, 9); q = np.linspace(0, 1, 4) * math.pi / 2; X = np.asarray(at, float) + w * (np.cos(q)[:, None, None] * (np.cos(th)[None, :, None] * a + np.sin(th)[None, :, None] * b) + high * np.sin(q)[:, None, None] * way); U = np.stack(np.broadcast_arrays(e['x'] + (.05 + .9 * th[None] / 6.3) * e['s'], e['y'] + (.79 + .18 * q[:, None] / 1.6) * e['s']), -1); p._put(X, U, tint, .3, False)
    def bloom(p, at, way, size, kind='blossom', open=1.0, age=0.0, tint=(1, 1, 1), shade=1.0, k=None):
        """One flower. size: length of its largest petal. open: 0 a bud, 1 wide open. age: it fades, loosens and hangs."""
        r = p.r; at, way = np.asarray(at, float), unit(way); a = unit(np.cross(way, unit(r.normal(0, 1, 3)))); b = np.cross(way, a); ring = lambda q: math.cos(q) * a + math.sin(q) * b; tint = np.asarray(tint, float) * (1 - age * np.array((.18, .05, .22))) + age * np.array((.05, .05, .02)); old = 1 if age > .55 else 0; turn = r.uniform(0, 6.3); keep = p.k; p.k = p.k and k or p.k
        if kind == 'petal':          # three papery leaves around three small white tubes: what everyone takes for the flower
            for m in range(3):
                q = turn + m * 2.094 + r.normal(0, .10); el = 1.36 - .72 * open + r.normal(0, .08) - .25 * age; o = ring(q); d = math.cos(el) * o + math.sin(el) * way; p.leaf(at + o * size * .05, d, -o * math.sin(el) + way * math.cos(el), size * r.uniform(.9, 1.06), 'petal', tint * r.uniform(.90, 1.10), shade * r.uniform(.90, 1.04), fold=.10, hang=r.uniform(.05, .45) * open, twist=r.normal(0, .25), wave=.055, cup=.30, k=k or (7, 4), old=old)
                if open > .5: z = at + o * size * .10; e = unit(way + o * .25); p.twig([z, z + e * size * .30, z + e * size * .52], size * .030, True, .9, 1.6); p.r.random() < .55 and p.dot(z + e * size * .52, e, size * .07, .3, (1.45, 2.1, 9))
        elif kind == 'daisy':
            n = 19
            for m in range(n): q = turn + m * 2 * math.pi / n + r.normal(0, .06); el = 1.35 - 1.30 * open - .5 * age + r.normal(0, .07) + (m % 2) * .07; o = ring(q); p.leaf(at + o * size * .24, math.cos(el) * o + math.sin(el) * way, way * math.cos(el) - o * math.sin(el), size * r.uniform(.88, 1.04), 'daisy', tint * r.uniform(.92, 1.04), shade, fold=-.12, hang=r.uniform(0, .35) + age * .5, wave=.012, k=k or (5, 2))
            p.dot(at - way * size * .02, way, size * .30, .45); [p.dot(at + ring(m * 2.39996) * size * .27 * math.sqrt((m + .5) / 40) + way * size * (.13 - .10 * m / 40), way + ring(m * 2.39996) * .5 * m / 40, size * .032, 1.0, (1.1, 1.0, .8)) for m in range(40) if not p.k]
        elif kind == 'rose':          # petals follow the golden angle: tight in the heart, wide and rolled back outside
            n = 24
            for m in range(n): z = m / (n - 1); q = turn + m * 2.39996; el = 1.52 - 1.28 * open * z ** 1.25 - .25 * age * z + r.normal(0, .04); o = ring(q); l = size * (.62 + .38 * z ** .6) * r.uniform(.94, 1.04); p.leaf(at + o * size * (.03 + .15 * z), math.cos(el) * o + math.sin(el) * way, -o * math.sin(el) + way * math.cos(el), l, 'rose', tint * (.72 + .28 * z) * r.uniform(.94, 1.06), shade * (.70 + .30 * z), fold=.05, hang=-(.75 * (1 - z)) + (.9 * z ** 2 * open), wave=.030 * z, cup=1.15 - .75 * z, k=k or (7, 6))
            for m in range(5): q = turn + m * 1.2566; o = ring(q); p.leaf(at - way * size * .05, o * .95 - way * .15, way, size * .55, 'small', (1.2, 1.2, 1.1), shade, hang=.5, k=(4, 2), old=0)
        else:          # five petals, notched, on a small cup, with threads that carry yellow dust
            for m in range(5): q = turn + m * 1.2566 + r.normal(0, .06); el = 1.42 - 1.15 * open - .35 * age + r.normal(0, .06); o = ring(q); p.leaf(at + o * size * .06, math.cos(el) * o + math.sin(el) * way, -o * math.sin(el) + way * math.cos(el), size * r.uniform(.92, 1.05), 'blossom', tint * r.uniform(.94, 1.05), shade, fold=.06, hang=r.uniform(-.35, .15) + .5 * age, wave=.040, cup=.42 - .2 * open, k=k or (6, 4), old=old)
            for m in range(14 if open > .4 else 0): o = ring(m * 2.39996); e = unit(way + o * (.18 + .50 * (m % 3) / 2)); l = size * r.uniform(.30, .48); p.twig([at, at + e * l * .6 + way * size * .02, at + e * l], size * .010, True, .8, 3.0); p.dot(at + e * l, e, size * .030, 1.0, (.95, .8, .5))
        p.k = keep
    def arrays(p): return tuple(np.concatenate(x) for x in (p.V, p.F, p.U, p.C, p.I, p.T))

def shine_through(n, l, own, green=(1.35, 1.45, .55), k=1.0):
    """The color of the light on the other side: yellower through a green leaf, its own color through a petal."""
    a = n.new('ShaderNodeSeparateColor'); l.new(own, a.inputs[0]); d = n.new('ShaderNodeMath'); d.operation = 'SUBTRACT'; l.new(a.outputs[1], d.inputs[0]); l.new(a.outputs[0], d.inputs[1]); q = n.new('ShaderNodeMath'); q.operation = 'DIVIDE'; l.new(d.outputs[0], q.inputs[0]); e = n.new('ShaderNodeMath'); e.operation = 'MAXIMUM'; e.inputs[1].default_value = .002; l.new(a.outputs[1], e.inputs[0]); l.new(e.outputs[0], q.inputs[1]); r = n.new('ShaderNodeMapRange'); r.inputs[1].default_value = .08; r.inputs[2].default_value = .32; l.new(q.outputs[0], r.inputs[0])
    c = n.new('ShaderNodeMix'); c.data_type = 'RGBA'; l.new(r.outputs[0], c.inputs[0]); c.inputs[6].default_value = (.95 * k, .92 * k, .90 * k, 1); c.inputs[7].default_value = (*(g * k for g in green), 1); x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; l.new(own, x.inputs[6]); l.new(c.outputs[2], x.inputs[7]); return x.outputs[2]
def matter(A, name='built leaf', wax=.46, through=1.15, bump=1.0):
    """For built leaves and petals. What a leaf throws back and what it lets through are added, as in nature, not mixed; veins are dark against the light; the lower side is paler and dull."""
    import bpy
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']; m.surface_render_method = 'DITHERED'; m.use_backface_culling = False
    def pic(p, c): x = n.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(p, check_existing=True); x.image.colorspace_settings.name = 'sRGB' if c else 'Non-Color'; x.image.alpha_mode = 'CHANNEL_PACKED'; return x
    def mul(a, c, f=1.0): x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; [l.new(q, x.inputs[i]) if hasattr(q, 'links') else setattr(x.inputs[i], 'default_value', q) for i, q in ((0, f), (6, a), (7, c))]; return x.outputs[2]
    def math_(how, a, c, d=0.0): x = n.new('ShaderNodeMath'); x.operation = how; [l.new(q, x.inputs[i]) if hasattr(q, 'links') else setattr(x.inputs[i], 'default_value', q) for i, q in enumerate((a, c, d))]; return x.outputs[0]
    t, k = pic(A['files']['color'], True), pic(A['files']['normal'], False); v = n.new('ShaderNodeVertexColor'); v.layer_name = 'Color'; geo = n.new('ShaderNodeNewGeometry'); back = geo.outputs['Backfacing']; own = mul(t.outputs[0], v.outputs[0]); pale = n.new('ShaderNodeMix'); pale.data_type = 'RGBA'; l.new(back, pale.inputs[0]); l.new(own, pale.inputs[6]); add = n.new('ShaderNodeMix'); add.data_type = 'RGBA'; add.inputs[0].default_value = .30; l.new(own, add.inputs[6]); add.inputs[7].default_value = (.20, .24, .15, 1); l.new(add.outputs[2], pale.inputs[7]); l.new(pale.outputs[2], b.inputs['Base Color'])
    q = n.new('ShaderNodeNormalMap'); q.inputs[0].default_value = bump; l.new(k.outputs[0], q.inputs[1]); l.new(q.outputs[0], b.inputs['Normal']); l.new(math_('MULTIPLY_ADD', back, .28, wax), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .36
    z = n.new('ShaderNodeBsdfTranslucent'); l.new(mul(shine_through(n, l, own, k=through), k.outputs[1]), z.inputs[0]); x = n.new('ShaderNodeAddShader'); l.new(b.outputs[0], x.inputs[0]); l.new(z.outputs[0], x.inputs[1]); y = n.new('ShaderNodeBsdfTransparent'); h = n.new('ShaderNodeMixShader'); l.new(math_('GREATER_THAN', t.outputs[1], .5), h.inputs[0]); l.new(y.outputs[0], h.inputs[1]); l.new(x.outputs[0], h.inputs[2]); l.new(h.outputs[0], n['Material Output'].inputs[0]); return m
def thing(name, p, A, scale=1.0, link=True):
    """A pen's work as an object."""
    import bpy
    V, F, U, C, I, T = p.arrays(); me = bpy.data.meshes.new(name); me.from_pydata((V * scale).tolist(), [], F.tolist()); me.shade_smooth(); me.uv_layers.new(name='net').data.foreach_set('uv', U[F.ravel()].astype('f4').ravel()); r = np.random.default_rng(4).random(int(I.max()) + 1)
    for tag, q in (('Color', C), ('wind', np.stack([np.clip(V[:, 2] / max(1e-6, V[:, 2].max()), 0, 1), r[I], T], 1))): me.color_attributes.new(tag, 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.c_[q, np.ones(len(q))].astype('f4').ravel())
    me.materials.append(matter(A)); o = bpy.data.objects.new(name, me); link and bpy.context.scene.collection.objects.link(o); return o
def bloom(name, kind, size=.05, seed=1, open=1.0, age=0.0, A=None, tint=(1, 1, 1), way=(0, 0, 1), k=None):
    p = Pen(A or atlas('cache/leaves'), seed); p.bloom((0, 0, 0), way, size, kind, open, age, tint, k=k); return thing(name, p, p.A)
