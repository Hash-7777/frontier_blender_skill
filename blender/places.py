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
def surface(tile, years=None, name=None, bump=1.0, tint=None):
    """The repeating surface on net 'net', its years on net 'years': color times twice the picture, roughness moved by its alpha. The same two lines go into the game's shader."""
    m = bpy.data.materials.new(name or os.path.basename(tile)); m.use_nodes = True; t = m.node_tree; n, l = t.nodes, t.links; b = n['Principled BSDF']; c = _pic(n, tile + '_color.png', True).outputs[0]; q = n.new('ShaderNodeSeparateColor'); l.new(_pic(n, tile + '_orm.png', False).outputs[0], q.inputs[0]); rough = q.outputs[1]; b.inputs['Specular IOR Level'].default_value = .35
    if years: u = n.new('ShaderNodeUVMap'); u.uv_map = 'years'; y = _pic(n, years + '_years.png', True, True); l.new(u.outputs[0], y.inputs[0]); two = n.new('ShaderNodeVectorMath'); two.operation = 'SCALE'; two.inputs['Scale'].default_value = 1 / .2140; l.new(y.outputs[0], two.inputs[0]); c = _mul(t, c, two.outputs[0]); a = n.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; l.new(y.outputs[1], a.inputs[0]); a.inputs[1].default_value = 1; s = n.new('ShaderNodeMath'); s.operation = 'SUBTRACT'; l.new(rough, s.inputs[0]); s.inputs[1].default_value = .5; l.new(s.outputs[0], a.inputs[2]); rough = a.outputs[0]
    if tint: k = n.new('ShaderNodeRGB'); k.outputs[0].default_value = (*tint, 1); c = _mul(t, c, k.outputs[0])
    l.new(c, b.inputs['Base Color']); l.new(rough, b.inputs['Roughness']); k = n.new('ShaderNodeNormalMap'); k.uv_map = 'net'; k.inputs[0].default_value = bump; l.new(_pic(n, tile + '_normal.png', False).outputs[0], k.inputs[1]); l.new(k.outputs[0], b.inputs['Normal']); return m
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
def road(folder, long=40.0, wide=7.5, walk=2.2, curb=.14, years=None, paving='paving', near=4.0):
    """The road lies along x, its middle on y = 0. Curbs are single stones that do not quite line up."""
    X = np.arange(0, long + .01, near); w = wide / 2; camber = [(-w + wide * q, .09 * (1 - (2 * q - 1) ** 2)) for q in np.linspace(0, 1, 7)]; V, F, U, Y = _strip(X, camber, 2.0, long); r = np.random.default_rng(2); out = [build('Road', V, F, uv=U, uv2=Y, mats=[surface(folder + '/asphalt', years or folder + '/road')], soft=True)]; K = Boxes()
    for s in (-1, 1):
        x = 0
        while x < long - .01: a = min(long, x + r.choice((.8, 1.0, 1.0))); j, h = r.normal(0, .004, 2); y0, y1 = sorted((s * (w - .01), s * (w + .15))); K.add((x + .004, y0 + j, -.1), (a - .004, y1 + j, curb + h), _lin('#a39c90') * r.uniform(.86, 1.1)); x = a
        P = [(s * (w + .15), curb - .012), (s * (w + .15 + walk), curb + .02)]; P = P if s < 0 else P; V, F, U, Y = _strip(X, P if s > 0 else P[::-1], 1.6, long); out.append(build(f'Walk{"L" if s > 0 else "R"}', V, F, uv=U, uv2=Y, mats=[surface(folder + '/' + paving)]))
    out.append(K.mesh('Curbs', painted('stone', .9))); return out
