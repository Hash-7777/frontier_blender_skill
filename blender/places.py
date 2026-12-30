# Made by Seif Hashish.
"""Places for games, in meters: streets, fronts, far towns, what lies about, where water meets a hull. The pictures come from scripts/tiles.py.

  R = road('out/tiles', 40, 7.5, walk=2.2)         one mesh a surface: road with a camber, curb stones, paved walk; the years map runs its whole length
  F = front('out/tiles', 12, 10, plan)             a wall with true openings, reveals, frames, bars, sills, balconies; rooms behind the glass; four materials for any number of houses
  T = town('out/tiles/town', [(x, y, w, d, floors, turn), ...])      far houses with windows, ten triangles each, one mesh, one material
  P = gather([(0, 0, 0), (40, 0, 0)], 300)          where leaves and dust end up: against an edge, in drifts, a few that got away
  waterline(hull, level=0)                         the wet band and a strip of foam around a hull, from its true cut with the water

Two rules hold every place together: a repeating surface plus one large picture of its years, and nothing lies anywhere without a cause."""
import bpy, json, math, os
import numpy as np
from mathutils import Vector

def _lin(h): c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def build(name, V, F, M=None, uv=None, uv2=None, color=None, mats=(), soft=False):
    """Plain arrays to an object. uv, uv2, color: one row a corner of each face, in the order of the faces."""
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(V, float).tolist(), [], [tuple(int(i) for i in f) for f in F]); [me.materials.append(m) for m in mats]; M is not None and me.polygons.foreach_set('material_index', np.asarray(M, 'i4'))
    for tag, u in (('net', uv), ('years', uv2)): u is not None and me.uv_layers.new(name=tag).data.foreach_set('uv', np.asarray(u, 'f4').ravel())
    color is not None and me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', np.c_[np.asarray(color, 'f4'), np.ones(len(color), 'f4')].ravel()); soft and me.shade_smooth(); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def _pic(n, path, color, clamp=False): t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.abspath(path), check_existing=True); t.image.colorspace_settings.name = 'sRGB' if color else 'Non-Color'; clamp and (setattr(t, 'extension', 'EXTEND'), setattr(t.image, 'alpha_mode', 'CHANNEL_PACKED')); return t
