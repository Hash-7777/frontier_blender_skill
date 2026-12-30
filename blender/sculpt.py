# Made by Seif Hashish.
"""Living shapes from numbers: a block of small cells that holds the distance to the skin. Pieces melt into each other, dry skin spans
the hollows, wrinkles are pressed in, and only then does it become a mesh. Everything in meters. Runs inside Blender (it brings openvdb).

  c = Clay((-.12, -.14, -.02), (.12, .14, .30), cell=.0016)
  c.rod((0, 0, .02), (0, 0, .20), .045, .030, melt=.012)        a cone with round ends (bones, muscles, fingers, horns)
  c.egg((0, 0, .22), (.075, .095, .10), melt=.02)               an egg
  c.cut_egg((.03, -.08, .23), (.018, .02, .014), melt=.006)     a hollow (eye sockets, a mouth, a dent)
  c.span(.010, skin=.0019)                                      dried skin: bridges every hollow narrower than a ball of 10 mm, then sinks a little
  c.press(field, .0012)                                         relief: field(X, Y, Z) of -1 to 1, in meters (wrinkles, veins, scars)
  o = c.skin('head', material)                                  the mesh, with the point attributes 'rest' (where it was at rest) and 'fold' (0 on a ridge, 1 deep in a fold)

Cells: a face at arm's length 1 to 1.6 mm, a body 3 to 5 mm. The time grows with the number of cells: c.size() says how many.
Give a limb room: what leaves the block is cut off without a word. c.room() names the sides that are touched.
For a game keep this one as the high shape and take the light one from it: game.low_from(), game.bake()."""
import math, numpy as np


class Clay:
    def __init__(s, lo, hi, cell=.002): s.lo, s.h = np.array(lo, 'f4'), float(cell); s.n = np.ceil((np.array(hi) - s.lo) / cell).astype(int) + 1; s.far = 24 * s.h; s.D = np.full(s.n, s.far, 'f4')
    def size(s): return int(np.prod(s.n))
    def _part(s, lo, hi):
        a = np.clip(np.floor((np.asarray(lo) - s.lo) / s.h).astype(int), 0, s.n - 1); b = np.clip(np.ceil((np.asarray(hi) - s.lo) / s.h).astype(int) + 1, 1, s.n)
        return tuple(slice(x, max(x + 1, y)) for x, y in zip(a, b)), [(np.arange(x, max(x + 1, y), dtype='f4') * s.h + l).reshape([-1 if q == i else 1 for q in range(3)]) for i, (x, y, l) in enumerate(zip(a, b, s.lo))]
    def _join(s, sl, d, k, cut=False):
        a = -s.D[sl] if cut else s.D[sl]; k = max(k, 1e-6); w = np.maximum(k - np.abs(a - d), 0) / k; r = np.minimum(a, d) - w * w * k * .25; s.D[sl] = -r if cut else r
    def rod(s, a, b, ra, rb, melt=.005, flat=None, cut=False):
        """flat = (direction, share): thinner that way."""
        a, b = np.array(a, 'f4'), np.array(b, 'f4'); R = max(ra, rb) + 8 * s.h + melt; sl, (X, Y, Z) = s._part(np.minimum(a, b) - R, np.maximum(a, b) + R); u = b - a; p = [X - a[0], Y - a[1], Z - a[2]]; t = np.clip((p[0] * u[0] + p[1] * u[1] + p[2] * u[2]) / (float(u @ u) + 1e-12), 0, 1); q = [p[i] - t * u[i] for i in range(3)]
        if flat: n, f = flat; w = (q[0] * n[0] + q[1] * n[1] + q[2] * n[2]) * (1 / f - 1); q = [q[i] + w * n[i] for i in range(3)]
        s._join(sl, np.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2) - (ra + (rb - ra) * t), melt, cut); return s
    def egg(s, at, half, melt=.005, cut=False):
        at, half = np.array(at, 'f4'), np.array(half, 'f4'); R = half + 8 * s.h + melt; sl, (X, Y, Z) = s._part(at - R, at + R); q = [(v - at[i]) / half[i] for i, v in enumerate((X, Y, Z))]; k0 = np.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2); k1 = np.sqrt((q[0] / half[0]) ** 2 + (q[1] / half[1]) ** 2 + (q[2] / half[2]) ** 2) + 1e-9
        s._join(sl, np.where(k0 < 1e-3, -half.min(), k0 * (k0 - 1) / k1), melt, cut); return s
    def cut_egg(s, at, half, melt=.004): return s.egg(at, half, melt, True)
    def cut_rod(s, a, b, ra, rb, melt=.004): return s.rod(a, b, ra, rb, melt, None, True)
    def path(s, points, radii, melt=.005):
        """Rods from point to point: a tail, a horn, a root, a vein."""
        r = radii if hasattr(radii, '__len__') else [radii] * len(points); [s.rod(p, q, a, b, melt) for p, q, a, b in zip(points, points[1:], r, r[1:])]; return s
    def press(s, field, depth, within=None):
        """within: ((x, y, z), radius) limits it to a place, soft at its rim."""
        sl, (X, Y, Z) = s._part(s.lo, s.lo + s.n * s.h) if not within else s._part(np.array(within[0]) - within[1], np.array(within[0]) + within[1]); f = field(X, Y, Z) * depth
        if within: r = np.sqrt((X - within[0][0]) ** 2 + (Y - within[0][1]) ** 2 + (Z - within[0][2]) ** 2) / within[1]; f = f * np.clip((1 - r) * 3, 0, 1)
        s.D[sl] = s.D[sl] + np.where(np.abs(s.D[sl]) < 10 * s.h, f, 0); return s
    def _grid(s): import openvdb; g = openvdb.FloatGrid(s.far); g.copyFromArray(s.D); return openvdb, g
    def span(s, ball, skin=0.0, keep=None):
        """A ball rolled over the shape from outside cannot enter narrow hollows: that is how dried skin lies on bones. keep: ((place, radius, share), ...) where less of it is wanted (eyes, nose, mouth)."""
        vdb, g = s._grid(); p, _, q = g.convertToPolygons(float(ball), 0.0); r = ball / s.h; g = vdb.FloatGrid.createLevelSetFromPolygons(np.asarray(p, 'f4'), quads=np.asarray(q, 'u4'), halfWidth=r + 5); A = np.zeros_like(s.D); g.copyToArray(A); A = A * s.h + ball + skin; w = 1.0
        for at, rad, share in keep or (): sl, (X, Y, Z) = s._part(s.lo, s.lo + s.n * s.h); w = w * (1 - (1 - share) * np.clip(1.5 - np.sqrt((X - at[0]) ** 2 + (Y - at[1]) ** 2 + (Z - at[2]) ** 2) / rad, 0, 1))
        s.D = (s.D * (1 - w) + A * w).astype('f4'); return s
    def room(s): D = s.D; return [n for n, e in zip(('-x', '+x', '-y', '+y', '-z', '+z'), (D[0], D[-1], D[:, 0], D[:, -1], D[..., 0], D[..., -1])) if e.min() < 0]
    def polygons(s): _, g = s._grid(); p, _, q = g.convertToPolygons(0.0, 0.0); return p * s.h + s.lo, q[:, ::-1]
    def skin(s, name, material=None, smooth=2):
        import bpy
        out = s.room(); out and print(f'{name}: cut off at the sides {", ".join(out)}; give the block more room'); X, Q = s.polygons(); Q = np.asarray(Q); P = X[Q]; Q = Q[:, ::-1] if (np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 1]) * P.mean(1)).sum() < 0 else Q; me = bpy.data.meshes.new(name); me.vertices.add(len(X)); me.vertices.foreach_set('co', np.asarray(X, 'f4').ravel()); me.loops.add(Q.size); me.loops.foreach_set('vertex_index', np.asarray(Q, 'i4').ravel()); me.polygons.add(len(Q)); me.polygons.foreach_set('loop_start', np.arange(0, Q.size, 4, 'i4')); me.update(calc_edges=True); me.validate(); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); X = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', X); X = X.reshape(-1, 3)
        me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', X.ravel()); me.attributes.new('fold', 'FLOAT', 'POINT').data.foreach_set('value', folds(me)); material and me.materials.append(material); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        if smooth: m = o.modifiers.new('calm', 'SMOOTH'); m.factor = .5; m.iterations = smooth
        return o