PALE, IRON, WOOD = '#d8d2c4', '#26282a', '#6f7f78'
def front(folder, wide, high, plan, years=None, name='Front', depth=.16, tint=None, seed=1):
    """The wall stands on y = 0 and looks toward -y. plan: the same file tiles.py reads, plus "bars": [hole, ...], "balconies": [hole, ...], "doors": [hole, ...] by number."""
    H = plan.get('holes', []); r = np.random.default_rng(seed); X = sorted({0, wide, *[h[0] for h in H], *[h[0] + h[2] for h in H]}); Z = sorted({0, high, *[h[1] for h in H], *[h[1] + h[3] for h in H]}); V, F, U, Y, M, C = [], [], [], [], [], []
    def quad(p, uv, m, years_=None, c=(1, 1, 1)): b = len(V); V.extend(p); F.append((b, b + 1, b + 2, b + 3)); U.extend(uv); Y.extend(years_ or [(0, 0)] * 4); M.append(m); C.extend([c] * 4)
    for a, b in zip(X, X[1:]):
        for c, d in zip(Z, Z[1:]):
            mx, mz = (a + b) / 2, (c + d) / 2
            if any(h[0] < mx < h[0] + h[2] and h[1] < mz < h[1] + h[3] for h in H): continue
            P = [(a, 0, c), (b, 0, c), (b, 0, d), (a, 0, d)]; quad(P, [(q[0] / 3, q[2] / 3) for q in P], 0, [(q[0] / wide, q[2] / high) for q in P])
    T = Boxes(); pale = _lin(plan.get('trim', PALE)); iron = _lin(IRON); G = []
    for i, (x, z, w, h) in enumerate(H):
        k = depth; door = i in plan.get('doors', []); s = lambda P: [(q[0] / 3 + q[1] / 3, q[2] / 3) for q in P]; e = lambda P: [(q[0] / wide, q[2] / high) for q in P]
        for P in ([(x, 0, z), (x, k, z), (x, k, z + h), (x, 0, z + h)], [(x + w, k, z), (x + w, 0, z), (x + w, 0, z + h), (x + w, k, z + h)], [(x, 0, z + h), (x, k, z + h), (x + w, k, z + h), (x + w, 0, z + h)], [(x, k, z), (x, 0, z), (x + w, 0, z), (x + w, k, z)]): quad(P, s(P), 0, e(P))
        f = .055; paint = _lin(WOOD) if door else pale; [T.add(a, b, paint) for a, b in (((x, k - .05, z), (x + f, k, z + h)), ((x + w - f, k - .05, z), (x + w, k, z + h)), ((x, k - .05, z + h - f), (x + w, k, z + h)), ((x, k - .05, z), (x + w, k, z + f)), ((x + w / 2 - .028, k - .045, z), (x + w / 2 + .028, k, z + h)))]
        c = int(r.integers(8)); u0, v0 = c % 4 / 4, .5 - c // 4 / 2; P = [(x, k + .30, z), (x + w, k + .30, z), (x + w, k + .30, z + h), (x, k + .30, z + h)]; quad(P, [(u0 + .004, v0 + .01), (u0 + .246, v0 + .01), (u0 + .246, v0 + .49), (u0 + .004, v0 + .49)], 1); G.append([(x, k - .02, z), (x + w, k - .02, z), (x + w, k - .02, z + h), (x, k - .02, z + h)])
        if not door: T.add((x - .07, -.07, z - .055), (x + w + .07, .02, z), pale * .92)
        if i in plan.get('bars', []): [T.add((q - .008, -.045, z - .02), (q + .008, -.029, z + h + .02), iron) for q in np.arange(x + .07, x + w, .125)]; [T.add((x - .05, -.05, q - .011), (x + w + .05, -.024, q + .011), iron) for q in (z + .18, z + h - .18)]
        if i in plan.get('balconies', []): a, b = x - .55, x + w + .55; o = -1.05; T.add((a, o, z - .16), (b, 0, z - .02), pale * .88); T.add((a, o, z + .92), (b, o + .05, z + .97), iron); [T.add((q, o, z - .02), (q + .016, o + .016, z + .94), iron) for q in np.arange(a, b, .11)]; [T.add((q, o, z + .92), (q + .05, 0, z + .97), iron) or [T.add((q + .017, y, z - .02), (q + .033, y + .016, z + .94), iron) for y in np.arange(o + .11, -.03, .11)] for q in (a, b - .05)]
    for x, z, w in plan.get('ledges', []): T.add((x, -.09, z), (x + w, .01, z + .10), pale * .95)
    for x in plan.get('pipes', []): T.add((x - .045, -.11, 0), (x + .045, -.02, high), pale * .8); [T.add((x - .06, -.12, q), (x + .06, 0, q + .05), pale * .6) for q in np.arange(1, high, 2.4)]
    T.add((-.02, -.05, high), (wide + .02, .30, high + .16), pale); T.add((0, -.035, 0), (wide, 0, .02), pale * .5)
    rooms = bpy.data.materials.get('rooms') or bpy.data.materials.new('rooms'); rooms.use_nodes = True; n, l = rooms.node_tree.nodes, rooms.node_tree.links; b = n['Principled BSDF']; b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0; l.new(_pic(n, folder + '/insides_color.png', True).outputs[0], b.inputs['Base Color'])
    g = bpy.data.materials.get('glass') or bpy.data.materials.new('glass'); g.use_nodes = True; b = g.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.02, .025, .03, 1); b.inputs['Roughness'].default_value = .06; b.inputs['Alpha'].default_value = .30; b.inputs['Specular IOR Level'].default_value = .7; g.surface_render_method = 'BLENDED'
    wall = build(name, V, F, M, uv=U, uv2=Y, mats=[surface(folder + '/plaster', years or folder + '/front', name + ' plaster', tint=tint), rooms]); q = np.array(G).reshape(-1, 3); return [wall, T.mesh(name + '_trim'), build(name + '_glass', q, np.arange(len(q)).reshape(-1, 4), mats=[g])]