def _mul(t, a, b, k=1.0): m = t.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'MULTIPLY'; m.inputs[0].default_value = 1; t.links.new(a, m.inputs[6]); t.links.new(b, m.inputs[7]); m.clamp_result = False; return m.outputs[2]
def surface(tile, years=None, name=None, bump=1.0, tint=None, wet=None, rain=.0, clock=None):
    """The repeating surface on net 'net', its years on net 'years': color times twice the picture, roughness moved by its alpha. The same two lines go into the game's shader.
    wet: the picture '..._low.png' of tiles.py; rain from 0 to 1: first the ground gets dark, then water stands where it is deep. clock: seconds, and drops fall on it."""
    m = bpy.data.materials.new(name or os.path.basename(tile)); m.use_nodes = True; t = m.node_tree; n, l = t.nodes, t.links; b = n['Principled BSDF']; c = _pic(n, tile + '_color.png', True).outputs[0]; q = n.new('ShaderNodeSeparateColor'); l.new(_pic(n, tile + '_orm.png', False).outputs[0], q.inputs[0]); rough = q.outputs[1]; b.inputs['Specular IOR Level'].default_value = .35
    if years: u = n.new('ShaderNodeUVMap'); u.uv_map = 'years'; y = _pic(n, years + '_years.png', True, True); l.new(u.outputs[0], y.inputs[0]); two = n.new('ShaderNodeVectorMath'); two.operation = 'SCALE'; two.inputs['Scale'].default_value = 1 / .2140; l.new(y.outputs[0], two.inputs[0]); c = _mul(t, c, two.outputs[0]); a = n.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; l.new(y.outputs[1], a.inputs[0]); a.inputs[1].default_value = 1; s = n.new('ShaderNodeMath'); s.operation = 'SUBTRACT'; l.new(rough, s.inputs[0]); s.inputs[1].default_value = .5; l.new(s.outputs[0], a.inputs[2]); rough = a.outputs[0]
    if tint: k = n.new('ShaderNodeRGB'); k.outputs[0].default_value = (*tint, 1); c = _mul(t, c, k.outputs[0])
    l.new(c, b.inputs['Base Color']); l.new(rough, b.inputs['Roughness']); k = n.new('ShaderNodeNormalMap'); k.uv_map = 'net'; k.inputs[0].default_value = bump; l.new(_pic(n, tile + '_normal.png', False).outputs[0], k.inputs[1]); l.new(k.outputs[0], b.inputs['Normal'])
    if rain:
        from surfaces import Surface, N
        S = Surface.__new__(Surface); S.m, S.t, S.n, S.l, S.b, S.I = m, t, n, l, b, b.inputs; g = n.new('ShaderNodeNewGeometry'); S.geo, S.p = g, g.outputs['Position']; q = n.new('ShaderNodeSeparateXYZ'); l.new(S.p, q.inputs[0]); S.x, S.y, S.z = (N(t, o) for o in q.outputs)
        if wet: u = n.new('ShaderNodeUVMap'); u.uv_map = 'years'; w = _pic(n, wet, False, True); l.new(u.outputs[0], w.inputs[0]); low = N(t, w.outputs[0])
        else: low = S.noise(.35, 3, .5) * .8 + S.noise(1.6, 4, .6) * .25 - .02
        low = low + (S.noise(9, 4, .6) - .5) * .05; pool = low.step(1.0 - rain * .62, 1.05 - rain * .62); damp = (low * .5 + rain * 1.1).step(.35, .75); x = n.new('ShaderNodeVectorMath'); x.operation = 'SCALE'; l.new(c, x.inputs[0]); l.new((1 - damp * .42 - pool * .16).sock, x.inputs['Scale']); l.new(x.outputs[0], b.inputs['Base Color']); ro = N(t, rough); l.new((ro * (1 - damp * .50) * (1 - pool) + pool * .025).max(.02).sock, b.inputs['Roughness']); k.inputs[0].default_value = bump; flat = n.new('ShaderNodeMix'); flat.data_type = 'VECTOR'; l.new(pool.sock, flat.inputs[0]); l.new(k.outputs[0], flat.inputs[4]); up = g.outputs['Normal']
        if clock: import waves; r = waves.rings(S, clock, .30 + rain * .5); y = n.new('ShaderNodeBump'); y.inputs['Distance'].default_value = .0035; l.new(r.sock, y.inputs['Height']); up = y.outputs[0]
        l.new(up, flat.inputs[5]); l.new(flat.outputs[1], b.inputs['Normal']); b.inputs['Specular IOR Level'].default_value = .5
    return m
