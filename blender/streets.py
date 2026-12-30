# Made by Seif Hashish.
"""A street of any country, built from the numbers in streetbook.py. Every house is its own: width, floors, paint, windows, shops, balconies, roof, and what people hung on it.

  python3 scripts/tiles.py world cache/tiles          every surface a street needs, once
  S = Street('egypt_old', long=44, tiles='cache/tiles', seed=3)      or Street('EG', k=2): the third street of a country
  o = S.mesh()                    one object, one material for each surface: a whole street in 10 to 16 draw calls
  S.trees                         [(x, y, z, kind, turn, size)]: where its trees stand; plants.py grows them
  S.eye()                         (where, toward, lens) of somebody who walks there
  S.price()

change=dict(wash=0, paints=(...)) changes any number of the book for this street. Letters on signs are strokes that look like a script and say nothing: put real words there, written by somebody who reads them."""
import bpy, json, math, os
import numpy as np
import streetbook as B

SPAN = dict(asphalt=2.0, paving=1.6, plaster=3.0, soil=3.0, bark=1.0, brick=1.92, concrete=3.0, ashlar=2.4, striped=2.8, mud=3.0, boards=2.4, setts=1.76, flags=2.4, slate=2.0, clay=1.6, sheet=1.824, glazed=1.12, lattice=.64, mosaic=1.6, earth=3.0)
def lin(h): c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]) if isinstance(h, str) else np.asarray(h, float); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) if isinstance(h, str) else c
def unit(v): v = np.asarray(v, float); return v / max(1e-9, float(np.linalg.norm(v)))
SCRIPT = {**{c: 'arab' for c in 'EG DZ LY MA TN SD MR SA AE QA KW BH OM YE IQ IR JO LB SY PS AF PK'.split()}, **{c: 'han' for c in 'CN TW HK MO JP'.split()}, 'KR': 'hangul', 'KP': 'hangul', **{c: 'indic' for c in 'IN NP BD BT'.split()}, **{c: 'round' for c in 'TH LA KH MM LK GE'.split()}}

class Pile:
    """Faces by material, in the frame of whatever is being built. x: to the right along a front, y: into the house, z: up."""
    def __init__(s, means): s.Q, s.means = {}, means; s.put(0, 0)
    def put(s, x, y, z=0.0, turn=0.0): s.o = np.array((x, y, z), float); c, k = math.cos(turn), math.sin(turn); s.R = np.array(((c, -k, 0), (k, c, 0), (0, 0, 1.0)))
    def face(s, m, P, uv=None, years=None, c=(1, 1, 1), soft=False):
        P = np.asarray(P, float); q = s.Q.setdefault(m, dict(P=[], U=[], Y=[], C=[], S=[]))
        if uv is None:
            n = np.abs(np.cross(P[1] - P[0], P[2] - P[0])); k = SPAN.get(m, 1.0); a, b = ((0, 1), (0, 2), (1, 2))[2 - [2, 1, 0][int(np.argmax(n))]] if 0 else {2: (0, 1), 1: (0, 2), 0: (1, 2)}[int(np.argmax(n))]; uv = P[:, (a, b)] / k
        q['P'].append(P @ s.R.T + s.o); q['U'].append(np.asarray(uv, float)); q['Y'].append(np.asarray(years, float) if years is not None else np.full((len(P), 2), -9.0)); q['C'].append(np.broadcast_to(np.asarray(c, float), P.shape)); q['S'].append(soft)
    def box(s, m, lo, hi, c=(1, 1, 1), skip=''):
        x, y, z = np.minimum(lo, hi); X, Y, Z = np.maximum(lo, hi); c = lin(c)
        for t, P in (('f', ((x, y, z), (X, y, z), (X, y, Z), (x, y, Z))), ('b', ((X, Y, z), (x, Y, z), (x, Y, Z), (X, Y, Z))), ('l', ((x, Y, z), (x, y, z), (x, y, Z), (x, Y, Z))), ('r', ((X, y, z), (X, Y, z), (X, Y, Z), (X, y, Z))), ('t', ((x, y, Z), (X, y, Z), (X, Y, Z), (x, Y, Z))), ('d', ((x, Y, z), (X, Y, z), (X, y, z), (x, y, z)))): t in skip or s.face(m, P, c=c)
    def beam(s, m, A, B_, wide, thick, c=(1, 1, 1), up=(0, -1, 0)):
        A, B_ = np.asarray(A, float), np.asarray(B_, float); d = unit(B_ - A); n = unit(np.asarray(up, float) - d * (d @ np.asarray(up, float))); t = np.cross(d, n) * wide / 2; n = n * thick / 2; c = lin(c); Q = [[p + i * t + j * n for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p in (A, B_)]
        for i in range(4): j = (i + 1) % 4; s.face(m, (Q[0][i], Q[0][j], Q[1][j], Q[1][i]), c=c)
        s.face(m, Q[0][::-1], c=c); s.face(m, Q[1], c=c)
    def rod(s, m, P, r, c=(1, 1, 1), n=6, soft=True):
        P = np.asarray(P, float); R = np.broadcast_to(r, len(P)); d = np.gradient(P, axis=0); d = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); a = np.cross(d[0], (.31, .12, .94) if abs(d[0][2]) < .9 else (1, 0, 0)); th = np.arange(n) * 2 * math.pi / n; c = lin(c); K = []
        for i in range(len(P)): a = unit(a - d[i] * (a @ d[i])); b = np.cross(d[i], a); K.append(P[i] + (np.cos(th)[:, None] * a + np.sin(th)[:, None] * b) * R[i])
        [s.face(m, (K[i][j], K[i][(j + 1) % n], K[i + 1][(j + 1) % n], K[i + 1][j]), c=c, soft=soft) for i in range(len(P) - 1) for j in range(n)]
    def lathe(s, m, prof, at, c=(1, 1, 1), n=14, squash=(1, 1), turn=0.0):
        """prof: (radius, height) from below."""
        c = lin(c); th = np.arange(n + 1) * 2 * math.pi / n + turn; K = [np.stack([at[0] + r * np.cos(th) * squash[0], at[1] + r * np.sin(th) * squash[1], np.full(n + 1, at[2] + z)], 1) for r, z in prof]; k = SPAN.get(m, 1.0); big = max(r for r, _ in prof); run = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(prof, prof[1:])])]
        for i in range(len(K) - 1):
            for j in range(n):
                P = [K[i][j], K[i][j + 1], K[i + 1][j + 1], K[i + 1][j]]; U = [(th[e] * big / k, run[f] / k) for e, f in ((j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1))]
                if prof[i][0] < 1e-4: P, U = [P[0], P[2], P[3]], [U[0], U[2], U[3]]
                elif prof[i + 1][0] < 1e-4: P, U = P[:3], U[:3]
                s.face(m, P, U, c=c, soft=True)
    def paint(s, tile, color): return lin(color) / s.means.get(tile, np.full(3, .5)) if color is not None else np.ones(3)

def _means(folder):
    f = folder + '/means.json'; M = json.load(open(f)) if os.path.exists(f) else {}
    for t in SPAN:
        p = f'{folder}/{t}_color.png'
        if t not in M and os.path.exists(p): im = bpy.data.images.load(os.path.abspath(p)); im.scale(64, 64); a = np.empty(64 * 64 * 4, 'f4'); im.pixels.foreach_get(a); a = a.reshape(-1, 4)[:, :3]; M[t] = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4).mean(0).round(4).tolist(); bpy.data.images.remove(im)
    json.dump(M, open(f, 'w')); return {k: np.array(v) for k, v in M.items()}