def town(picture, houses, name='Town', glow=0.0, air=(.62, .70, .80), haze=260.0):
    """houses: (x, y, wide, deep, floors, turn). One mesh. glow: 0 by day, 1 at night. haze: after how many meters a house is two thirds air."""
    V, F, U = [], [], []; r = np.random.default_rng(3)
    for x, y, w, d, n, a in houses:
        b = len(V); c, s = math.cos(a), math.sin(a); h = n * 3.0; P = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]; V += [(x + p * c - q * s, y + p * s + q * c, z) for z in (0, h) for p, q in P]; col = int(r.integers(4)); at = int(r.integers(0, max(1, 8 - n) + 1)) / 8 if n <= 8 else 0; pane = lambda L: min(1, max(1, round(L / 10)))
        for i in range(4): j = (i + 1) % 4; F.append((b + i, b + j, b + 4 + j, b + 4 + i)); k = min(1.0, (w if i % 2 == 0 else d) / 10); u0, u1 = col / 4 + .002, col / 4 + .248 * k; U += [(u0, at), (u1, at), (u1, at + n / 8), (u0, at + n / 8)]
        F.append((b + 4, b + 5, b + 6, b + 7)); U += [(col / 4 + .02, at + .004)] * 4
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']; l.new(_pic(n, picture + '_color.png', True).outputs[0], b.inputs['Base Color']); q = n.new('ShaderNodeSeparateColor'); l.new(_pic(n, picture + '_orm.png', False).outputs[0], q.inputs[0]); l.new(q.outputs[1], b.inputs['Roughness']); l.new(_pic(n, picture + '_glow.png', True).outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow * 3; cam = n.new('ShaderNodeCameraData'); e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (*air, 1); e.inputs[1].default_value = 1 - glow; k = n.new('ShaderNodeMath'); k.operation = 'DIVIDE'; l.new(cam.outputs['View Distance'], k.inputs[0]); k.inputs[1].default_value = -haze; x = n.new('ShaderNodeMath'); x.operation = 'EXPONENT'; l.new(k.outputs[0], x.inputs[0]); y = n.new('ShaderNodeMath'); y.operation = 'SUBTRACT'; y.inputs[0].default_value = 1; l.new(x.outputs[0], y.inputs[1]); z = n.new('ShaderNodeMixShader'); l.new(y.outputs[0], z.inputs[0]); l.new(b.outputs[0], z.inputs[1]); l.new(e.outputs[0], z.inputs[2]); l.new(z.outputs[0], n['Material Output'].inputs[0]); return build(name, V, F, uv=U, mats=[m])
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
    mid = P.mean(0); a = np.arctan2(*(P - mid).T[::-1]); bins = np.linspace(-math.pi, math.pi, 49); R = np.zeros(48); far = np.linalg.norm(P - mid, axis=1); i = np.clip(np.digitize(a, bins) - 1, 0, 47); np.maximum.at(R, i, far); on = R > 0; k = np.arange(48); R = np.interp(k, k[on], R[on], period=48); t = (bins[:-1] + bins[1:]) / 2; D = np.stack([np.cos(t), np.sin(t)], 1); r = np.random.default_rng(1); w = wide * (1 + .5 * np.sin(t * 7) + r.uniform(-.3, .3, 48)); V = np.vstack([np.c_[mid + D * (R - .02)[:, None], np.full(48, level + .006)], np.c_[mid + D * (R + w)[:, None], np.full(48, level + .004)]]); F = [(j, 48 + j, 48 + (j + 1) % 48, (j + 1) % 48) for j in range(48)]; U = [q for j in range(48) for q in ((j / 6, 0), (j / 6, 1), ((j + 1) / 6, 1), ((j + 1) / 6, 0))]; return build(name or o.name + '_foam', V, F, uv=U), .08