def painted(name='trim', rough=.55, metal=0.0):
    """One material for everything that is only painted: its color sits in the corners of the mesh."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; b = n['Principled BSDF']; v = n.new('ShaderNodeVertexColor'); v.layer_name = 'Color'; m.node_tree.links.new(v.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; return m
class Boxes:
    """Many boxes in one mesh, each with its color."""
    def __init__(s): s.V, s.F, s.C = [], [], []
    def add(s, lo, hi, color, bevel=0): c = color if not isinstance(color, str) else _lin(color); (x, y, z), (X, Y, Z) = lo, hi; b = len(s.V) * 8; s.V.append([(x, y, z), (X, y, z), (X, Y, z), (x, Y, z), (x, y, Z), (X, y, Z), (X, Y, Z), (x, Y, Z)]); s.F += [tuple(b + i for i in f) for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0))]; s.C += [c] * 24
    def mesh(s, name, m=None): return build(name, np.array(s.V).reshape(-1, 3), s.F, color=np.array(s.C), mats=[m or painted()])
def _strip(X, profile, span, long, wide=None):
    """A profile (across, up) pulled along x: faces, net in meters over the span of the tile, years over the whole."""
    P = np.array(profile, float); k = len(P); run = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; V = [(x, *p) for x in X for p in P]; F, U, Y = [], [], []
    for i in range(len(X) - 1):
        for j in range(k - 1): F.append((i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1)); c = [(X[i], run[j]), (X[i + 1], run[j]), (X[i + 1], run[j + 1]), (X[i], run[j + 1])]; U += [(a / span, b / span) for a, b in c]; Y += [(b / run[-1], a / long) for a, b in c]
    return V, F, U, Y
def road(folder, long=40.0, wide=7.5, walk=2.2, curb=.14, years=None, paving='paving', near=4.0, rain=.0, clock=None):
    """The road lies along x, its middle on y = 0. Curbs are single stones that do not quite line up."""
    X = np.arange(0, long + .01, near); w = wide / 2; camber = [(-w + wide * q, .09 * (1 - (2 * q - 1) ** 2)) for q in np.linspace(0, 1, 7)]; V, F, U, Y = _strip(X, camber, 2.0, long); r = np.random.default_rng(2); out = [build('Road', V, F, uv=U, uv2=Y, mats=[surface(folder + '/asphalt', years or folder + '/road', wet=(years or folder + '/road') + '_low.png' if rain else None, rain=rain, clock=clock)], soft=True)]; K = Boxes()
    for s in (-1, 1):
        x = 0
        while x < long - .01: a = min(long, x + r.choice((.8, 1.0, 1.0))); j, h = r.normal(0, .004, 2); y0, y1 = sorted((s * (w - .01), s * (w + .15))); K.add((x + .004, y0 + j, -.1), (a - .004, y1 + j, curb + h), _lin('#a39c90') * r.uniform(.86, 1.1)); x = a
        P = [(s * (w + .15), curb - .012), (s * (w + .15 + walk), curb + .02)]; P = P if s < 0 else P; V, F, U, Y = _strip(X, P if s > 0 else P[::-1], 1.6, long); out.append(build(f'Walk{"L" if s > 0 else "R"}', V, F, uv=U, uv2=Y, mats=[surface(folder + '/' + paving, rain=rain * .8, clock=clock)]))
    out.append(K.mesh('Curbs', painted('stone', .9))); return out
PALE, IRON, WOOD = '#d8d2c4', '#26282a', '#6f7f78'
def front(folder, wide, high, plan, years=None, name='Front', depth=.22, tint=None, seed=1, wall='plaster', wood=None):
    """The wall stands on y = 0 and looks toward -y. plan: the same file tiles.py reads, plus "bars", "balconies", "doors", "shutters", "awnings", "machines": [hole, ...] by number;
    "frames": how wide the band round each window is, "foot": how high the darker foot of the wall goes, "corners": true for blocks at the edges. tint: the paint. wall: plaster, brick or concrete."""
    H = plan.get('holes', []); r = np.random.default_rng(seed); X = sorted({0, wide, *[h[0] for h in H], *[h[0] + h[2] for h in H]}); Z = sorted({0, high, *[h[1] for h in H], *[h[1] + h[3] for h in H]}); V, F, U, Y, M, C = [], [], [], [], [], []
    def quad(p, uv, m, years_=None, c=(1, 1, 1)): b = len(V); V.extend(p); F.append((b, b + 1, b + 2, b + 3)); U.extend(uv); Y.extend(years_ or [(0, 0)] * 4); M.append(m); C.extend([c] * 4)
    for a, b in zip(X, X[1:]):
        for c, d in zip(Z, Z[1:]):
            mx, mz = (a + b) / 2, (c + d) / 2
            if any(h[0] < mx < h[0] + h[2] and h[1] < mz < h[1] + h[3] for h in H): continue
            P = [(a, 0, c), (b, 0, c), (b, 0, d), (a, 0, d)]; quad(P, [(q[0] / 3, q[2] / 3) for q in P], 0, [(q[0] / wide, q[2] / high) for q in P])
    T = Boxes(); quads = []; pale = _lin(plan.get('trim', PALE)); iron = _lin(IRON); G = []; wood_ = _lin(wood or plan.get('wood', WOOD)); own = np.array(tint or (1, 1, 1)) * _lin('#cdbfa8'); fr = plan.get('frames', 0)
    for i, (x, z, w, h) in enumerate(H):
        k = depth; door = i in plan.get('doors', []); s = lambda P: [(q[0] / 3 + q[1] / 3, q[2] / 3) for q in P]; e = lambda P: [(q[0] / wide, q[2] / high) for q in P]
        for P in ([(x, 0, z), (x, k, z), (x, k, z + h), (x, 0, z + h)], [(x + w, k, z), (x + w, 0, z), (x + w, 0, z + h), (x + w, k, z + h)], [(x, 0, z + h), (x, k, z + h), (x + w, k, z + h), (x + w, 0, z + h)], [(x, k, z), (x, 0, z), (x + w, 0, z), (x + w, k, z)]): quad(P, s(P), 0, e(P))
        f = .055; paint = wood_ if door else pale; [T.add(a, b, paint) for a, b in (((x, k - .05, z), (x + f, k, z + h)), ((x + w - f, k - .05, z), (x + w, k, z + h)), ((x, k - .05, z + h - f), (x + w, k, z + h)), ((x, k - .05, z), (x + w, k, z + f)), ((x + w / 2 - .028, k - .045, z), (x + w / 2 + .028, k, z + h)))]
        c = int(r.integers(8)); u0, v0 = c % 4 / 4, .5 - c // 4 / 2; P = [(x, k + .30, z), (x + w, k + .30, z), (x + w, k + .30, z + h), (x, k + .30, z + h)]; quad(P, [(u0 + .004, v0 + .01), (u0 + .246, v0 + .01), (u0 + .246, v0 + .49), (u0 + .004, v0 + .49)], 1); G.append([(x, k - .02, z), (x + w, k - .02, z), (x + w, k - .02, z + h), (x, k - .02, z + h)])
        if fr: [T.add(a, b, pale * 1.02) for a, b in (((x - fr, -.030, z - (0 if door else .02)), (x, .01, z + h + fr)), ((x + w, -.030, z - (0 if door else .02)), (x + w + fr, .01, z + h + fr)), ((x - fr - .02, -.045, z + h), (x + w + fr + .02, .01, z + h + fr)))]
        if i in plan.get('shutters', []):
            for q in (x - fr - w * .47, x + w + fr + .02): T.add((q, -.055, z + .02), (q + w * .45, -.030, z + h - .02), wood_ * r.uniform(.85, 1.1)); [T.add((q + .05, -.066, a), (q + w * .45 - .05, -.055, a + .045), wood_ * .78) for a in np.arange(z + .10, z + h - .12, .075)]
        if i in plan.get('awnings', []):
            cl = [_lin(e) for e in plan.get('cloth', ['#8c3b2e', '#d9cdb4'])]; k_ = 12; [quads.append(([(x - .2 + (w + .4) * j / k_, -.05, z + h + .32), (x - .2 + (w + .4) * (j + 1) / k_, -.05, z + h + .32), (x - .2 + (w + .4) * (j + 1) / k_, -1.05, z + h - .22), (x - .2 + (w + .4) * j / k_, -1.05, z + h - .22)][::-1], cl[j % 2])) or quads.append(([(x - .2 + (w + .4) * j / k_, -1.05, z + h - .22), (x - .2 + (w + .4) * (j + 1) / k_, -1.05, z + h - .22), (x - .2 + (w + .4) * (j + 1) / k_, -1.06, z + h - .40), (x - .2 + (w + .4) * j / k_, -1.06, z + h - .40)][::-1], cl[j % 2] * .9)) for j in range(k_)]
        if i in plan.get('machines', []): q = x + w / 2 - .38; T.add((q, -.36, z - .74), (q + .76, -.04, z - .20), _lin('#c9c6bd')); T.add((q + .08, -.375, z - .68), (q + .50, -.36, z - .26), _lin('#4c4f50')); T.add((q + .03, -.34, z - .80), (q + .73, 0, z - .75), iron)
        if door: [T.add((x + f + (w / 2 - f) * j + .01, k - .035, z + .02), (x + (w / 2 - .02) * (j + 1) + (f if j == 0 else 0) - (.0 if j else f), k - .012, z + h - f), wood_ * .92) for j in (0, 1)]; [T.add((x + w * (.12 + .5 * j), k - .055, z + a), (x + w * (.38 + .5 * j), k - .034, z + b), wood_ * .74) for j in (0, 1) for a, b in ((.18, .90), (1.05, h - .55))]; [T.add((x + w / 2 + q, k - .10, z + 1.0), (x + w / 2 + q + .03, k - .05, z + 1.16), _lin('#b08d4a')) for q in (-.09, .06)]
        if not door: T.add((x - .07, -.07, z - .055), (x + w + .07, .02, z), pale * .92)
        if i in plan.get('bars', []): [T.add((q - .008, -.045, z - .02), (q + .008, -.029, z + h + .02), iron) for q in np.arange(x + .07, x + w, .125)]; [T.add((x - .05, -.05, q - .011), (x + w + .05, -.024, q + .011), iron) for q in (z + .18, z + h - .18)]
        if i in plan.get('balconies', []): a, b = x - .55, x + w + .55; o = -1.05; T.add((a, o, z - .16), (b, 0, z - .02), pale * .88); T.add((a, o, z + .92), (b, o + .05, z + .97), iron); [T.add((q, o, z - .02), (q + .016, o + .016, z + .94), iron) for q in np.arange(a, b, .11)]; [T.add((q, o, z + .92), (q + .05, 0, z + .97), iron) or [T.add((q + .017, y, z - .02), (q + .033, y + .016, z + .94), iron) for y in np.arange(o + .11, -.03, .11)] for q in (a, b - .05)]
    for x, z, w in plan.get('ledges', []): T.add((x, -.09, z), (x + w, .01, z + .10), pale * .95)
    for x in plan.get('pipes', []): T.add((x - .045, -.11, 0), (x + .045, -.02, high), pale * .8); [T.add((x - .06, -.12, q), (x + .06, 0, q + .05), pale * .6) for q in np.arange(1, high, 2.4)]
    [T.add((-e, -e, high + a), (wide + e, .30, high + b), pale * q) for a, b, e, q in ((-.14, -.02, .06, .9), (-.02, .07, .14, 1), (.07, .20, .22, 1.02), (.20, .72, .03, .97), (.72, .80, .08, 1.0))]
    ft = plan.get('foot', 0); doors = sorted((H[i][0] - fr, H[i][0] + H[i][2] + fr) for i in plan.get('doors', [])); gap = [0] + [e for d in doors for e in d] + [wide]
    for a, b in zip(gap[::2], gap[1::2]): ft and b > a and (T.add((a, -.050, 0), (b, 0, ft), own * (.50, .47, .45)), T.add((a, -.070, ft), (b, 0, ft + .05), pale * .85)); T.add((a, -.075, 0), (b, 0, .02), pale * .45)
    if plan.get('corners'): [T.add((a, -.035, z), (b, 0, z + .36), pale * r.uniform(.90, 1.04)) for j, z in enumerate(np.arange(ft + .06, high - .5, .40)) for w_ in [(.42, .26)[j % 2]] for a, b in ((0, w_), (wide - w_, wide))]
    rooms = bpy.data.materials.get('rooms') or bpy.data.materials.new('rooms'); rooms.use_nodes = True; n, l = rooms.node_tree.nodes, rooms.node_tree.links; b = n['Principled BSDF']; b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0; l.new(_pic(n, folder + '/insides_color.png', True).outputs[0], b.inputs['Base Color'])
    g = bpy.data.materials.get('glass') or bpy.data.materials.new('glass'); g.use_nodes = True; b = g.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.02, .025, .03, 1); b.inputs['Roughness'].default_value = .06; b.inputs['Alpha'].default_value = .30; b.inputs['Specular IOR Level'].default_value = .7; g.surface_render_method = 'BLENDED'
    wall_ = build(name, V, F, M, uv=U, uv2=Y, mats=[surface(folder + '/' + wall, years or folder + '/front', name + ' plaster', tint=tint), rooms]); q = np.array(G).reshape(-1, 3); cloth_ = [build(name + '_awning', [e for P, _ in quads for e in P], np.arange(len(quads) * 4).reshape(-1, 4), color=np.repeat(np.array([c for _, c in quads]), 4, 0), mats=[painted('cloth', .9)])] if quads else []; return cloth_ + [wall_, T.mesh(name + '_trim'), build(name + '_glass', q, np.arange(len(q)).reshape(-1, 4), mats=[g])]
PAINTS = ((1.0, .80, .52), (.86, .55, .41), (.97, .90, .76), (.74, .79, .66), (.93, .70, .60), (.70, .77, .84), (1.0, .86, .62), (.66, .50, .42), (.88, .84, .78), (.80, .66, .48))          # ocher, terracotta, sand, sage, rose, gray blue, straw, brown, stone, clay
def town(picture, houses, name='Town', glow=0.0, air=(.30, .40, .55), haze=850.0, eye=None, paints=PAINTS):
    """houses: (x, y, wide, deep, floors, turn). One mesh, one material. eye: from where they are seen; within 70 m a house gets real balconies, a set-back top, tanks and stairs on the roof,
    within 160 m its edges, beyond only walls and roof. air: the color of far shadows. It must be DARKER than a wall in the sun, or distance turns into milk. haze: after how many meters a house is two thirds air."""
    V, F, U, C = [], [], [], []; r = np.random.default_rng(3); info = json.load(open(picture + '.json')); last = -1
    def quad(P, uv, c): b = len(V); V.extend(P); F.append((b, b + 1, b + 2, b + 3)); U.extend(uv); C.extend(c if len(c) == 4 else [c] * 4)
    for x, y, w, d, n, a in houses:
        co, si = math.cos(a), math.sin(a); far = 0 if eye is None else math.dist((x, y), eye[:2]); full = 2 if far < 70 else 1 if far < 160 else 0; col = int(r.integers(4)); pick = int(r.integers(len(paints))); pick = (pick + 1) % len(paints) if pick == last else pick; last = pick; paint = np.array(paints[pick]) * r.uniform(.90, 1.06); swatch = [tuple(info[col]['wall'])] * 4; to = lambda p, q, z: (x + p * co - q * si, y + p * si + q * co, z)
        def block(lo, hi, c): (p, q, z), (P, Q, Z) = lo, hi; k = [to(*e) for e in ((p, q, z), (P, q, z), (P, Q, z), (p, Q, z), (p, q, Z), (P, q, Z), (P, Q, Z), (p, Q, Z))]; [quad([k[e] for e in f], swatch, c) for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0))]
        def walls(p0, q0, p1, q1, f0, f1):
            S = [((p0, q0), (p1, q0)), ((p1, q0), (p1, q1)), ((p1, q1), (p0, q1)), ((p0, q1), (p0, q0))]
            for side, (A, B) in enumerate(S):
                L = math.dist(A, B); many = max(1, round(L / 10)); share = min(1.0, L / 10) if many == 1 else 1.0; at = lambda t, z, A=A, B=B: to(A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t, z); light = paint * (1, .97, .94, .97)[side]
                for j in range(many):
                    u0, u1 = col / 4 + .0012, col / 4 + .25 * share - .0012; f = f0
                    while f < f1: g = 0 if f == 0 else (f - 1) % 7 + 1; run = 1 if g == 0 else min(f1 - f, 8 - g); quad([at(j / many, f * 3.0), at((j + 1) / many, f * 3.0), at((j + 1) / many, (f + run) * 3.0), at(j / many, (f + run) * 3.0)], [(u0, g / 8 + .0006), (u1, g / 8 + .0006), (u1, (g + run) / 8 - .0006), (u0, (g + run) / 8 - .0006)], [light * (.86 if f == 0 else 1)] * 2 + [light] * 2); f += run
                    if full == 2 and side in (0, 2):
                        o = np.array([(B[1] - A[1]) / L, -(B[0] - A[0]) / L])
                        for fl, b0, b1, solid in info[col]['balconies']:
                            for f in range(max(1, f0), f1):
                                if (f - 1) % 7 + 1 != fl or b1 / 10 > share: continue
                                k = L / many / (10 * share); e0, e1 = (np.array(A) + (np.array(B) - np.array(A)) * ((j * L / many + b * k) / L) for b in (b0, b1)); z = f * 3.0; lo = np.minimum(np.minimum(e0, e1), np.minimum(e0 + o * 1.15, e1 + o * 1.15)); hi = np.maximum(np.maximum(e0, e1), np.maximum(e0 + o * 1.15, e1 + o * 1.15)); block((*lo, z - .16), (*hi, z), light * .92); f0_, f1_ = (e0 + o * 1.05, e1 + o * 1.15); lo, hi = np.minimum(f0_, f1_), np.maximum(f0_, f1_); block((*lo, z), (*hi, z + .95), light * .97) if solid else [block((*lo, z + q), (*hi, z + q + .05), (.10, .10, .11)) for q in (.18, .54, .90)]
            quad([to(p0, q0, f1 * 3.0), to(p1, q0, f1 * 3.0), to(p1, q1, f1 * 3.0), to(p0, q1, f1 * 3.0)], swatch, paint * 0 + (.40, .38, .35))
            if full: h = f1 * 3.0; [block((a0, b0, h - .22), (a1, b1, h + .75), paint * .96) for a0, b0, a1, b1 in ((p0 - .14, q0 - .14, p1 + .14, q0 + .16), (p0 - .14, q1 - .16, p1 + .14, q1 + .14), (p0 - .14, q0 + .16, p0 + .16, q1 - .16), (p1 - .16, q0 + .16, p1 + .14, q1 - .16))]
        back = n >= 5 and r.random() < .5; top = n - int(r.integers(1, 3)) if back else n; walls(-w / 2, -d / 2, w / 2, d / 2, 0, top)
        if back: walls(-w / 2 + 1.8, -d / 2 + 1.6, w / 2 - r.uniform(1.5, w * .35), d / 2 - 1.2, top, n)
        if full:
            h = n * 3.0; p, q = r.uniform(-w * .18, w * .10), r.uniform(-d * .12, d * .12); block((p, q, h), (p + 2.6, q + 2.8, h + 2.5), paint * .90)
            if full == 2: [block((p + e, q - 2.1, h + .5), (p + e + 1.0, q - 1.0, h + 1.7), c) for e, c in ((-1.6, (.62, .63, .62)), (.0, (.30, .36, .42)), (1.4, (.62, .63, .62)))]; block((p + 1.2, q + 1.2, h + 2.5), (p + 1.26, q + 1.26, h + 4.6), (.12, .12, .12))
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; n, l = t.nodes, t.links; b = n['Principled BSDF']; v = n.new('ShaderNodeVertexColor'); v.layer_name = 'Color'; l.new(_mul(t, _pic(n, picture + '_color.png', True).outputs[0], v.outputs[0]), b.inputs['Base Color']); q = n.new('ShaderNodeSeparateColor'); l.new(_pic(n, picture + '_orm.png', False).outputs[0], q.inputs[0]); l.new(q.outputs[1], b.inputs['Roughness']); k = n.new('ShaderNodeNormalMap'); k.uv_map = 'net'; l.new(_pic(n, picture + '_normal.png', False).outputs[0], k.inputs[1]); l.new(k.outputs[0], b.inputs['Normal']); b.inputs['Specular IOR Level'].default_value = .4
    if glow: l.new(_pic(n, picture + '_glow.png', True).outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow * 3
    cam = n.new('ShaderNodeCameraData'); e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (*air, 1); e.inputs[1].default_value = 1 - glow * .97; k = n.new('ShaderNodeMath'); k.operation = 'DIVIDE'; l.new(cam.outputs['View Distance'], k.inputs[0]); k.inputs[1].default_value = -haze; z = n.new('ShaderNodeMath'); z.operation = 'EXPONENT'; l.new(k.outputs[0], z.inputs[0]); x = n.new('ShaderNodeMixShader'); l.new(z.outputs[0], x.inputs[0]); l.new(e.outputs[0], x.inputs[1]); l.new(b.outputs[0], x.inputs[2]); l.new(x.outputs[0], n['Material Output'].inputs[0])
    return build(name, V, F, uv=U, color=np.array(C), mats=[m])
def gather(edge, many, side=(0, 1, 0), reach=.16, away=.10, wide=5.0, seed=1):
    """Points on the ground along an edge: thick in drifts against it, thinner outward, a few that got away over the width."""
    r = np.random.default_rng(seed); E = np.array(edge, float); d = E[1] - E[0]; ph = r.uniform(0, 6.3, 3); out = []; side = np.array(side, float)
    while len(out) < many:
        q = r.random(); m = q * np.linalg.norm(d); drift = .5 + .3 * math.sin(m * .9 + ph[0]) + .2 * math.sin(m * 2.7 + ph[1])
        if r.random() < away: out.append(E[0] + d * q + side * r.uniform(0, wide))
        elif r.random() < drift ** 2: out.append(E[0] + d * q + side * (.02 + r.exponential(reach * drift)))
    return np.array(out)
def waterline(o, level=0.0, wide=.22, name=None):
    """Cuts the hull with the water and lays a strip of foam around the cut, broad at the stern. Gives (foam, how far up the wet band goes): paint what is under it darker and smoother."""
    import bmesh
    b = bmesh.new(); b.from_mesh(o.data); b.transform(o.matrix_world); g = bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, level), plane_no=(0, 0, 1)); P = np.array([v.co[:2] for v in g['geom_cut'] if isinstance(v, bmesh.types.BMVert)]); b.free()
    if len(P) < 3: raise SystemExit(f'{o.name} does not touch the water at {level}')
    Q = sorted(map(tuple, np.round(P, 5))); turn = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]); half = lambda Q: [(h := []), [([h.pop() for _ in iter(lambda: len(h) > 1 and turn(h[-2], h[-1], p) <= 0, False)], h.append(p)) for p in Q]][0][:-1]; ring = np.array(half(Q) + half(Q[::-1])); E = np.vstack([ring, ring[:1]]); run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]; at = np.arange(48) / 48 * run[-1]; O = np.stack([np.interp(at, run, E[:, j]) for j in (0, 1)], 1)
    d = np.roll(O, -1, 0) - np.roll(O, 1, 0); D = np.stack([d[:, 1], -d[:, 0]], 1) / np.linalg.norm(d, axis=1, keepdims=True); r = np.random.default_rng(1); w = wide * (1 + .5 * np.sin(np.arange(48) * .92) + r.uniform(-.3, .3, 48)); V = np.vstack([np.c_[O - D * .02, np.full(48, level + .006)], np.c_[O + D * w[:, None], np.full(48, level + .004)]]); F = [(j, 48 + j, 48 + (j + 1) % 48, (j + 1) % 48) for j in range(48)]; U = [q for j in range(48) for q in ((j / 6, 0), (j / 6, 1), ((j + 1) / 6, 1), ((j + 1) / 6, 0))]; return build(name or o.name + '_foam', V, F, uv=U), .08