def folds(me, rounds=6):
    """0 on ridges, .5 on flat skin, 1 deep in a fold: how far each point lies under the middle of its neighbors."""
    n = len(me.vertices); X = np.empty(n * 3, 'f4'); me.vertices.foreach_get('co', X); X = X.reshape(-1, 3); N = np.empty(n * 3, 'f4'); me.vertices.foreach_get('normal', N); N = N.reshape(-1, 3); E = np.empty(len(me.edges) * 2, 'i4'); me.edges.foreach_get('vertices', E); a, b = E.reshape(-1, 2).T; deg = np.bincount(a, minlength=n) + np.bincount(b, minlength=n) + 1e-9; Y = X.copy()
    for _ in range(rounds): Y = np.stack([np.bincount(a, Y[b, k], n) + np.bincount(b, Y[a, k], n) for k in range(3)], 1) / deg[:, None]
    d = ((Y - X) * N).sum(1); d -= np.median(d); return np.clip(.5 + d / (np.percentile(np.abs(d), 96) + 1e-9) * .5, 0, 1).astype('f4')


def cloud(scale, seed=0, layers=4, stretch=(1, 1, 1)):
    """An uneven field of -1 to 1 for press(): cloud(180) for skin of a few millimeters, stretch=(1, .2, 1) for creases that run along y."""
    r = np.random.default_rng(seed); W = [(r.normal(size=(9, 3)) * scale * 1.9 ** k * np.array(stretch), r.uniform(0, 6.28, 9), .55 ** k) for k in range(layers)]
    def f(X, Y, Z):
        o = 0
        for K, p, a in W: o = o + a * sum(np.sin(k[0] * X + k[1] * Y + k[2] * Z + q + 1.7 * np.sin(.37 * (k[1] * X + k[2] * Y + k[0] * Z))) for k, q in zip(K, p)) / 3
        return np.clip(o / 1.6, -1, 1)
    return f