class Street:
    def __init__(s, what='egypt_old', long=44.0, tiles='cache/tiles', seed=1, k=0, change=None):
        s.S = S = {**B.get(what, k), **(change or {})}; s.long, s.tiles, s.r = float(long), tiles, np.random.default_rng(seed); s.p = Pile(_means(tiles)); s.trees, s.pots, s.edge = [], [], []; s.half = S['road'] / 2; s.line = s.half + S['walk'] + (.14 if S['curb'] else 0); s.front = s.line + S['near']; code = what.upper() if len(what) == 2 else next((q for q, v in B.LAND.items() if v['name'] == S['country']), ''); s.script = SCRIPT.get(code, 'latin'); s.houses = []; s.last = -1; s.past = float(s.r.random())
        s.ground(); [s.row(q) for q in (1, -1)]; s.end(); s.wires(); s.lamps(); s.clutter()
    def pick(s, P): q = np.array([w for _, w in P], float); return P[int(s.r.choice(len(P), p=q / q.sum()))][0]
    def has(s, k): return s.r.random() < s.S[k]
    # ------------------------------------------------------------ walls and what is in them
    def wall(s, x0, x1, z0, z1, side=None):
        """A piece of front between the floors f and f + 1; its foot in its own color. side: (x, y0, y1) for a wall that goes into the depth."""
        h = s.h; f = h['f']; zf, zt = h['Z'][f], h['Z'][f + 1]; cut = [z0] + [q for q in (h['bh'],) if z0 + .01 < q < z1 - .01] + [z1]; row = 0 if f == 0 else 1 + (f - 1) % 3
        for a, b in zip(cut, cut[1:]):
            t, c = (h['btile'], h['bcol']) if (a + b) / 2 < h['bh'] else (h['utile'], h['ucol']) if f and h['utile'] else (h['tile'], h['col']); v = lambda z: (row + np.clip((z - zf) / (zt - zf), 0, 1)) / 4
            if side is None: s.p.face(t, ((x0, 0, a), (x1, 0, a), (x1, 0, b), (x0, 0, b)), years=[((h['off'] + e) / 24, v(q)) for e, q in ((x0, a), (x1, a), (x1, b), (x0, b))], c=c)
            else: x, e0, e1 = side; s.p.face(t, ((x, e0, a), (x, e1, a), (x, e1, b), (x, e0, b)), years=[((h['off'] + 11 + e) / 24, v(q)) for e, q in ((0, a), (abs(e1 - e0), a), (abs(e1 - e0), b), (0, b))], c=c)
    def opening(s, x0, x1, z0, z1, x, z, w, h, arch=0.0, k=.17):
        """A hole in the wall between x0, x1, z0, z1, with its thickness. arch 1: a half circle, .3: a flat bow."""
        rise = arch * w / 2; zs = z + h - rise; t, c = (s.h['utile'], s.h['ucol']) if s.h['f'] and s.h['utile'] else (s.h['tile'], s.h['col']); (t, c) = (s.h['btile'], s.h['bcol']) if z + h * .5 < s.h['bh'] else (t, c)
        x > x0 + .005 and s.wall(x0, x, z0, z1); x + w < x1 - .005 and s.wall(x + w, x1, z0, z1); z > z0 + .005 and s.wall(x, x + w, z0, z)
        if arch < .02: z + h < z1 - .005 and s.wall(x, x + w, z + h, z1); A = [(x, z + h), (x + w, z + h)]
        else:
            n = 8; A = [(x + w / 2 - w / 2 * math.cos(a), zs + rise * math.sin(a)) for a in np.linspace(0, math.pi, n + 1)]; row = 0 if s.h['f'] == 0 else 1; [s.p.face(t, ((a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], 0, z1), (a[0], 0, z1)), years=[((s.h['off'] + q) / 24, (row + .9) / 4) for q in (a[0], b[0], b[0], a[0])], c=c) for a, b in zip(A, A[1:])]
        s.p.face(t, ((x, 0, z), (x, k, z), (x, k, zs), (x, 0, zs)), c=c); s.p.face(t, ((x + w, k, z), (x + w, 0, z), (x + w, 0, zs), (x + w, k, zs)), c=c); s.p.face(t, ((x, k, z), (x, 0, z), (x + w, 0, z), (x + w, k, z)), c=c); [s.p.face(t, ((a[0], 0, a[1]), (a[0], k, a[1]), (b[0], k, b[1]), (b[0], 0, b[1])), c=c) for a, b in zip(A, A[1:])]
        return A
    def glass(s, x, z, w, h, k): s.p.face('glass', ((x, k, z), (x + w, k, z), (x + w, k, z + h), (x, k, z + h))); i = int(s.r.integers(8)); u, v = i % 4 / 4, .5 - i // 4 / 2; e = .25; s.p.face('rooms', ((x - e, k + .16, z - e), (x + w + e, k + .16, z - e), (x + w + e, k + .16, z + h + e), (x - e, k + .16, z + h + e)), [(u + .004, v + .01), (u + .246, v + .01), (u + .246, v + .49), (u + .004, v + .49)])
    def rim(s, x, z, w, h, A, arch, wide, out, c, sill=True):
        """The band around an opening; over an arch it follows it."""
        p = s.p; zs = z + h - arch * w / 2; p.box('trim', (x - wide, -out, z - (.0 if sill else 0)), (x, .01, zs), c); p.box('trim', (x + w, -out, z), (x + w + wide, .01, zs), c)
        if arch < .02: p.box('trim', (x - wide, -out, z + h), (x + w + wide, .01, z + h + wide), c)
        else:
            m = np.array((x + w / 2, zs)); far = [m + (np.array(a) - m) * (1 + wide / (w / 2)) + (0, wide * (1 - arch) * .8) for a in A]; c = lin(c)
            for a, b, a2, b2 in zip(A, A[1:], far, far[1:]): p.face('trim', ((a[0], -out, a[1]), (b[0], -out, b[1]), (b2[0], -out, b2[1]), (a2[0], -out, a2[1])), c=c); p.face('trim', ((a2[0], -out, a2[1]), (b2[0], -out, b2[1]), (b2[0], 0, b2[1]), (a2[0], 0, a2[1])), c=c)
    def leafs(s, x, z, w, h, c, two=True, k=.10):
        """A door of panels."""
        n = 2 if two else 1; d = lin(c); s.p.box('trim', (x, k, z), (x + w, k + .05, z + h), d)
        for i in range(n):
            a = x + w / n * i; q = w / n; m = .09 * q + .03
            for l, t in ((.06, .40), (.45, .72), (.77, .94)): s.p.box('trim', (a + m, k - .022, z + h * l), (a + q - m, k, z + h * t), d * .80); s.p.box('trim', (a + m + .05, k - .034, z + h * l + .05), (a + q - m - .05, k - .02, z + h * t - .05), d * 1.05)
            i and s.p.box('trim', (a - .015, k - .03, z), (a + .015, k, z + h), d * .7)
        s.p.box('trim', (x + w * (.5 if two else .86) + .05, k - .07, z + 1.0), (x + w * (.5 if two else .86) + .08, k - .02, z + 1.16), '#a8854a')
    def window(s, x0, x1, z0, z1, x, z, w, h, up=0, shut=None, plain=False):
        S, p, r, H = s.S, s.p, s.r, s.h; arch = S['arch'] if not plain else 0; k = .17 if H['tile'] != 'boards' else .06; A = s.opening(x0, x1, z0, z1, x, z, w, h, arch, k); c = H['sash']; f = .055; p.box('trim', (x, k - .05, z), (x + f, k, z + h), c); p.box('trim', (x + w - f, k - .05, z), (x + w, k, z + h), c); p.box('trim', (x, k - .05, z + h - f), (x + w, k, z + h), c); p.box('trim', (x, k - .05, z), (x + w, k, z + f), c); gx, gy = S['grid']; [p.box('trim', (x + w * i / gx - .02, k - .04, z), (x + w * i / gx + .02, k, z + h), c) for i in range(1, gx)]; [p.box('trim', (x, k - .035, z + h * i / gy - .014), (x + w, k, z + h * i / gy + .014), c) for i in range(1, gy)]; s.glass(x, z, w, h, k - .01)
        t = H['trim']; wide = dict(stone=.13, white=.11, wood=.10, paint=.14, black=.16, color=.13).get(S['frame'], 0); fc = dict(white=lin('#efeae0'), wood=lin(S['wood']), black=lin('#1d1c1c')).get(S['frame'], H['own'] if S['frame'] == 'color' else t); out = .035 if S['frame'] != 'paint' else .006
        wide and s.rim(x, z, w, h, A, arch, wide, out, fc); H['tile'] != 'boards' and p.box('trim', (x - wide - .05, -.075, z - .06), (x + w + wide + .05, .02, z), t * .94)
        if S['cap'] and up and H['f'] < len(H['Z']) - 2 and H['f'] <= 3 and not arch: p.box('trim', (x - wide - .06, -.13, z + h + wide + .05), (x + w + wide + .06, 0, z + h + wide + .13), t); S['cap'] > 1 and p.box('trim', (x - wide - .02, -.07, z + h + wide), (x + w + wide + .02, 0, z + h + wide + .05), t * .93)
        shut = S['shut'] if shut is None else shut
        if r.random() < shut:
            c2 = H['shutc']; sw = min(w / 2, (x - x0 - wide - .02) if x - x0 > .2 else w / 2); shut_ = r.random() < .16; ph = h * (1 - arch * .22)
            for q in (0, 1):
                a = (x + q * w / 2) if shut_ else (x - wide - sw if q == 0 else x + w + wide); y = .05 if shut_ else -.05; sw_ = w / 2 if shut_ else sw
                if sw_ < .2: continue
                p.box('trim', (a + .008, y - .015, z + .02), (a + sw_ - .008, y + .015, z + ph - .02), c2); [p.box('trim', (a + .05, y - .032, e), (a + sw_ - .05, y - .012, e + .034), c2 * (.80 + .1 * (i % 2)), 'bd') for i, e in enumerate(np.arange(z + .10, z + ph - .12, .085))]
        if (S['bars'] and H['f'] == 0 and r.random() < S['bars']) or (S['bars'] >= 1 and S['name'] in ('medina_white', 'iraq_brick', 'latin_block')): ir = lin(S['rail']); o = -.05 if S['name'] not in ('medina_white', 'mexico_color', 'spain_white', 'cartagena') else -.24; [p.box('trim', (q - .008, o, z - .03), (q + .008, o + .016, z + h + .03), ir, 'td') for q in np.arange(x + .02, x + w + .01, .125)]; [p.box('trim', (x - .05, o - .005, q - .012), (x + w + .05, o + .02 if o > -.1 else 0, q + .012), ir) for q in (z - .02, z + h * .5, z + h + .02)]
    def letters(s, x, z, w, h, y, c, many=None):
        """Strokes that look like writing from where one stands."""
        r, p = s.r, s.p; c = lin(c); q = h; a = x; end = x + w; bar = lambda x0, z0, x1, z1: p.face('trim', ((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)), c=c); t = q * .16
        while a < end - q * .5:
            if s.script == 'arab':
                l = min(q * r.uniform(1.2, 2.6), end - a); bar(a, z + q * .28, a + l, z + q * .28 + t)
                for e in np.arange(a, a + l - t, q * .42): k = r.random(); bar(e, z + q * .28, e + t, z + q * (1.0 if k < .3 else .62)); k > .55 and bar(e + q * .12, z + q * r.choice((.02, .80)), e + q * .12 + t * .8, z + q * r.choice((.02, .80)) * 0 + (q * .14 if k > .8 else q * .92)) if 0 else (k > .55 and [bar(e + q * .1 + d, z + q * .82, e + q * .1 + d + t * .8, z + q * .82 + t * .8) for d in (0, t * 1.3)[:1 + (k > .8)]])
                a += l + q * .22
            elif s.script in ('han', 'hangul'):
                g = q * .92
                if s.script == 'han': [bar(a, z + q * e, a + g, z + q * e + t * .7) for e in r.choice((0, .2, .42, .64, .86), 3, replace=False)]; [bar(a + g * e, z + q * .0, a + g * e + t * .7, z + q) for e in r.choice((.08, .42, .76), 2, replace=False)]
                else: bar(a, z + q * .82, a + g * .55, z + q * .82 + t); bar(a, z + q * .45, a + t, z + q * .95); bar(a + g * .74, z + q * .35, a + g * .74 + t, z + q); bar(a + g * .1, z, a + g * .85, z + t); bar(a + g * .1, z, a + g * .1 + t, z + q * .28)
                a += q * 1.12
            elif s.script == 'indic':
                l = min(q * r.uniform(1.4, 3), end - a); bar(a, z + q * .84, a + l, z + q * .84 + t * .8); [(bar(e, z, e + t, z + q * .85), r.random() < .7 and bar(e - q * .26, z + q * .35, e, z + q * .35 + t), r.random() < .4 and bar(e - q * .26, z + q * .35, e - q * .26 + t, z + q * .85)) for e in np.arange(a + q * .30, a + l - t, q * .48)]; a += l + q * .25
            else:
                k = int(r.integers(6)); g = q * .56; k != 5 and bar(a, z, a + t, z + q); k in (0, 1, 4) and bar(a, z + q - t, a + g, z + q); k in (0, 2, 4) and bar(a, z, a + g, z + t); k in (1, 3, 4) and bar(a, z + q * .45, a + g * .85, z + q * .45 + t); k in (1, 3, 5) and bar(a + g - t, z, a + g, z + q * (1 if k != 5 else 1)); k == 5 and bar(a, z + q - t, a + g, z + q); a += q * (.72 if r.random() > .16 else 1.1)
    def sign(s, x, z, w, h, out=.10):
        r = s.r; back, ink = (('#f0ead8', '#8c2020'), ('#1f4f7a', '#f2ecd8'), ('#7a1f22', '#f0d9a0'), ('#23402f', '#efe6cc'), ('#e2b53a', '#1f1f22'), ('#262a2e', '#e9e2cf'), ('#d8d2c2', '#1d3f6b'), ('#3a2a20', '#e6c98a'))[int(r.integers(8))]; quiet = s.S['name'] in ('paris', 'us_main', 'irish_shops', 'london_white', 'dutch_canal', 'pastel_square', 'italy_old', 'german_half', 'berlin_block', 'spain_city'); back = s.h['doorc'] if quiet else lin(back); ink = '#e9dfc4' if quiet else ink; s.p.box('trim', (x, -out, z), (x + w, 0, z + h), lin(back)); s.p.box('trim', (x - .02, -out - .02, z - .03), (x + w + .02, 0, z), lin(back) * .6); g = h * (.42 if quiet else .52); m = w * r.uniform(.10, .24); s.letters(x + m, z + (h - g) * .55, w - 2 * m, g, -out - .004, ink)
    def awning(s, x, z, w, out=1.15, drop=.42):
        cl = [lin(q) for q in s.S['cloth']]; r = s.r; a = cl[int(r.integers(len(cl)))]; b = cl[1] if len(cl) == 2 and r.random() < .7 else a * (.92 if r.random() < .6 else .8); n = max(6, round(w / .24)); sag = .05
        for i in range(n):
            u, v = x + w * i / n, x + w * (i + 1) / n; c = a if i % 2 else b; q = [(-.03, z), (-out * .5, z - drop * .5 - sag), (-out, z - drop)]; [s.p.face('cloth', ((u, e[0], e[1]), (v, e[0], e[1]), (v, f[0], f[1]), (u, f[0], f[1]))[::-1], c=c) for e, f in zip(q, q[1:])]; j = .17 + .02 * math.sin(i * 1.7); s.p.face('cloth', ((u, -out, z - drop), (v, -out, z - drop), (v, -out - .01, z - drop - j), (u, -out - .01, z - drop - j))[::-1], c=c * .93)
        [s.p.rod('trim', [(e, 0, z - drop - .35), (e, -out + .03, z - drop - .01)], .011, '#5c5d5c', 5) for e in (x + .06, x + w - .06)]
    def shop(s, x0, x1, z0, z1, y=0.0):
        """An opening for a shop: open to the street with its goods, a glass front, or a shutter that is down."""
        r, p, S = s.r, s.p, s.S; m = .20; w = x1 - x0 - 2 * m; sh = min(.62, max(.42, (z1 - z0) * .15)); h = min(z1 - z0 - sh - .42, 3.1); x = x0 + m; east = S['dirt'] >= .5; kind = r.choice(('open', 'glass', 'down'), p=(.52, .28, .20) if east else (.06, .88, .06)); A = s.opening(x0, x1, z0, z1, x, z0 + .02, w, h, 0, .22); c = s.h['doorc']; z = z0 + .02
        if kind == 'down': p.face('sheet', ((x, .14, z), (x + w, .14, z), (x + w, .14, z + h), (x, .14, z + h)), [(0, 0), (0, w / 1.824), (h / 1.824, w / 1.824), (h / 1.824, 0)], c=lin(r.choice(('#8b8f8e', '#7d8785', '#9a968a', '#6f7f86'))) / s.p.means.get('sheet', .3) * r.uniform(.7, 1.05)); p.box('trim', (x, .08, z), (x + w, .14, z + .07), '#4b4f50')
        elif kind == 'open':
            d = 2.4; back = lin(r.choice(('#8f8878', '#7d8a86', '#97856a'))) * .55; [p.face('trim', P, c=back * q) for P, q in ((((x, d, z), (x + w, d, z), (x + w, d, z + h), (x, d, z + h)), .5), (((x, .22, z), (x, d, z), (x, d, z + h), (x, .22, z + h)), .7), (((x + w, d, z), (x + w, .22, z), (x + w, .22, z + h), (x + w, d, z + h)), .7), (((x, .22, z), (x + w, .22, z), (x + w, d, z), (x, d, z)), .8), (((x, d, z + h), (x + w, d, z + h), (x + w, .22, z + h), (x, .22, z + h)), .5))]; tone = [lin(q) for q in ('#b9482f', '#d9a441', '#3f7a63', '#e6ddc6', '#37618a', '#8a5a34', '#c7c2b2')]
            for lev in np.arange(.35, h - .45, .48): p.box('trim', (x + .1, d - .42, z + lev), (x + w - .1, d - .02, z + lev + .03), '#6d5a42'); q = x + .14; [(p.box('trim', (e, d - .40 + r.uniform(0, .06), z + lev + .03), (e + g - .015, d - .1, z + lev + .03 + r.uniform(.16, .36)), tone[int(r.integers(7))] * r.uniform(.5, .9), 'bd')) for e, g in zip(np.arange(x + .14, x + w - .35, .24), r.uniform(.16, .24, 99))]
            t = min(w - .3, r.uniform(1.0, 2.2)); a = x + r.uniform(.1, w - t); p.box('trim', (a, .30, z), (a + t, .85, z + .82), lin('#6f5338') * r.uniform(.7, 1.3)); [p.box('trim', (e, .34, z + .82), (e + .26, .80, z + .82 + r.uniform(.05, .22)), tone[int(r.integers(7))] * .9, 'bd') for e in np.arange(a + .04, a + t - .25, .29)]; p.box('trim', (x + w / 2 - .5, 1.1, z + h - .05), (x + w / 2 + .5, 1.18, z + h - .02), (9, 8.6, 7.6) if 0 else '#fff6df')
        else:
            k = .16; g = .5; p.box('trim', (x, k - .06, z), (x + w, k + .02, z + g), c); n = max(2, round(w / 1.15)); dr = int(r.integers(n)); s.glass(x, z + g * 0, w, h, k); [p.box('trim', (x + w * i / n - .035, k - .07, z), (x + w * i / n + .035, k + .02, z + h), c) for i in range(n + 1)]; p.box('trim', (x, k - .07, z + h - .62), (x + w, k + .02, z + h - .56), c); p.box('trim', (x, k - .07, z + h - .07), (x + w, k + .02, z + h), c); a = x + w * dr / n + .035; b = x + w * (dr + 1) / n - .035; p.box('trim', (a + .05, k - .10, z + 1.0), (a + .08, k - .05, z + 1.3), '#b08d4a')
        if r.random() < S['sign']: s.sign(x - .05, z + h + .10, w + .10, sh)
        if r.random() < S['awn'] and kind != 'down': s.awning(x - .08, z + h + .06, w + .16, r.uniform(.95, 1.5) if S['road'] + 2 * S['walk'] > 4 else .8)
    def balcony(s, kind, x, z, w, h, W, f):
        """x, z, w, h: the window behind it. W: the whole width of the front."""
        p, r, S = s.p, s.r, s.S; t, ir, col = s.h['trim'], lin(S['rail']), s.h['pcol']; wood = lin(S['wood'])
        def rail(a, b, y, zz, c=ir, high=.95, step=.12, thin=.014): p.box('trim', (a, y - .02, zz + high - .03), (b, y + .02, zz + high + .01), c); p.box('trim', (a, y - .012, zz + .08), (b, y + .012, zz + .10), c); [p.box('trim', (q, y - thin / 2, zz + .10), (q + thin, y + thin / 2, zz + high - .03), c, 'td') for q in np.arange(a, b, step)]
        def ends(a, b, y, zz, c=ir, high=.95): [(p.box('trim', (q - .02, y, zz + high - .03), (q + .02, 0, zz + high + .01), c), [p.box('trim', (q - .007, e, zz + .02), (q + .007, e + .014, zz + high - .03), c, 'td') for e in np.arange(y + .12, -.05, .12)]) for q in (a, b)]
        def things(a, b, y, zz):
            if r.random() < S['wash']: s.washing(a + .1, b - .1, y - .10, zz + .90)
            if r.random() < S['pots']: s.pots += [tuple(s.p.R @ np.array((q, y + .02, zz + .55)) + s.p.o) for q in np.arange(a + .25, b - .2, .55)]; [p.box('trim', (q - .22, y - .14, zz + .52), (q + .22, y + .02, zz + .70), '#9a5b3d') for q in np.arange(a + .25, b - .2, .55)]
        if kind in ('iron', 'french', 'paris'):
            if kind == 'paris': full = f in (2, 5); a, b, y = (.0, W, -.70) if full else (x - .08, x + w + .08, -.16)
            else: a, b, y = (x - .35, x + w + .35, -.85) if kind == 'iron' else (x - .06, x + w + .06, -.14)
            if y < -.3: p.box('trim', (a, y, z - .16), (b, 0, z - .03), t * .95); p.box('trim', (a + .04, y + .05, z - .22), (b - .04, 0, z - .16), t * .85); [p.box('trim', (q, y + .15, z - .48), (q + .14, 0, z - .22), t * .9) for q in np.arange(a + .10, b - .2, max(.9, (b - a - .34) / max(1, round((b - a) / 1.6))))]; ends(a + .02, b - .02, y + .03, z - .03)
            rail(a + .02, b - .02, y + .03, z - .03); y < -.3 and things(a, b, y, z)
        elif kind in ('slab', 'long', 'closed'):
            a, b = (0.02, W - .02) if kind == 'long' else (x - .55, x + w + .55); a, b = max(a, .02), min(b, W - .02); y = -1.05 if kind != 'long' else -1.35; p.box('trim', (a, y, z - .20), (b, 0, z - .04), col * .95); solid = kind == 'closed' or r.random() < .55
            if kind == 'closed':
                c = lin(r.choice(('#d9d6cc', '#8f8f88', '#6a5a48', '#a9b3b3'))); hh = min(h + .35, 2.5); p.box('trim', (a, y, z - .04), (b, y + .06, z + .85), c * .9); [p.box('trim', (q, y, z), (q + .05, y + .05, z + hh), c) for q in np.linspace(a, b - .05, max(3, round((b - a) / .75) + 1))]; p.box('trim', (a, y, z + hh - .08), (b, 0, z + hh), c); p.box('trim', (a, y - .0, z + .85), (b, y + .07, z + .92), c); s.p.face('glass', ((a, y + .03, z + .9), (b, y + .03, z + .9), (b, y + .03, z + hh), (a, y + .03, z + hh))); [(p.box('trim', (q - .03, y, z - .04), (q + .03, 0, z + .85), c * .85), s.p.face('glass', ((q, 0, z + .85), (q, y, z + .85), (q, y, z + hh), (q, 0, z + hh)))) for q in (a + .03, b - .03)]
            elif solid: p.box('trim', (a, y, z - .04), (b, y + .10, z + .90), col); p.box('trim', (a - .02, y - .03, z + .90), (b + .02, y + .13, z + .96), col * 1.06); [p.box('trim', (q, y, z - .04), (q + .10, 0, z + .90), col * .97) for q in (a, b - .10)]
            else: rail(a, b, y + .03, z - .04, high=1.0); ends(a + .02, b - .02, y + .03, z - .04, high=1.0)
            kind != 'closed' and things(a, b, y, z)
            if kind == 'long' and S['name'] in ('greek_city', 'levant_city') and r.random() < .7:
                q = a + r.uniform(0, .4); [q := q + (g := r.uniform(1.8, 3.4)) + .1 for _ in range(8) if q < b - 1.6 and (s.awning(q, z + S['u'] - .32, min(r.uniform(1.8, 3.2), b - q), 1.25, r.uniform(.4, 1.0)) or True)] if S['name'] == 'greek_city' else [s.curtain(e, min(e + 1.6, b), y + .05, z + S['u'] - .25, r.uniform(1.0, 2.3)) for e in np.arange(a, b - .5, 1.65) if r.random() < .55]
        elif kind == 'box':          # a lattice bay of turned wood
            a, b = x - .28, x + w + .28; y, lo, hi = -.72, z - .55, z + h + .35; c = wood / p.means.get('lattice', .12) * .95; [p.face('lattice', P, c=c) for P in (((a, y, lo + .5), (b, y, lo + .5), (b, y, hi), (a, y, hi)), ((a, 0, lo + .5), (a, y, lo + .5), (a, y, hi), (a, 0, hi)), ((b, y, lo + .5), (b, 0, lo + .5), (b, 0, hi), (b, y, hi)))]; p.box('trim', (a, y, lo), (b, 0, lo + .5), wood); [p.box('trim', (q, y - .015, lo + .06), (q + (b - a) / 3 - .08, y, lo + .44), wood * .72) for q in np.arange(a + .04, b - .2, (b - a) / 3)]; [p.box('trim', (q - .035, y - .025, lo), (q + .035, y + .03, hi), wood) for q in (a + .02, (a + b) / 2, b - .02)]; [p.box('trim', (a - .02, y - .03, q), (b + .02, y + .02, q + .06), wood) for q in (lo + .5, (lo + hi) / 2 + .2, hi - .05)]
            for i, e in enumerate((.07, .15, .24)): p.box('trim', (a - e, y - e, hi + i * .07), (b + e, 0, hi + i * .07 + .07), wood * (1.1 - .1 * i))
            [p.beam('trim', (q, 0, lo - .55), (q, y + .06, lo), .10, .12, wood * .9, up=(1, 0, 0)) for q in (a + .12, b - .12)]
        elif kind in ('bay', 'jharokha'):
            jh = kind == 'jharokha'; a, b = max(.05, x - .35), min(W - .05, x + w + .35); y = -.75 if not jh else -.60; lo, hi = z - .35, z + h + .30; c = t if jh else (wood * 1.0 if S['name'] in ('pakistan', 'balkan', 'himalaya') and r.random() < .6 else col); p.box('trim', (a, y, lo), (b, 0, z + .10), c); p.box('trim', (a - .04, y - .04, hi - .25), (b + .04, 0, hi), c); n = max(2, round((b - a) / .75)); [p.box('trim', (q - .055, y, z + .10), (q + .055, y + .11, hi - .25), c) for q in np.linspace(a + .055, b - .055, n + 1)]; [p.box('trim', (q - .05, -.10, z + .1), (q + .05, 0, hi - .25), c) for q in (a + .05, b - .05)]; s.p.face('glass', ((a, y + .06, z + .1), (b, y + .06, z + .1), (b, y + .06, hi - .25), (a, y + .06, hi - .25))); s.p.face('rooms', ((a, y + .20, z + .1), (b, y + .20, z + .1), (b, y + .20, hi - .25), (a, y + .20, hi - .25)), [(.004, .51), (.246, .51), (.246, .99), (.004, .99)]); [s.p.face('glass', ((q, 0, z + .1), (q, y, z + .1), (q, y, hi - .25), (q, 0, hi - .25))) for q in (a + .03, b - .03)]; [p.beam('trim', (q, 0, lo - .45), (q, y + .1, lo), .11, .13, c * .85, up=(1, 0, 0)) for q in np.linspace(a + .15, b - .15, 2 if b - a < 2 else 3)]; p.box('trim', (a - .08, y - .08, hi), (b + .08, 0, hi + .07), c * .9)
            jh and p.lathe('trim', [(.74, 0), (.72, .16), (.60, .32), (.38, .45), (.10, .53), (.04, .70), (0, .72)], ((a + b) / 2, y / 2, hi + .07), c, 12, ((b - a) / 1.48, -y / 1.48 * 1.1))
    def curtain(s, a, b, y, z, drop):
        n = 14; c = lin(s.S['cloth'][int(s.r.integers(len(s.S['cloth'])))]); X = np.linspace(a, b, n + 1); Y = y + .05 * np.sin(np.arange(n + 1) * 1.9); [s.p.face('cloth', ((X[i], Y[i], z - drop), (X[i + 1], Y[i + 1], z - drop), (X[i + 1], Y[i + 1], z), (X[i], Y[i], z)), c=c * (.86 + .14 * (i % 2)), soft=True) for i in range(n)]
    def washing(s, a, b, y, z):
        """Clothes on a line: shirts, trousers, towels, a sheet."""
        r = s.r; s.p.rod('trim', [(a, y, z), ((a + b) / 2, y, z - .03), (b, y, z)], .003, '#8a8a86', 3); x = a + .04; tone = ('#d9d5c8', '#5b7fa6', '#b5483f', '#e2c35a', '#3f4a5c', '#8fae9a', '#d9a7a0', '#efece2', '#6d6a78')
        while x < b - .3:
            k = r.integers(4); w, h = ((.48, .62), (.36, .85), (.42, .70), (.95, .95))[k]; w = min(w, b - x); c = lin(tone[int(r.integers(9))]) * r.uniform(.8, 1.05); n = 4; X = np.linspace(x, x + w, n + 1); d = y + .02 * np.sin(np.arange(n + 1) * 2.1 + x)
            for i in range(n):
                if k == 1 and i in (1, 2): parts = [(.0, .34)]
                else: parts = [(.0, 1.0)]
                for u, v in parts: s.p.face('cloth', ((X[i], d[i] + .03, z - h * v), (X[i + 1], d[i + 1] + .03, z - h * v), (X[i + 1], d[i + 1], z - h * u), (X[i], d[i], z - h * u)), c=c * (.90 + .10 * (i % 2)), soft=True)
            k == 0 and [s.p.face('cloth', ((e, d[0], z - .30), (e + .17 * q, d[0], z - .34), (e + .17 * q, d[0], z - .16), (e, d[0], z - .02))[::1 if q > 0 else -1], c=c * .92) for e, q in ((x, -1), (x + w, 1))]; x += w + r.uniform(.05, .22) + (.17 if k == 0 else 0)
    def machine(s, x, z, y=0.0): p = s.p; c = lin('#cfccc2') * s.r.uniform(.72, 1.0); p.box('trim', (x, y - .36, z), (x + .78, y - .05, z + .54), c); p.lathe_ = None; p.face('trim', [(x + .30 + .21 * math.cos(a), y - .362, z + .27 + .21 * math.sin(a)) for a in np.arange(12) * math.pi / 6], c=lin('#43474a')); [p.box('trim', (x + .10, y - .372, z + .27 + q), (x + .50, y - .364, z + .28 + q), c * .9) for q in np.arange(-.18, .19, .06)]; [p.box('trim', (x + q, y - .34, z - .05), (x + q + .04, y, z), '#5a5c5c') for q in (.08, .64)]; p.rod('trim', [(x + .74, y - .10, z + .1), (x + .90, y - .03, z + .05), (x + .90, y - .03, z - s.r.uniform(.6, 1.8))], .016, '#d3d0c6', 5)
    # ------------------------------------------------------------ one house
    def house(s, w, d, floors, seed_paint=None):
        S, r, p = s.S, s.r, s.p; g, u = S['g'] * r.uniform(.95, 1.06), S['u'] * r.uniform(.96, 1.05); first = s.pick(S['first']); lift = S['lift'] or (.95 if first == 'stoop' else 0); Z = [0, lift + g] + [lift + g + u * (i + 1) for i in range(floors - 1)]; H = Z[-1]; tile = s.pick(S['wall']); n = len(S['paints']); i = int(r.integers(n)); i = (i + 1) % n if i == s.last and n > 1 else i; s.last = i; paint = lin(S['paints'][i]); paint = paint + (float(paint @ (.2126, .7152, .0722)) - paint) * (.10 + .22 * S['dirt'] * r.random()); can = tile in ('plaster', 'concrete', 'boards'); tone = S['tone'][int(r.integers(len(S['tone'])))] if S['tone'] else None; vary = r.uniform(.90, 1.06)
        col = p.paint(tile, paint if can else tone) * vary; pcol = lin(paint) * vary if can else p.means.get(tile, np.full(3, .3)) * col; bh, bk = S['base']; bh = min(bh, Z[1]) if bh else 0; bt, bc = tile, col
        if isinstance(bk, str): bt, bc = ('ashlar', np.ones(3)) if bk == 'stone' else ('plaster', p.paint('plaster', '#ece7db' if bk == 'white' else '#8f8b83'))
        elif bk != 1: bc = col * np.array((bk, bk * .97, bk * .94))
        if S['tilefoot'] and bh: bt, bc = S['tilefoot'], np.ones(3) * r.uniform(.85, 1.0)
        t = lin(S['trim']); own = lin(S['colors'][int(r.integers(len(S['colors'])))]) if S['colors'] else t; ut = S['upper']; s.h = h = dict(Z=Z, f=0, tile=tile, col=col, pcol=pcol, bh=bh, btile=bt, bcol=bc, utile=ut, ucol=p.paint(ut, S['upperc']) * r.uniform(.85, 1.1) if ut else None, trim=t * r.uniform(.94, 1.03), own=own, sash=lin('#e8e3d6') if S['frame'] in ('white', 'stone') and r.random() < .75 else lin(S['wood']) * r.uniform(.8, 1.15), shutc=lin(S['shutc'] or S['wood']) * r.uniform(.8, 1.15), doorc=(own if S['frame'] == 'color' else lin(('#5a2a26', '#24443a', '#2b3f5a', '#4a3626', '#7a5a2e', '#2a2a2c')[int(r.integers(6))]) if S['name'] in ('uk_brick', 'irish_shops', 'london_white', 'paris', 'us_main', 'dutch_canal', 'cape_color', 'nordic_harbor', 'spain_city', 'berlin_block', 'pastel_square') else lin(S['wood']) * r.uniform(.8, 1.2)), off=r.uniform(0, 24 - w - 11 if w < 12 else 0))
        many = max(1, round(w / S['bay'])); bw = w / many; ww, wh = S['win']; ww = min(ww, bw - .35); mid = int(r.integers(many)) if many > 2 else many - 1
        s.fronts(first, w, d, lift, Z, many, bw, ww, wh, mid)
        gallery = None
        for f in range(1, floors):
            h['f'] = f; z0, z1 = Z[f], Z[f + 1]; kinds = [s.pick(S['balc']) for _ in range(many)]
            if f == 1: gallery = kinds[0] if kinds[0] in ('wood', 'veranda', 'lace', 'long') else None; pattern = [k if k not in ('wood', 'veranda', 'lace', 'long') else '' for k in kinds]
            kinds = ['long' if gallery == 'long' else ''] * many if gallery else [k if r.random() < .8 else q for k, q in zip(pattern, kinds)]; kinds = [k if k not in ('wood', 'veranda', 'lace') and (k != 'long' or gallery) else '' for k in kinds]
            for i in range(many):
                x0, x1 = i * bw, (i + 1) * bw; cx = (x0 + x1) / 2; tall = kinds[i] in ('iron', 'slab', 'closed', 'long', 'french', 'paris') or gallery in ('wood', 'veranda', 'lace'); hh = min(z1 - z0 - .55, max(wh, 2.15) if tall else wh); z = z0 + (.06 if tall else max(.35, min(.95, z1 - z0 - hh - .45)))
                if S['ribs'] and r.random() < .35: s.wall(x0, x1, z0, z1); continue
                s.window(x0, x1, z0, z1, cx - ww / 2, z, ww, hh, 1, 0 if kinds[i] in ('box', 'bay', 'jharokha', 'closed') else None)
                if kinds[i] and (kinds[i] != 'long' or i == 0) and (kinds[i] != 'paris' or f not in (2, 5) or i == 0): s.balcony(kinds[i], cx - ww / 2, z, ww, hh, w, f)
                if r.random() < S['ac'] * (.55 if kinds[i] in ('box', 'bay') else .8) and bw - ww > .5: s.machine(cx + ww / 2 + .04 if i % 2 or bw < 2.2 else x0 + .02, z0 + r.uniform(.2, .5) if not kinds[i] else z0 + 2.0)
                if not kinds[i] and not gallery and r.random() < S['wash'] * .45: s.washing(cx - ww / 2 - .3, cx + ww / 2 + .3, -.42, z - .08)
                if S['upsign'] and r.random() < (.30 if S['upsign'] == 1 else .20) and i in (0, many - 1): s.blade(x0 + .1 if i == 0 else x1 - .1, z0 + .1, min(2.4, z1 - z0))
        gallery in ('wood', 'veranda', 'lace') and s.gallery(gallery, w, Z)
        if not gallery and any(k == 'veranda' for k, _ in S['balc']) and floors == 1 and r.random() < dict(S['balc'])['veranda']: s.gallery('veranda', w, Z)
        for f in range(floors):          # the other sides
            h['f'] = f; e0 = 2.6 if first == 'arcade' and f == 0 else 0; s.wall(0, 0, Z[f], Z[f + 1], side=(0, d, e0)); s.wall(0, 0, Z[f], Z[f + 1], side=(w, e0, d)); q = Z[f], Z[f + 1]; p.face(tile, ((w, d, q[0]), (0, d, q[0]), (0, d, q[1]), (w, d, q[1])), c=col)
        s.dress(w, d, Z, many, bw, H); s.roof(w, d, H, floors); return H
    def fronts(s, first, w, d, lift, Z, many, bw, ww, wh, mid):
        """The ground floor."""
        S, r, p, h = s.S, s.r, s.p, s.h; g = Z[1]; h['f'] = 0
        if first == 'shop':
            side = 1.5 if w > 8.5 else 0; at = r.random() < .5; a, b = (side, w) if at else (0, w - side); n = max(1, round((b - a) / 4.2)); [s.shop(a + (b - a) * i / n, a + (b - a) * (i + 1) / n, 0, g) for i in range(n)]
            if side: x0 = 0 if at else w - side; s.opening(x0, x0 + side, 0, g, x0 + .22, .02, side - .44, 2.45, 0, .25); s.leafs(x0 + .22, .02, side - .44, 2.45, h['doorc'], False, .20); s.has('ac') and p.box('trim', (x0 + .1, -.09, 1.2), (x0 + .2, 0, 1.6), '#8f918e')
        elif first == 'arcade':
            deep = 2.6; n = max(1, round(w / (2.9 if w > 7 else 6))); q = w / n; aw = q - .62; A = min(1.0, S['arch'] + .5) if S['name'] not in ('shophouse', 'french_white') else .28
            for i in range(n): s.opening(q * i, q * (i + 1), 0, g, q * i + .31, 0, aw, min(g - .75, 3.5), A if aw < 3 else .2, .45); p.box('trim', (q * i, -.04, 0), (q * i + .31, .47, .35), h['trim'] * .8); p.box('trim', (q * i, -.05, 2.35), (q * i + .31, .47, 2.45), h['trim'])
            p.face('trim', ((0, deep, g - .12), (w, deep, g - .12), (w, .45, g - .12), (0, .45, g - .12)), c=h['trim'] * .9); p.face('flags', ((0, 0, .15), (w, 0, .15), (w, deep, .15), (0, deep, .15))); p.box('trim', (0, -.02, 0), (w, .0, .15), h['trim'] * .7); [p.face(h['tile'], P, c=h['col'] * .9) for P in (((0, deep, g - .7), (0, .45, g - .7), (0, .45, g), (0, deep, g))[::-1], ((w, .45, g - .7), (w, deep, g - .7), (w, deep, g), (w, .45, g))[::-1])]; o = p.o.copy(); p.o = o + p.R @ np.array((0, deep, 0)); keep = S['awn']; S['awn'] = 0; m = max(1, round(w / 4)); [s.shop(w * i / m, w * (i + 1) / m, .15, g) for i in range(m)]; S['awn'] = keep; p.o = o; r.random() < S['sign'] and s.sign(.4, g - .62 if aw < 3 else g - .7, w - .8, .5)
        elif first == 'gate':
            gw, gh = min(w - .8, r.uniform(1.5, 2.3)), min(g - .55, r.uniform(2.7, 3.3)); x = np.clip(w * r.uniform(.25, .75) - gw / 2, .4, w - gw - .4); arch = .9 if S['name'] in ('medina_ocher', 'medina_white', 'iran_lane', 'yemen_tower', 'egypt_old', 'cartagena', 'italy_old') else 0; A = s.opening(max(0, x - .8), min(w, x + gw + .8), 0, g, x, 0, gw, gh, arch, .42); s.leafs(x, .02, gw, gh, h['doorc'], True, .34); s.rim(x, 0, gw, gh, A, arch, .24, .06, h['trim'] if S['name'] != 'swahili_stone' else lin(S['wood']) * .9); S['name'] in ('china_hutong', 'swahili_stone', 'india_haveli') and [p.lathe('trim', [(.05, 0), (.045, .02), (0, .05)], (0, 0, 0), '#b08d4a', 6) for _ in ()]
            if S['name'] in ('medina_white', 'swahili_stone', 'medina_ocher', 'yemen_tower'): D = lin('#caa65a') if S['name'] == 'swahili_stone' else lin('#2a2420'); [p.box('trim', (x + gw * a - .02, .295, .3 + b * (gh * (.62 if arch else .9))), (x + gw * a + .02, .33, .34 + b * (gh * (.62 if arch else .9))), D) for a in (.08, .17, .26, .35, .44, .56, .65, .74, .83, .92) for b in np.linspace(0, 1, 9)]
            if S['name'] == 'china_hutong': p.box('trim', (x - .5, -.55, gh + .25), (x + gw + .5, 0, gh + .34), '#3f4a4a'); p.box('trim', (x - .1, -.30, gh + .0), (x + gw + .1, 0, gh + .25), '#3a5f52'); [p.box('trim', (q, -.12, 0), (q + .28, .1, .42), '#8f8b82') for q in (x - .32, x + gw + .04)]
            a, b = max(0, x - .8), min(w, x + gw + .8)
            for x0, x1 in ((0, a), (b, w)):
                if x1 - x0 < .02: continue
                n = max(1, round((x1 - x0) / max(2.2, S['bay']))); q = (x1 - x0) / n
                for i in range(n): W = min(S['win'][0] * .8, q - .5); (s.window(x0 + q * i, x0 + q * (i + 1), 0, g, x0 + q * (i + .5) - W / 2, min(2.1, g - 1.5), W, min(S['win'][1] * .6, 1.0), 0, 0) if W > .35 and r.random() < .6 else s.wall(x0 + q * i, x0 + q * (i + 1), 0, g))
        else:
            gar = first == 'garage'; dw = 2.6 if gar and w > 5 else 1.05; bays = [(i * bw, (i + 1) * bw) for i in range(many)]; di = mid
            if gar and bw < dw + .4: k = max(1, math.ceil((dw + .4) / bw)); di = min(mid, many - k); bays = bays[:di] + [(bays[di][0], bays[di + k - 1][1])] + bays[di + k:]
            dr = (di + 1) % len(bays) if gar and len(bays) > 1 else di
            for i, (x0, x1) in enumerate(bays):
                cx = (x0 + x1) / 2
                if gar and i == di: gh = min(2.35, g - .5); s.opening(x0, x1, 0, g, cx - dw / 2, 0, dw, gh, 0, .18); p.face('sheet', ((cx - dw / 2, .12, 0), (cx + dw / 2, .12, 0), (cx + dw / 2, .12, gh), (cx - dw / 2, .12, gh)), [(0, 0), (0, dw / 1.824), (gh / 1.824, dw / 1.824), (gh / 1.824, 0)], c=h['sash'] / p.means.get('sheet', .3) * .9); continue
                if i == dr:
                    dh = min(2.35, g - .6); W = min(1.05, x1 - x0 - .3); z = lift; tr = .45 if g - lift > 3.1 else 0; A = s.opening(x0, x1, 0, g, cx - W / 2, z, W, dh + tr, S['arch'] * .8 if tr else 0, .16); s.leafs(cx - W / 2, z, W, dh, h['doorc'], False, .10); s.rim(cx - W / 2, z, W, dh + tr, A, S['arch'] * .8 if tr else 0, .13, .05, h['trim'] if S['frame'] != 'color' else h['own']); tr and (s.glass(cx - W / 2, z + dh, W, tr, .12), p.box('trim', (cx - W / 2, .06, z + dh - .03), (cx + W / 2, .14, z + dh + .04), h['trim'])); first == 'stoop' and s.has('bay') if 0 else None
                    n = max(1, round(lift / .17)) if lift else 1; iron = lin(S['rail']); [p.box('concrete' if S['name'] != 'us_brownstone' else 'ashlar', (cx - W / 2 - .18, -.28 * (n - j), 0), (cx + W / 2 + .18, 0, (lift or .15) * (j + 1) / n), c=h['bcol'] if S['name'] == 'us_brownstone' else (1.0, 1.0, .98), skip='bd') for j in range(n)]
                    if lift > .5: [(p.beam('trim', (q, -.28 * n + .1, .95), (q, 0, lift + .92), .04, .04, iron), [p.box('trim', (q - .009, -.28 * (n - j) + .1, lift * (j + 1) / n), (q + .009, -.28 * (n - j) + .118, lift * (j + 1) / n + .90), iron, 'td') for j in range(n)]) for q in (cx - W / 2 - .12, cx + W / 2 + .12)]
                    continue
                W = min(ww, x1 - x0 - .35); H_ = min(wh, g - lift - 1.35); z = lift + min(1.0, g - lift - H_ - .4)
                if S['ribs'] and r.random() < .6 or W < .3: s.wall(x0, x1, 0, g)
                else: s.window(x0, x1, 0, g, cx - W / 2, z, W, H_)
    def blade(s, x, z, h):
        r = s.r; out = r.uniform(.7, 1.0); c, k = (('#f0ead8', '#8c2020'), ('#1f4f7a', '#f2ecd8'), ('#a3282a', '#f3e3b0'), ('#e8b93a', '#22252a'), ('#2f6b4a', '#f0ead8'))[int(r.integers(5))]; s.p.box('trim', (x - .07, -out, z), (x + .07, -.10, z + h), c); [s.p.box('trim', (x - .02, -.12, z + h * q), (x + .02, 0, z + h * q + .04), '#55585a') for q in (.15, .85)]; q = out * .60; keep = s.p.R.copy(), s.p.o.copy()
        for sd in (-1, 1):
            a = lin(k); X = x + sd * .074; f = lambda y0, z0, y1, z1: s.p.face('trim', ((X, y0, z0), (X, y1, z0), (X, y1, z1), (X, y0, z1))[::1 if sd > 0 else -1], c=a); m = out - .10
            if s.script in ('han', 'hangul'):
                for e in np.arange(z + .12, z + h - q, q * 1.12): t = q * .15; y = -out + (m - q) / 2; [f(y, e + q * v, y + q * .92, e + q * v + t) for v in r.choice((0, .24, .48, .74), 3, replace=False)]; [f(y + q * v, e, y + q * v + t, e + q * .9) for v in r.choice((.05, .4, .75), 2, replace=False)]
            else:          # a mark above, a few lines below
                y, R = -out + m / 2, m * .30; c0 = z + h - R - .14; s.p.face('trim', [(X, y + R * math.cos(t), c0 + R * math.sin(t)) for t in np.arange(12) * math.pi / 6][::1 if sd > 0 else -1], c=a); [f(-out + m * .14, e, -out + m * r.uniform(.6, .86), e + .045) for e in np.arange(z + .14, c0 - R - .10, .11)]
    def gallery(s, kind, w, Z):
        """Verandas and galleries: posts from the walk to the roof, floors of boards, rails, a frieze under each beam."""
        S, p, r = s.S, s.p, s.r; wood = lin(S['wood']) if kind == 'wood' else lin('#efeade') if S['name'] not in ('kampung', 'kerala', 'west_africa', 'east_africa') else lin(S['wood']) if S['name'] == 'kerala' else s.h['trim']; iron = lin(S['rail']); out = -1.5 if kind != 'wood' or S['near'] or S['walk'] > 1.6 else -.95; n = max(2, round(w / 2.4)); X = np.linspace(.07, w - .07, n + 1); high = Z[-1] - .15; low = 1 if kind == 'wood' and S['walk'] < 1.6 else 0; ground = S['name'] in ('egypt_port', 'alpine', 'cartagena', 'swahili_stone', 'highland_brick') or S['walk'] < .1; first = 1 if ground else 0; t = .055 if kind != 'lace' else .035
        for x in X: p.box('trim', (x - t, out, Z[1] - .1 if ground else 0), (x + t, out + 2 * t, high), wood); ground and p.beam('trim', (x, 0, Z[1] - .85), (x, out + .12, Z[1] - .16), .09, .10, wood * .9, up=(1, 0, 0))
        for f in range(first, len(Z) - 1):
            z, top = Z[f] if f else s.h['Z'][0] + S['lift'], Z[f + 1]
            f and p.box('trim', (0, out - .03, z - .16), (w, 0, z - .02), wood * .9); f or S['lift'] and p.box('trim', (0, out - .03, z - .12), (w, 0, z), wood * .85)
            if f or S['lift'] or kind == 'veranda' and r.random() < .5:
                c = iron if kind == 'lace' else wood; p.box('trim', (0, out + .01, z + .90), (w, out + .08, z + .95), c); [p.box('trim', (q, out + .035, z), (q + .022, out + .055, z + .90), c, 'td') for q in np.arange(.12, w - .05, .13)] if kind != 'wood' or S['name'] != 'alpine' else p.box('trim', (0, out + .02, z + .05), (w, out + .05, z + .90), wood * 1.1); p.box('trim', (0, out + .01, z + .08), (w, out + .08, z + .12), c)
                if r.random() < S['wash']: s.washing(.2, w - .2, out - .08, z + .92)
                if r.random() < S['pots']: s.pots += [tuple(p.R @ np.array((q, out - .02, z + .85)) + p.o) for q in np.arange(.3, w - .2, .55)]; p.box('trim', (.1, out - .20, z + .70), (w - .1, out, z + .90), '#8a5638')
            fr = top - .20 if f < len(Z) - 2 else high; p.box('trim', (0, out, fr - .14), (w, out + .08, fr), wood)
            for a, b in zip(X, X[1:]):
                if kind == 'lace': [p.box('trim', (q, out + .02, fr - .14 - e), (q + .05, out + .035, fr - .14), iron) for q, e in ((q, .10 + .26 * (2 * (q - a) / (b - a) - 1) ** 4 + .05 * (i % 2)) for i, q in enumerate(np.arange(a, b, .065)))]
                else: [p.beam('trim', (q, out + .04, fr - .62), (q + e, out + .04, fr - .14), .05, .05, wood) for q, e in ((a + .05, .42), (b - .05, -.42))]
        c, m = (lin(S['roofc']) / p.means[S['rooft']] if S['roofc'] else np.ones(3)), S['rooft'] if S['roof'] != 'flat' else 'sheet'; k = SPAN[m]; e = .25; p.face(m, ((0 - .1, out - e, high - .06), (w + .1, out - e, high - .06), (w + .1, .0, high + .40), (-.1, .0, high + .40)), [(0, 0), (w / k, 0), (w / k, -(out - e) / k), (0, -(out - e) / k)], c=c); p.box('trim', (-.1, out - e - .02, high - .17), (w + .1, out - e + .02, high - .05), wood)
    def dress(s, w, d, Z, many, bw, H):
        """Bands, corners, cornices, beams, pipes, wires on the wall."""
        S, p, r, h = s.S, s.p, s.r, s.h; t = h['trim']; con = np.ones(3) * r.uniform(.8, 1.0)
        if S['band'] == 1: [p.box('trim', (0, -.07, z - .06), (w, .01, z + .06), t) for z in Z[1:-1] if z > h['bh'] - .5]
        if S['band'] == 2: [p.box('concrete', (0, -.025, z - .30), (w, .02, z + .02), con) for z in Z[1:]]; k = max(1, round(w / 3.8)); [p.box('concrete', (max(0, w * i / k - .15), -.03, 0), (min(w, w * i / k + .15), .02, H), con) for i in range(k + 1)]
        if S['band'] == 3: [(p.box('trim', (0, -.03, z - .10), (w, .01, z + .02), t), p.box('trim', (0, -.03, z + .28), (w, .01, z + .34), t), [p.beam('trim', (q + (.22 if i % 2 else 0) * 0, -.015, z + (.04 if i % 2 else .26)), (q + .22, -.015, z + (.26 if i % 2 else .04)), .05, .03, t) for i, q in enumerate(np.arange(.02, w - .2, .22))]) for z in Z[1:-1]]
        if S['quoin'] == 1: [p.box('trim', (a, -.035, z), (b, .01, z + .34), t * r.uniform(.93, 1.04)) for i, z in enumerate(np.arange(max(h['bh'], .3), H - .5, .38)) for e in [(.44, .28)[i % 2]] for a, b in ((0, e), (w - e, w))]
        if S['quoin'] == 2: [p.box('trim', (a, -.03, 0), (b, .02, H), t) for a, b in ((-.02, .13), (w - .13, w + .02))]; p.box('trim', (0, -.03, H - .22), (w, .02, H), t)
        if S['beams']:
            c = lin(S['wood']); [p.box('trim', (x - .075, -.03, Z[1]), (x + .075, .01, H), c) for x in np.linspace(.075, w - .075, many + 1)]; [p.box('trim', (0, -.05, z - .10), (w, .01, z + .10), c) for z in Z[1:]]; [p.box('trim', (0, -.028, z), (w, .01, z + .12), c) for f in range(1, len(Z) - 1) for z in (Z[f] + .82,) if 0]
            for f in range(1, len(Z) - 1):
                for i in (0, many - 1): x0, x1 = i * bw, (i + 1) * bw; W = min(S['win'][0], bw - .35); g = (bw - W) / 2; [p.beam('trim', (a, -.012, Z[f] + .1), (b, -.012, Z[f + 1] - .1), .12, .03, c) for a, b in ((x0 + .1, x0 + g - .05), (x1 - .1, x1 - g + .05))]
                [p.beam('trim', (i * bw + bw * .5 + e, -.012, Z[f] + .1), (i * bw + bw * .5 - e, -.012, Z[f] + .62), .09, .03, c) for i in range(many) for e in (.45, -.45)]
        if S['panel']: [p.box('trim', (x - .02, -.012, 0), (x + .02, .01, H), h['pcol'] * .55) for x in np.arange(0, w + .1, bw)]; [p.box('trim', (0, -.012, z - .02), (w, .01, z + .02), h['pcol'] * .55) for z in Z[1:]]
        if S['ribs']: [p.box(h['tile'], (x - .22, -.24, 0), (x + .22, 0, H * r.uniform(.82, 1.06)), h['col']) for x in np.linspace(.25, w - .25, max(2, round(w / 2.6)))]
        if S['bench']: p.box('plaster', (0, -.42, 0), (w * .8, 0, .42), h['col'] * .95)
        if 'beams' in S['top'] and r.random() < .8: [p.rod('trim', [(x, .1, H - .5), (x, -.55, H - .52)], .045, '#6a5238', 6) for x in np.arange(.5, w, .62)]
        k = S['cap']; c = lin(S['cornice']) if S['cornice'] else t
        if k and S['roof'] in ('flat', 'mansard', 'side'):
            for i, (a, b, e) in enumerate(((-.42, -.30, .06), (-.20, -.08, .16), (-.08, .06, .30), (.06, .14, .36))[:4 if k > 1 else 3]): p.box('trim', (-.02, -e, H + a), (w + .02, .02, H + b), c * (1 - .03 * i))
            k > 1 and [p.box('trim', (x, -.24, H - .30), (x + .11, 0, H - .08), c * .92) for x in np.arange(.12, w - .1, .46)]
        s.has('pipes') and (lambda x: (p.rod('trim', [(x, -.08, .1), (x, -.08, H - .2)], .045, h['pcol'] * .8, 7), [p.box('trim', (x - .06, -.13, z), (x + .06, 0, z + .03), h['pcol'] * .55) for z in np.arange(1.2, H, 2.2)]))(.14 if r.random() < .5 else w - .14); s.S['wires'] > 4 and [p.rod('trim', [(q, -.03 - .01 * j, z), ((q + e) / 2, -.05, z - r.uniform(.02, .16)), (e, -.03, z + r.uniform(-.1, .1))], .007, '#26272a', 4) for j, z in enumerate(Z[1] + r.uniform(-.3, .5, 1 + S['wires'] // 6)) for q, e in ((0, w),)]
    def roof(s, w, d, H, floors):
        S, r, p, h = s.S, s.r, s.p, s.h; kind = S['roof']; t = h['trim']; m = S['rooft']; e = S['eave']; c = (lin(S['roofc']) / p.means[m] if S['roofc'] else np.ones(3)) * r.uniform(.88, 1.06); k = SPAN[m]; col, tile = h['ucol'] if h['utile'] else h['col'], h['utile'] or h['tile']; c = c * np.array((.80, .52, .38)) * 1.15 if S['rust'] and r.random() < .75 else c; tan = math.tan(math.radians(S['pitch']))
        def slope(P, along):          # P: eave left, eave right, top right, top left
            P = np.asarray(P, float); L = np.linalg.norm(P[3] - P[0]); a = np.asarray(along, float); u = [float((q - P[0]) @ a) / k for q in P]; up = unit((P[2] + P[3]) / 2 - (P[0] + P[1]) / 2); v = [float((q - P[0]) @ up) / k for q in P]; p.face(m, P, list(zip(u, v)), c=c); p.face('trim', [q - np.array((0, 0, .07)) for q in P[::-1]], c=lin('#5a4a38')); n = np.array((0, 0, .07)); p.face('trim', (P[0] - n, P[1] - n, P[1], P[0]), c=lin(S['wood']) * .8)
        if kind == 'side' and w > 0:
            rh = tan * d / 2; slope(((-.02, -e, H - tan * e), (w + .02, -e, H - tan * e), (w + .02, d / 2, H + rh), (-.02, d / 2, H + rh)), (1, 0, 0)); slope(((w + .02, d + e, H - tan * e), (-.02, d + e, H - tan * e), (-.02, d / 2, H + rh), (w + .02, d / 2, H + rh)), (-1, 0, 0)); [p.face(tile, P, c=col) for P in (((0, d, H), (0, 0, H), (0, d / 2, H + rh)), ((w, 0, H), (w, d, H), (w, d / 2, H + rh)))]; p.box('trim', (-.02, d / 2 - .09, H + rh - .03), (w + .02, d / 2 + .09, H + rh + .06), lin('#8f5a45') if m == 'clay' else '#4a4c4e')
            e > .55 and [p.box('trim', (x, -e + .03, H - tan * e - .16), (x + .08, 0, H - tan * e - .06), lin(S['wood']) * .85) for x in np.arange(.2, w, .55)]; p.rod('trim', [(-.02, -e - .06, H - tan * e - .02), (w + .02, -e - .06, H - tan * e - .02)], .055, '#6d6f6c', 6)
            if S['name'] in ('german_half', 'nordic_harbor', 'pastel_square', 'dutch_canal') and r.random() < .7: s.dormer(w * r.uniform(.3, .6), H, tan, 1.1, tile, col)
        elif kind in ('front', 'step'):
            rh = tan * w / 2 if kind == 'front' else min(tan * w / 2 * 1.55, w * .62); [slope(P, a) for P, a in ((((0 - e, d + .3, H - rh / (w / 2) * e), (0 - e, -e if kind == 'front' else .25, H - rh / (w / 2) * e), (w / 2, -e if kind == 'front' else .25, H + rh), (w / 2, d + .3, H + rh)), (0, -1, 0)), (((w + e, -e if kind == 'front' else .25, H - rh / (w / 2) * e), (w + e, d + .3, H - rh / (w / 2) * e), (w / 2, d + .3, H + rh), (w / 2, -e if kind == 'front' else .25, H + rh)), (0, 1, 0)))]
            if kind == 'front': p.face(tile, ((0, 0, H), (w, 0, H), (w / 2, 0, H + rh)), c=col); p.face(tile, ((w, d, H), (0, d, H), (w / 2, d, H + rh)), c=col); S['beams'] and [p.beam('trim', a, b, .15, .04, S['wood']) for a, b in (((.05, -.02, H + .05), (w / 2, -.02, H + rh - .1)), ((w - .05, -.02, H + .05), (w / 2, -.02, H + rh - .1)), ((w / 2, -.02, H), (w / 2, -.02, H + rh - .1)), ((w * .27, -.02, H), (w * .27, -.02, H + rh * .52)), ((w * .73, -.02, H), (w * .73, -.02, H + rh * .52)), ((w * .2, -.02, H + rh * .42), (w * .8, -.02, H + rh * .42)))]; a = w / 2; [p.box('trim', (a - .45 + q * .5 - .02 * q, -.045, H + .55), (a - .45 + q * .5 + .40, .0, H + 1.45), '#23272b') for q in (0, 1)]; [p.box('trim', (a - .55, -.07, H + z), (a + .55, 0, H + z + .07), t) for z in (.48, 1.45)]
            else:
                k_ = r.choice(('step', 'neck', 'bell')); top = H + rh + .35; Y = (.0, .28); shape = []
                if k_ == 'step': n = 5; shape = [(w / 2 * i / n * .86, H + (top - H) * i / n, H + (top - H) * (i + 1) / n) for i in range(n)]
                elif k_ == 'neck': shape = [(0, H, H + .5), (w * .20, H + .5, top - .5), (w * .26, top - .5, top)]
                else: shape = [(w / 2 * (1 - math.cos(q * math.pi / 2)) ** .8 * .78, H + (top - H) * q, H + (top - H) * (q + .125)) for q in np.arange(0, 1, .125)]
                for a, z0, z1 in shape: p.box(tile, (a, Y[0], z0), (w - a, Y[1], z1), col, 'd'); p.box('trim', (a - .05, -.05, z1 - (.0 if k_ == 'step' else .02)), (w - a + .05, Y[1] + .04, z1 + .07), t)
                z = H + .45; [p.box('trim', (w / 2 - .42, -.03, z + q), (w / 2 + .42, .01, z + q + .9), '#25292c') or p.box('trim', (w / 2 - .50, -.05, z + q - .07), (w / 2 + .50, .01, z + q), t) for q in ((0, 1.25) if top - z > 2.6 else (0,))]; p.box('trim', (w / 2 - .07, -1.0, top - .55), (w / 2 + .07, .1, top - .38), '#3a2a1e'); p.rod('trim', [(w / 2, -.92, top - .55), (w / 2, -.92, top - .80)], .02, '#2a2a2a', 5)
        elif kind == 'hip':
            a = min(w, d) / 2; rh = tan * a; E = H - tan * e; A, B_, C, D = (-e, -e, E), (w + e, -e, E), (w + e, d + e, E), (-e, d + e, E); P, Q = ((a, d / 2, H + rh), (w - a, d / 2, H + rh)) if w >= d else ((w / 2, a, H + rh), (w / 2, d - a, H + rh))
            for f, al in ((((A, B_, Q, P), (1, 0, 0)), ((B_, C, Q, Q), (0, 1, 0)), ((C, D, P, Q), (-1, 0, 0)), ((D, A, P, P), (0, -1, 0))) if w >= d else (((A, B_, P, P), (1, 0, 0)), ((B_, C, Q, P), (0, 1, 0)), ((C, D, Q, Q), (-1, 0, 0)), ((D, A, P, Q), (0, -1, 0)))):
                f = [np.array(q) for q in f]; tri = np.allclose(f[2], f[3]); L = f[:3] if tri else f; al = np.array(al, float); up = unit((f[2] + f[3]) / 2 - (f[0] + f[1]) / 2 + al * -float(((f[2] + f[3]) / 2 - (f[0] + f[1]) / 2) @ al)); p.face(m, L, [(float((q - f[0]) @ al) / k, float((q - f[0]) @ up) / k) for q in L], c=c); p.face('trim', [q - np.array((0, 0, .08)) for q in L[::-1]], c=lin('#5a4a38')); p.face('trim', (f[0] - (0, 0, .10), f[1] - (0, 0, .10), f[1], f[0]), c=lin(S['wood']) * .8)
            [p.beam('trim', a_, b_, .16, .08, lin('#8f5a45') if m == 'clay' else '#55585a', up=(0, 0, 1)) for a_, b_ in ((A, P), (B_, Q if w >= d else P), (P, Q))]
            e > .75 and [p.box('trim', (x, -e + .04, E - .06), (x + .08, .0, E + .05), lin(S['wood']) * .9) for x in np.arange(.1, w, .5)]
        elif kind == 'mansard':
            z, y = H + 2.7, 1.15; [slope(P, a) for P, a in ((((0, .10, H + .1), (w, .10, H + .1), (w, y, z), (0, y, z)), (1, 0, 0)), (((w, d - .1, H + .1), (0, d - .1, H + .1), (0, d - y, z), (w, d - y, z)), (-1, 0, 0)))]; p.face('sheet', ((0, y, z), (w, y, z), (w, d / 2, z + .8), (0, d / 2, z + .8)), c=np.ones(3) * .7); p.face('sheet', ((w, d - y, z), (0, d - y, z), (0, d / 2, z + .8), (w, d / 2, z + .8)), c=np.ones(3) * .7); [p.face('brick', P, c=np.ones(3) * .8) for P in (((0, d - .1, H), (0, .1, H), (0, y, z), (0, d / 2, z + .8), (0, d - y, z)), ((w, .1, H), (w, d - .1, H), (w, d - y, z), (w, d / 2, z + .8), (w, y, z)))]
            for i in range(max(1, round(w / S['bay']))): x = (i + .5) * w / max(1, round(w / S['bay'])); p.box('trim', (x - .68, .10, H + .35), (x + .68, 1.1, H + 2.05), t); p.box('trim', (x - .50, .07, H + .50), (x + .50, .10, H + 1.88), '#23282c'); [p.box('trim', (x + q - .02, .05, H + .5), (x + q + .02, .09, H + 1.88), '#e8e3d6') for q in (-.48, 0, .48)]; p.box('trim', (x - .78, .0, H + 2.05), (x + .78, 1.3, H + 2.17), '#6d7276')
        else: s.flat(kind, w, d, H, tile, col, t)
        if 'chimneys' in S['top']:
            z = H + (2.9 if kind == 'mansard' else tan * d / 2 if kind == 'side' else .4)
            for x in ([.45] if w < 8 else [.45, w - .45]): y = d * r.uniform(.42, .5); L = 1.7 if kind == 'mansard' else 1.0; p.box('brick', (x - .42, y - L / 2, z - .9), (x + .42, y + L / 2, z + 1.2), p.paint('brick', S['tone'][0]) if S['tone'] else (.8, .8, .8)); p.box('trim', (x - .48, y - L / 2 - .06, z + 1.2), (x + .48, y + L / 2 + .06, z + 1.3), t * .8); [p.lathe('trim', [(.12, 0), (.10, .10), (.09, .42), (.12, .46), (0, .46)], (x, y + q, z + 1.3), '#a8674a', 8) for q in np.arange(-L / 2 + .2, L / 2, .34)]
    def dormer(s, x, H, tan, w, tile, col): p = s.p; y = .9; z = H + tan * y; p.box(tile, (x - w / 2, y, z - .1), (x + w / 2, y + 2.4, z + 1.35), col, 'db'); p.box('trim', (x - w / 2 + .15, y - .03, z + .15), (x + w / 2 - .15, y, z + 1.15), '#23282c'); [p.box('trim', (x + q - .025, y - .05, z + .1), (x + q + .025, y, z + 1.2), '#ebe6da') for q in (-w / 2 + .15, 0, w / 2 - .15)]; k = SPAN[s.S['rooft']]; [p.face(s.S['rooft'], P, [(0, 0), (1.5, 0), (1.5, .45), (0, .45)]) for P in (((x - w / 2 - .15, y + 2.6, z + 1.3), (x - w / 2 - .15, y - .2, z + 1.3), (x, y - .2, z + 1.95), (x, y + 2.6, z + 1.95)), ((x + w / 2 + .15, y - .2, z + 1.3), (x + w / 2 + .15, y + 2.6, z + 1.3), (x, y + 2.6, z + 1.95), (x, y - .2, z + 1.95)))]; p.face(tile, ((x - w / 2, y, z + 1.3), (x + w / 2, y, z + 1.3), (x, y, z + 1.9)), c=col)
    def flat(s, kind, w, d, H, tile, col, t):
        S, r, p = s.S, s.r, s.p; par = .85 if kind != 'open' else .0; q = .18; p.face('concrete', ((0, 0, H), (w, 0, H), (w, d, H), (0, d, H)), c=lin(S['roofc']) / p.means['concrete'] if S['roofc'] else np.ones(3) * .85)
        if kind == 'mudtop':
            n = max(6, round(w / .5)); X = np.linspace(0, w, n + 1); T = H + .55 + .10 * np.sin(X * 1.7 + r.uniform(0, 6)) + r.normal(0, .025, n + 1)
            for i in range(n): a, b, za, zb = X[i], X[i + 1], T[i], T[i + 1]; [p.face(tile, P, c=col) for P in (((a, 0, H), (b, 0, H), (b, .02, zb), (a, .02, za)), ((a, .02, za), (b, .02, zb), (b, .24, zb - .05), (a, .24, za - .05)), ((b, .26, H), (a, .26, H), (a, .24, za - .05), (b, .24, zb - .05)))]
            [p.box(tile, a, b, col) for a, b in (((0, 0, H), (.24, d, H + .5)), ((w - .24, 0, H), (w, d, H + .5)))]
        elif kind == 'dome':
            p.box('plaster', (0, 0, H), (w, .22, H + .45), col); n = max(1, round(w / 3.6)); c = p.paint('plaster', '#efe9da')
            for i in range(n):
                R = w / n / 2 - .12; x = w * (i + .5) / n
                if i % 2 == 0: p.lathe('plaster', [(R * math.cos(a), R * .92 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 8)], (x, R + .5, H), c, 18)
                else: A = np.linspace(0, math.pi, 11); [p.face('plaster', ((x - R * math.cos(a), .3, H + R * .85 * math.sin(a)), (x - R * math.cos(b), .3, H + R * .85 * math.sin(b)), (x - R * math.cos(b), d - .4, H + R * .85 * math.sin(b)), (x - R * math.cos(a), d - .4, H + R * .85 * math.sin(a)))[::-1], [(a * R / 3, 0), (b * R / 3, 0), (b * R / 3, d / 3), (a * R / 3, d / 3)], c=c, soft=True) for a, b in zip(A, A[1:])]; p.face('plaster', [(x - R * math.cos(a), .3, H + R * .85 * math.sin(a)) for a in A][::-1], c=c)
            [p.box('trim', (x, -.03, H - .55), (x + .16, 0, H - .39), '#efe8d6') for x in np.arange(.2, w - .2, .32)]; [p.beam('trim', (x, -.02, H + .02), (x + .16, -.02, H + .26), .06, .05, '#efe8d6') or p.beam('trim', (x + .16, -.02, H + .26), (x + .32, -.02, H + .02), .06, .05, '#efe8d6') for x in np.arange(.05, w - .3, .34)]
        elif kind == 'open':
            con = np.ones(3) * .92; nx, ny = max(1, round(w / 3.8)), max(1, round(d / 3.8)); up = r.uniform(.5, 1.3); half = r.random() < .5
            for i in range(nx + 1):
                for j in range(ny + 1):
                    x, y = np.clip(w * i / nx, .15, w - .15), np.clip(d * j / ny, .15, d - .15); p.box('concrete', (x - .15, y - .15, H), (x + .15, y + .15, H + up), con); [p.rod('trim', [(x + a, y + b, H + up - .1), (x + a * 1.4, y + b * 1.3, H + up + r.uniform(.5, .95))], .009, '#6d4530', 4) for a in (-.09, .09) for b in (-.09, .09)]
            if half: [p.box('brick', a, b) for a, b in (((.3, .02, H), (w - .3, .16, H + r.uniform(.4, .9))), ((.02, .3, H), (.16, d - .3, H + .55)))]
        else: [p.box(tile, a, b, col) for a, b in (((0, 0, H), (w, q, H + par)), ((0, d - q, H), (w, d, H + par)), ((0, q, H), (q, d - q, H + par)), ((w - q, q, H), (w, d - q, H + par)))]; p.box('trim', (-.05, -.06, H + par), (w + .05, q + .05, H + par + .09), t)
        z = H; busy = 0
        for what in S['top']:
            x, y = r.uniform(.8, max(.9, w - 1.6)), r.uniform(.6, d * .55)
            if what == 'dish' and r.random() < .9: s.dish(x, .35 + r.uniform(0, .8), z + (par if y < .3 else .35))
            elif what == 'stairs' and w > 5 and r.random() < .85: a = r.uniform(.5, w - 3.4); p.box(tile, (a, d * .42, z), (a + 2.8, d * .42 + 3.2, z + 2.6), col * .95); p.box('trim', (a - .1, d * .42 - .1, z + 2.6), (a + 2.9, d * .42 + 3.3, z + 2.75), t * .9)
            elif what in ('tank', 'bluetank', 'blacktank', 'steeltank'):
                c = dict(tank='#c9c6bb', bluetank='#2f6fa8', blacktank='#1d1e20', steeltank='#b9bdbd')[what]; q = .55; up = z + r.uniform(.5, 1.3); [p.box('trim', (x + a, y + b, z), (x + a + .06, y + b + .06, up), '#5f6060') for a in (-.45, .4) for b in (-.45, .4)]; p.lathe('trim', [(q * .96, 0), (q, .08), (q, .5), (q * 1.02, .55), (q, .6), (q, 1.1), (q * .75, 1.28), (.2, 1.34), (.2, 1.42), (0, 1.43)], (x, y, up), c, 16)
            elif what == 'straw': [p.lathe('mud', [(R_, 0), (R_ * .95, .18), (R_ * .5, .42), (0, .5)], (x_, y_, z), p.paint('mud', '#c2a765'), 9) for x_, y_, R_ in ((x, y + .4, .8), (x + 1.0, y + .7, .6))]
            elif what == 'pigeon' and r.random() < .35: p.lathe('mud', [(1.15, 0), (1.05, 1.5), (.85, 2.9), (.6, 3.8), (.25, 4.3), (0, 4.4)], (w * .5, d * .55, z), (1.08, 1.06, 1.0), 16); [p.box('trim', (w * .5 + math.cos(a) * R_ - .05, d * .55 + math.sin(a) * R_ - .05, z + zz), (w * .5 + math.cos(a) * R_ + .05, d * .55 + math.sin(a) * R_ + .05, z + zz + .10), '#2a1f16') for zz, R_ in ((.9, 1.10), (1.5, 1.05), (2.1, .97), (2.7, .88)) for a in np.arange(0, 6.2, .5)]
            elif what == 'windcatcher' and r.random() < .5: a = w * .6; p.box('mud', (a, d * .4, z), (a + 1.7, d * .4 + 1.7, z + 4.6)); [p.box('trim', (a + .12 + q * .30, d * .4 - .01, z + 2.9), (a + .28 + q * .30, d * .4 + .1, z + 4.3), '#2a2018') for q in range(5)]; p.box('mud', (a - .08, d * .4 - .08, z + 4.6), (a + 1.78, d * .4 + 1.78, z + 4.8))
            elif what == 'flags': [(p.rod('trim', [(a, .3, z), (a, .3, z + 3)], .02, '#8a7a60', 5), [p.face('cloth', ((a + .02, .3, z + 1 + i * .36), (a + .30, .27, z + 1.02 + i * .36), (a + .30, .27, z + 1.34 + i * .36), (a + .02, .3, z + 1.34 + i * .36)), c=lin(q)) for i, q in enumerate(('#c9b13f', '#3f7a4f', '#a8332f', '#e6e2d6', '#3f63a0'))]) for a in (.4, w - .4)]
        s.has('wash') and kind in ('flat', 'open') and H < 14 and s.washing(.6, w - .6, .75, z + 1.75)
    def dish(s, x, y, z): p = s.p; a = 2.2 if s.S['lat'] > 0 else -1; d = unit((.55, -.6, .62)); u = unit(np.cross(d, (0, 0, 1))); v = np.cross(u, d); o = np.array((x, y, z + .75)); K = [[o + (u * math.cos(t) + v * math.sin(t)) * R - d * (.16 - .16 * (R / .45) ** 2) for t in np.arange(13) * math.pi / 6] for R in (.02, .25, .45)]; c = lin('#c9c7be') * s.r.uniform(.6, 1); [(p.face('trim', (K[i][j], K[i + 1][j], K[i + 1][j + 1], K[i][j + 1]), c=c, soft=True), p.face('trim', (K[i][j], K[i][j + 1], K[i + 1][j + 1], K[i + 1][j]), c=c * .8, soft=True)) for i in (0, 1) for j in range(12)]; p.rod('trim', [(x, y, z - .3), (x, y, z + .7)], .025, '#6a6c6c', 6); p.rod('trim', [o - v * .42 - d * .02, o + d * .42], .011, '#6a6c6c', 4); p.box('trim', o + d * .42 - .04, o + d * .42 + .04, '#d6d3c8')
    # ------------------------------------------------------------ the row of houses, the ground, what hangs and stands
    def row(s, q):
        S, r = s.S, s.r; x = -r.uniform(0, 2.5); n = 0
        while x < s.long:
            w = r.uniform(*S['lot']); d = S['deep'] * r.uniform(.9, 1.08); jut = r.normal(0, .10) if S['road'] < 5.5 and not S['near'] and S['roof'] in ('flat', 'mudtop', 'open', 'dome') else 0; floors = int(r.integers(S['floors'][0], S['floors'][1] + 1)); y = s.front + abs(jut); s.p.put(x if q > 0 else x + w, q * y, S['curb'] if S['curb'] else 0, 0 if q > 0 else math.pi); H = s.house(w, d, floors); s.houses.append((x, w, q, y, H, s.h['Z'][1])); S['near'] and s.yard(w, S['near']); x += w + (S['gap'] * r.uniform(.8, 1.25) if S['gap'] else 0)
            if S['gap'] > 1 and x < s.long: s.p.put(x - S['gap'] if q > 0 else x, q * (y + 1.2), S['curb'], 0 if q > 0 else math.pi); S['yard'] in ('wall', 'high', 'low', 'fence') and s.p.box('plaster', (0, 0, 0), (S['gap'], .2, 1.9), s.h['col'])
    def end(s):
        """The street runs into another one: houses stand across its end, so nobody looks into nothing."""
        S, r = s.S, s.r; keep = s.edge, s.trees; x = s.long + max(5.0, S['road'] + 2 * S['walk'] + S['near']); y = s.front + 9 + r.uniform(0, 3)
        while y > -s.front - 9: w = r.uniform(*S['lot']); s.p.put(x + S['near'] + r.uniform(0, .3), y, S['curb'], -math.pi / 2); s.house(w, S['deep'] * .8, int(r.integers(S['floors'][0], S['floors'][1] + 1))); S['near'] and s.yard(w, S['near']); y -= w + S['gap']
        s.edge = keep[0]; s.p.put(0, 0)
    def yard(s, w, near):
        """What lies between the walk and the house."""
        S, p, r = s.S, s.p, s.r; k = S['yard']; gate = r.uniform(.15, .55) * w; gw = 1.2 if k not in ('high', 'fence') else 3.2; G = 'soil' if k in ('grass', 'lawn', 'fence', 'high') else 'flags'; g = lin('#59652f') / p.means['soil'] if k in ('grass', 'lawn') else np.ones(3); W = w + S['gap'] * 1.25; p.face(G, ((-.1, -near, .02), (W, -near, .02), (W, 0, .02), (-.1, 0, .02)), c=g * r.uniform(.92, 1.06)); s.edge.append((k, tuple(p.R @ np.array((0, -near, .02)) + p.o), tuple(p.R @ np.array((W, 0, .02)) + p.o))); p.face('flags' if k != 'lawn' else 'concrete', ((gate, -near, .032), (gate + gw, -near, .032), (gate + gw, 0, .032), (gate, 0, .032)))
        h = dict(wall=1.0, high=2.6, low=.7, block=1.5, fence=.5).get(k, 0); c = s.h['col'] if k != 'block' else np.ones(3) * .92; t = 'plaster' if k != 'block' else 'concrete'; c = p.paint('plaster', '#d8d0bd') if t == 'plaster' and s.h['tile'] != 'plaster' else c
        if h:
            for a, b in ((-S['gap'] * .5, gate), (gate + gw, w + S['gap'] * .6)): b - a > .1 and (p.box(t, (a, -near, 0), (b, -near + .18, h), c), p.box('trim', (a - .02, -near - .03, h), (b + .02, -near + .21, h + .06), s.h['trim'])); k == 'fence' and (p.box('trim', (a, -near + .07, h + .95), (b, -near + .11, h + 1.0), '#26282a'), [p.box('trim', (e, -near + .08, h), (e + .016, -near + .096, h + 1.05), '#26282a', 'td') for e in np.arange(a + .05, b, .13)])
            [p.box(t, (a - .18, -near - .06, 0), (a + .18, -near + .26, h + .35), c) for a in (gate - .1, gate + gw + .1)]; gh = min(max(h, 1.1), 2.5); [p.box('trim', (a, -near + .05, .06), (a + gw / 2 - .02, -near + .09, gh), '#2f3436') for a in (gate + .01, gate + gw / 2 + .01)]
        if k in ('lawn', 'grass', 'fence', 'high') or near > 2.5: s.trees.append((*(p.R @ np.array((gate + gw + (w - gate - gw) * .55, -near * .55, 0)) + p.o), s.pick(S['tree']) if S['tree'] else 'small', r.uniform(0, 6), r.uniform(.75, 1.05)))
    def strip(s, m, Y, Z, x0=-14.0, x1=None, c=(1, 1, 1), years=None, near=4.0):
        x1 = s.long + 30 if x1 is None else x1; X = np.arange(x0, x1 + .01, near); run = np.r_[0, np.cumsum(np.hypot(np.diff(Y), np.diff(Z)))]; k = SPAN.get(m, 1)
        for a, b in zip(X, X[1:]): [s.p.face(m, ((a, Y[j], Z[j]), (b, Y[j], Z[j]), (b, Y[j + 1], Z[j + 1]), (a, Y[j + 1], Z[j + 1])), [(a / k, run[j] / k), (b / k, run[j] / k), (b / k, run[j + 1] / k), (a / k, run[j + 1] / k)], [(run[i] / run[-1], q / 40 + s.past) for i, q in ((j, a), (j, b), (j + 1, b), (j + 1, a))] if years else None, c=c, soft=True) for j in range(len(Y) - 1)]
    def ground(s):
        S, r, p = s.S, s.r, s.p; h = s.half; p.put(0, 0); g = S['ground']; q = np.linspace(-1, 1, 9); end = s.long + 30
        if S['walk'] < .05 and not S['curb']: w = s.front + .15; s.strip(g, q * w, np.where(np.abs(q) < .02, -.035, 0) + .035 * np.abs(q) if g != 'earth' else .05 * np.sin(q * 2.6) * .4 + .04 * np.abs(q) ** 3, years=g == 'asphalt')
        else: s.strip(g, q * h, .075 * (1 - q ** 2), years=g == 'asphalt'); ec = lin(S['earthc']) / p.means['earth'] if S['earthc'] else np.ones(3)
        if S['walk'] >= .05 or S['curb']:
            cb, wk = S['curb'], S['walk']; pc = S['paint_curb']; two = dict(bw=('#d9d5c8', '#26272a'), yb=('#d3a52c', '#26272a'), rw=('#d9d5c8', '#a5332c'), y=('#d3a52c', '#d3a52c')).get(pc)
            for sd in (-1, 1):
                if cb:
                    x = -14.0; i = 0
                    while x < end: l = 1.0; c = lin(two[i % 2]) * r.uniform(.72, 1.0) if two and r.random() < .96 else lin('#a39c90') * r.uniform(.86, 1.1); a, b = sorted((sd * h, sd * (h + .14))); j = r.normal(0, .0011, 2); p.box('trim', (x + .002, a + j[0], -.1), (x + l - .002, b + j[0], cb + j[1]), c, 'bd'); x += l; i += 1
                Y = np.array((sd * (h + (.14 if cb else 0)), sd * (s.front if not S['near'] else s.line))) + (0, sd * .15); Y, Z = (Y, (cb - .01, cb + .015)) if sd > 0 else (Y[::-1], (cb + .015, cb - .01)); s.strip(S['pave'], Y, Z, c=ec if S['pave'] == 'earth' else (1, 1, 1))
        lane = (.62, .42, .10) if S['middle'] == 'y' else (.72, .71, .66); z = .079
        if S['line']: [p.face('lines', ((x, -.06, z), (x + 3, -.06, z), (x + 3, .06, z), (x, .06, z)), c=lane) for x in np.arange(-12, end - 4, 7.5)]
        if S['side']: [p.face('lines', ((x, a, .012), (x + 4, a, .012), (x + 4, a + .13, .012), (x, a + .13, .012)), c=(.72, .71, .66)) for x in np.arange(-12, end - 4, 4.0) for a in (-h + .55, h - .68)]
        p.face('soil', ((-60, -90, -.12), (s.long + 70, -90, -.12), (s.long + 70, 90, -.12), (-60, 90, -.12))); far = lin(S['earthc'] or '#8f7a5c')
    def wires(s):
        S, r, p = s.S, s.r, s.p; p.put(0, 0); s.poles = []
        if not S['pole'] and not S['wires']: return
        if S['pole']:
            y = (s.half + .32) if S['walk'] > .8 else s.half - .22 if S['road'] > 4 and S['walk'] < .1 else s.line - .1; step_ = S['every'] if S['every'] > 18 else 26; k = S['pole']; top = 8.6 if S['floors'][1] > 1 else 7.2
            for i, x in enumerate(np.arange(r.uniform(3, 9), s.long + 24, step_)):
                sd = 1 if not S['walk'] or i % 1 == 0 else -1; Y = y * sd; z = S['curb'] if S['walk'] > .8 else 0; s.poles.append((x, Y, top))
                if k == 'wood': p.lathe('trim', [(.15, 0), (.13, top * .5), (.105, top), (0, top + .02)], (x, Y, z), lin('#6a5644') * r.uniform(.8, 1.15), 10); [p.box('trim', (x - .05, Y - .95, top - q), (x + .05, Y + .95, top - q + .11), '#5c4a3a') for q in (.35, 1.05)[:1 + (S['wires'] > 3)]]
                elif k == 'concrete': p.lathe('concrete', [(.20, 0), (.165, top * .5), (.13, top), (0, top + .01)], (x, Y, z), (1, 1, 1), 12 if S['name'].startswith(('japan', 'korea')) else 4, turn=math.pi / 4); [p.box('trim', (x - .04, Y - .8, top - q), (x + .04, Y + .8, top - q + .08), '#6f7273') for q in (.3, .9, 1.5)[:1 + S['wires'] // 5]]; S['name'].startswith('japan') and [p.box('trim', (x - .168, Y - .168, z + a), (x + .168, Y + .168, z + a + .10), '#d9b52c' if j % 2 else '#1f2022') for j, a in enumerate(np.arange(.7, 1.7, .10))] if 0 else None
                else: p.rod('trim', [(x, Y, z), (x, Y, top)], (.10, .07), '#74787a', 8); p.box('trim', (x - .04, Y - .7, top - .4), (x + .04, Y + .7, top - .32), '#5f6365')
                if S['wires'] > 4 and i % 2 == 0: p.lathe('trim', [(.24, 0), (.25, .05), (.25, .75), (.20, .82), (0, .84)], (x, Y - .42, top - 2.3), '#8a8f8e', 12); p.box('trim', (x - .06, Y - .3, top - 2.0), (x + .06, Y, top - 1.9), '#55595a')
                k != 'wood' and S['wires'] > 8 and p.box('trim', (x - .22, Y - .34, 2.6), (x + .22, Y - .12, 3.5), '#9a9d99')
        black = lin('#17181a'); n = S['wires']
        P = s.poles or [(x, q * s.front * .96, 4.6 + (i % 3) * .5) for i, (x, q) in enumerate([(x, 1 if j % 2 else -1) for j, x in enumerate(np.arange(1, s.long + 20, 9.0))])]
        for a, b in zip(P, P[1:]):
            for i in range(n): lev = i % 3; low = .35 + lev * .62 + (i // 3) * .06; e = r.uniform(-.65, .65); sag = r.uniform(.25, .75) * (b[0] - a[0]) / 26; A, B_ = np.array((a[0], a[1] + e, a[2] - low)), np.array((b[0], b[1] + e, b[2] - low + r.normal(0, .05))); t = np.linspace(0, 1, 9); Q = A + (B_ - A) * t[:, None]; Q[:, 2] -= sag * 4 * t * (1 - t); p.rod('trim', Q, .008 if i % 3 else .014, black, 3)
        for x, w, q, y, H, g in s.houses:          # and one to each house
            if n and P and r.random() < .7: a = min(P, key=lambda e: abs(e[0] - x)); B_ = np.array((x + w * r.uniform(.2, .8), q * (y - .02), min(H - .3, g + r.uniform(.3, 2)))); A = np.array(a) - (0, 0, .6); t = np.linspace(0, 1, 8); Q = A + (B_ - A) * t[:, None]; Q[:, 2] -= .35 * 4 * t * (1 - t); p.rod('trim', Q, .007, black, 3)
    def lamps(s):
        S, p, r = s.S, s.p, s.r; k = S['lamp']; p.put(0, 0); glow = (3.4, 3.0, 2.3)
        if k == 'lantern':
            for i, (x, w, q, y, H, g) in enumerate(s.houses):
                if i % 2 == 0: X, Y, z = x + w * .08 + .2, q * y, min(3.3, H - .6); p.rod('trim', [(X, Y, z + .25), (X, Y - q * .30, z + .42), (X, Y - q * .52, z + .34)], .014, '#1f2022', 6); c = (X, Y - q * .52, z - .12); p.lathe('trim', [(.05, 0), (.09, .03), (.13, .34), (.16, .37), (.05, .47), (0, .48)], c, '#1f2022', 6); p.lathe('lamp', [(.075, .05), (.115, .33), (0, .33)], c, '#f1e3bd', 6)
            return
        if not k or k == 'pole':
            if k: [(p.rod('trim', [(x, Y, 5.4), (x, Y - math.copysign(1.0, Y), 5.75)], .025, '#7b7f80', 6), p.box('trim', (x - .09, Y - math.copysign(1.5, Y), 5.70), (x + .09, Y - math.copysign(.95, Y), 5.80), '#a9adac')) for x, Y, _ in s.poles]
            return
        for i, x in enumerate(np.arange(4, s.long + 20, S['every'])):
            for sd in ((-1, 1) if s.half > 5 else ((-1, 1)[i % 2],)):
                Y = sd * (s.half + .42) if S['walk'] > .9 else sd * (s.line - .15); z = S['curb']; iron = lin('#23272a') if k == 'classic' else lin('#7d8283')
                if k == 'classic': p.lathe('trim', [(.17, 0), (.17, .10), (.12, .16), (.10, .55), (.13, .60), (.055, .72), (.045, 3.1), (.075, 3.16), (.04, 3.24), (.04, 3.4)], (x, Y, z), iron, 12); p.lathe('trim', [(.09, 3.40), (.11, 3.44), (.19, 3.86), (.23, 3.88), (.12, 4.04), (.03, 4.10), (0, 4.2)], (x, Y, z), iron, 6); p.lathe('lamp', [(.10, 3.46), (.175, 3.85), (0, 3.85)], (x, Y, z), '#f1e8cd', 6)
                else:
                    for e in ((-sd,) if k == 'arm' else (-sd, sd)): p.rod('trim', [(x, Y, z), (x, Y, 6.6), (x, Y + e * .25, 7.3), (x, Y + e * 1.5, 7.6)], (.085, .06, .05, .035), iron, 8); p.box('trim', (x - .13, Y + e * 1.4, 7.55), (x + .13, Y + e * 2.05, 7.66), iron); p.box('lamp', (x - .10, Y + e * 1.5, 7.53), (x + .10, Y + e * 2.0, 7.55), '#efe9d6')
    def clutter(s):
        """What people left outside: in groups, near doors, against walls. Trees in their pits."""
        S, r, p = s.S, s.r, s.p; import streetthings as T
        if S['tree']:
            for q in (1, -1):
                if S['near'] and S['yard'] == 'lawn': continue
                y = s.half + .75 if S['walk'] > 1.5 else s.front - .45
                for x in np.arange(r.uniform(2, 7), s.long + 18, S['trees']):
                    if S['walk'] < 1.5 and r.random() < .5: continue
                    k = s.pick(S['tree']); s.trees.append((x + r.normal(0, .4), q * y, S['curb'], k, r.uniform(0, 6.3), r.uniform(.85, 1.12)))
                    if S['walk'] > 1.5: p.put(x, q * y, S['curb'] + .017); p.face('soil', ((-.55, -.5, .004), (.55, -.5, .004), (.55, .5, .004), (-.55, .5, .004))); [p.box('trim', a, b, '#8f897d') for a, b in (((-.62, -.57, 0), (.62, -.50, .05)), ((-.62, .50, 0), (.62, .57, .05)), ((-.62, -.5, 0), (-.55, .5, .05)), ((.55, -.5, 0), (.62, .5, .05)))]
        if not S['things']: return
        for x, w, q, y, H, g in s.houses:
            at = x + r.uniform(.3, max(.4, w - 1.4)); n = int(r.integers(1, 4)) if S['dirt'] > .4 else int(r.integers(0, 3))
            for _ in range(n):
                k = S['things'][int(r.integers(len(S['things'])))]; road = k in ('covered_car', 'cart', 'kiosk') and S['walk'] > .9; Y = (s.half - 1.0 if road else (s.line if S['near'] else y) - T.DEEP.get(k, .35) - .04); room = S['road'] + 2 * S['walk'] - 2 * T.DEEP.get(k, .35)
                if k == 'covered_car' and (S['road'] < 6 or any(abs(at - e) < 5.2 and u == q for e, u in s.__dict__.setdefault('cars', []))): continue
                if k == 'covered_car': s.cars.append((at, q))
                if room < 2.0 or at > x + w - .3: continue
                p.put(at, q * Y, 0 if road else S['curb'], (0 if q > 0 else math.pi) + (r.normal(0, .06) if k not in ('covered_car',) else r.normal(0, .015))); getattr(T, k)(p, r, s) if hasattr(T, k) else None; at += T.WIDE.get(k, .8) + r.uniform(.1, 1.2)
    # ------------------------------------------------------------ out
    def matter(s, m):
        name = 'street ' + m; M = bpy.data.materials.get(name)
        if M: return M
        M = bpy.data.materials.new(name); M.use_nodes = True; t = M.node_tree; n, l = t.nodes, t.links; b = n['Principled BSDF']; v = n.new('ShaderNodeVertexColor'); v.layer_name = 'Color'; I = b.inputs; f = s.tiles
        def pic(p, c, wrap=True): x = n.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(os.path.abspath(p), check_existing=True); x.image.colorspace_settings.name = 'sRGB' if c else 'Non-Color'; x.image.alpha_mode = 'CHANNEL_PACKED'; x.extension = 'REPEAT' if wrap else 'EXTEND'; return x
        def mul(a, c): x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.clamp_result = False; l.new(a, x.inputs[6]); l.new(c, x.inputs[7]); return x.outputs[2]
        if m in SPAN:
            net = n.new('ShaderNodeUVMap'); net.uv_map = 'net'; c = pic(f'{f}/{m}_color.png', True); q = pic(f'{f}/{m}_orm.png', False); k = pic(f'{f}/{m}_normal.png', False); [l.new(net.outputs[0], e.inputs[0]) for e in (c, q, k)]; col = mul(c.outputs[0], v.outputs[0]); e = n.new('ShaderNodeSeparateColor'); l.new(q.outputs[0], e.inputs[0]); rough = e.outputs[1]; y = f'{f}/' + ('road' if m == 'asphalt' else 'weather') + '_years.png'
            if os.path.exists(y) and m in ('asphalt', 'plaster', 'brick', 'concrete', 'ashlar', 'striped', 'mud', 'boards', 'glazed'):
                u = n.new('ShaderNodeUVMap'); u.uv_map = 'years'; a = pic(y, True); l.new(u.outputs[0], a.inputs[0]); w = n.new('ShaderNodeVectorMath'); w.operation = 'SCALE'; w.inputs['Scale'].default_value = 1 / .2140; l.new(a.outputs[0], w.inputs[0]); z = n.new('ShaderNodeSeparateXYZ'); l.new(u.outputs[0], z.inputs[0]); on = n.new('ShaderNodeMath'); on.operation = 'GREATER_THAN'; on.inputs[1].default_value = -5; l.new(z.outputs[0], on.inputs[0]); g = n.new('ShaderNodeMath'); g.operation = 'MULTIPLY'; l.new(on.outputs[0], g.inputs[0]); g.inputs[1].default_value = min(1.0, .35 + s.S['dirt'] * .75) if m != 'asphalt' else 1.0; x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; l.new(g.outputs[0], x.inputs[0]); x.inputs[6].default_value = (1, 1, 1, 1); l.new(w.outputs[0], x.inputs[7]); col = mul(col, x.outputs[2])
            l.new(col, I['Base Color']); l.new(rough, I['Roughness']); q = n.new('ShaderNodeNormalMap'); q.uv_map = 'net'; l.new(k.outputs[0], q.inputs[1]); l.new(q.outputs[0], I['Normal']); I['Specular IOR Level'].default_value = .35
        elif m == 'glass': M.surface_render_method = 'BLENDED'; I['Base Color'].default_value = (.02, .025, .03, 1); I['Roughness'].default_value = .05; I['Alpha'].default_value = .32; I['Specular IOR Level'].default_value = .8
        elif m == 'rooms': net = n.new('ShaderNodeUVMap'); net.uv_map = 'net'; c = pic(f + '/insides_color.png', True); l.new(net.outputs[0], c.inputs[0]); l.new(c.outputs[0], I['Base Color']); I['Roughness'].default_value = 1; I['Specular IOR Level'].default_value = 0
        elif m == 'cloth': l.new(v.outputs[0], I['Base Color']); I['Roughness'].default_value = .95; I['Specular IOR Level'].default_value = .1; z = n.new('ShaderNodeBsdfTranslucent'); l.new(v.outputs[0], z.inputs[0]); x = n.new('ShaderNodeMixShader'); x.inputs[0].default_value = .30; l.new(b.outputs[0], x.inputs[1]); l.new(z.outputs[0], x.inputs[2]); l.new(x.outputs[0], n['Material Output'].inputs[0])
        elif m == 'lines':
            l.new(v.outputs[0], I['Base Color']); I['Roughness'].default_value = .75; g = n.new('ShaderNodeNewGeometry'); a = n.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value = 9; a.inputs['Detail'].default_value = 8; a.inputs['Roughness'].default_value = .75; l.new(g.outputs['Position'], a.inputs[0]); q = n.new('ShaderNodeMath'); q.operation = 'GREATER_THAN'; q.inputs[1].default_value = .43; l.new(a.outputs[0], q.inputs[0]); l.new(q.outputs[0], I['Alpha'])
        elif m == 'lamp': l.new(v.outputs[0], I['Base Color']); l.new(v.outputs[0], I['Emission Color']); I['Emission Strength'].default_value = .25; I['Roughness'].default_value = .3
        else: l.new(v.outputs[0], I['Base Color']); I['Roughness'].default_value = .58; I['Specular IOR Level'].default_value = .35
        return M
    def mesh(s, name='Street', film=True):
        """film: the trim gets dust, rain marks and rubbed edges from dirt.py. For a game leave it off and lay edge decals."""
        if not os.path.exists(f'{s.tiles}/plaster_color.png'): raise SystemExit(f'no surfaces in {s.tiles}: run  python3 scripts/tiles.py world {s.tiles}  once')
        V, F, M, U, Y, C, S_ = [], [], [], [], [], [], []; names = list(s.p.Q); b = 0
        for i, m in enumerate(names):
            q = s.p.Q[m]
            for P in q['P']: F.append(range(b, b + len(P))); b += len(P)
            V += q['P']; U += q['U']; Y += q['Y']; C += q['C']; S_ += q['S']; M += [i] * len(q['P'])
        me = bpy.data.meshes.new(name); me.from_pydata(np.concatenate(V).tolist(), [], [tuple(f) for f in F]); [me.materials.append(s.matter(m)) for m in names]; me.polygons.foreach_set('material_index', np.array(M, 'i4')); me.polygons.foreach_set('use_smooth', np.array(S_, bool)); me.uv_layers.new(name='net').data.foreach_set('uv', np.concatenate(U).astype('f4').ravel()); me.uv_layers.new(name='years').data.foreach_set('uv', np.concatenate(Y).astype('f4').ravel()); c = np.concatenate(C); me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', np.c_[c, np.ones(len(c))].astype('f4').ravel())
        import bmesh
        g = bmesh.new(); g.from_mesh(me); bmesh.ops.remove_doubles(g, verts=g.verts, dist=.0004); g.to_mesh(me); g.free(); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); s.ob = o
        if film: import dirt; k = s.S['dirt']; dirt.dirty(bpy.data.materials['street trim'], dust=.25 * k + .05, rain=.7 * k, mud=.25 * k, wear=.3 * k, damp=.0, foot=.3, size=1.2)
        return o
    def eye(s, high=1.62): S = s.S; off = -.18 * s.half if s.half > 2.5 else 0; return (1.0, off, high + (.0 if S['curb'] else 0)), (min(s.long * .6, 22), off * .2 + .1, high + (1.1 if S['floors'][1] > 3 else .45)), 24 if s.front > 4 else 22
    def light(s, h=None, side=1, off=48, **q):
        """The sun of that hour in that country, with the street turned so that it lies along the street and one row of houses is lit; the lens opens a little for a deep lane. off: degrees between sun and street."""
        import light as L
        tight = (s.S['floors'][0] + s.S['floors'][1]) / 2 * s.S['u'] / (2 * s.front); h = h or (10.6 if tight > 1.2 else 9.2 if tight > .6 else 8.4); n = L.hour(h, s.S['lat'], north=0, make=False, **q); L.hour(h, s.S['lat'], north=side * off - n['turn'], **q); bpy.context.scene.view_settings.exposure += min(1.0, max(0, .55 * math.log2(max(1, tight * 1.3))))
    def plant(s, folder='cache/plants', near=26.0, bark=''):
        """Its trees, a few grown ones placed many times. Those near the lens have built leaves, the others cards."""
        import plants as G
        want = [t for t in s.trees if -4 < t[0] < s.long + 6]; kinds = sorted({t[3] for t in want}); known = {'broad', 'small', 'feather', 'palm', 'toothed', 'lobed'}; out = []
        lawn = [(a, b) for k, a, b in s.edge if k in ('lawn', 'grass') and min(a[0], b[0]) < near]
        if not kinds and not lawn: return out
        use = {k: k if k in known else 'small' for k in kinds}; S = G.sheet(folder, [k for v in sorted(set(use.values())) for k in [v] * 3] + ['grass'] * 2, 2048); wood = G.bark_matter(bark or s.tiles); leaf = G.leaf_matter(S, thin=.45); wide = min(6.5, max(2.6, s.half + s.S['walk'])); high = {'palm': 7.5, 'small': 5.6, 'feather': 6.4}
        for k in kinds:
            made = []
            for i in range(2): h = high.get(use[k], 7.4) * (1 if s.S['walk'] > 1 or s.S['near'] > 2 else .62); t = G.palm(S, h, seed=7 + i, wood=wood) if use[k] == 'palm' else G.tree(S, use[k], h, min(wide, h * .8), 1, 11 + i, clear=.40 if s.S['walk'] > 1 else .30, wood=wood); t.matter = leaf; made.append((t.mesh(f'{k}{i}', link=False), t))
            for j, (x, y, z, kk, turn, size) in enumerate(t for t in want if t[3] == k): o = bpy.data.objects.new(f'{k} {j}', made[j % 2][0].data); o.location = (x, y, z); o.rotation_euler = (0, 0, turn); o.scale = (size,) * 3; bpy.context.scene.collection.objects.link(o); out.append(o)
        if lawn:
            r = np.random.default_rng(6); P = [np.stack([r.uniform(*sorted((a[0], b[0])), n := int(abs((b[0] - a[0]) * (b[1] - a[1])) * 90)), r.uniform(*sorted((a[1], b[1])), n), np.full(n, a[2])], 1) for a, b in lawn]; P = r.permutation(np.concatenate(P)); P = P[r.random(len(P)) < np.clip(1.25 - np.abs(P[:, 0] - 2) / near * 1.3, .03, 1) ** 1.6][:20000]; g = G.tufts(S, P, .15); g.matter = leaf; out.append(g.mesh('Lawn'))
        return out
    def price(s): f = sum(len(P) - 2 for q in s.p.Q.values() for P in q['P']); return dict(style=s.S['name'], houses=len(s.houses), triangles=f, draw_calls=len(s.p.Q))
