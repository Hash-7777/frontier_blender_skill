# Made by Seif Hashish.
"""Edge decals: thin strips that lie on the hard edges of things and carry what happens there. Chips, paint rubbed to the metal, splinters; in inner corners dirt, moss, drifts of sand.
No straight line of the computer is left, and the thing below keeps its few triangles and its repeating surface. One sheet, one material, one draw call for a whole place.

  python3 scripts/tiles.py edges cache/tiles/edges          the sheet: eight rows, two meters long, a quarter meter high, 512 dots a meter
  E = Edges('cache/tiles/edges')
  E.wear([wall, steps], 'stone', wide=.07, much=.6)          finds every outer edge of these things by itself; hidden ones are left out
  E.wear([door], 'paint', wide=.02, tint=(.8, .75, .6))          kinds for outer edges: plaster, stone, paint (to the metal), wood
  E.inner([room], 'grime')          every inner corner. Kinds: grime, moss, sand, seam (a bead of filler or weld)
  E.joint([(0, 0, 0), (12, 0, 0)], out=(0, -1, 0), up=(0, 0, 1), kind='sand')          where two things meet that are not one mesh: a wall and the street
  o = E.mesh('Edges')

much: 0 to 1, how much of the edge is hurt; it wanders along the edge by itself. wide: how far the damage may reach, in meters. It is cut out, not see-through: nothing to sort, nothing painted twice."""
import math, os
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROW = dict(plaster=0, stone=1, paint=2, wood=3, grime=4, moss=5, sand=6, seam=7); LONG, HIGH = 2.0, .25
unit = lambda v: np.asarray(v, float) / max(1e-9, float(np.linalg.norm(v)))
def _solid(objs):
    """All corners in the world, points at one place counted as one; and the faces."""
    V, F, b = [], [], 0; g = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        me = o.evaluated_get(g).data; M = o.matrix_world; flip = M.determinant() < 0; V += [tuple(M @ v.co) for v in me.vertices]; F += [tuple(i + b for i in (reversed(p.vertices) if flip else p.vertices)) for p in me.polygons]; b += len(me.vertices)
    V = np.array(V, float).reshape(-1, 3); _, first, back = np.unique(np.round(V / .0004).astype(np.int64), axis=0, return_index=True, return_inverse=True); back = back.ravel(); return V[first], [tuple(int(back[i]) for i in f) for f in F]
def find(objs, angle=35, inner=False, least=.03):
    """Edges where two faces meet at more than angle degrees: [(points a, b, direction of face 1, of face 2, how far each face reaches from the edge)]. Straight neighbors are joined."""
    V, F = _solid(objs); N = []; E = {}
    for i, f in enumerate(F):
        P = V[list(f)]; n = sum((np.cross(P[k] - P[0], P[k + 1] - P[0]) for k in range(1, len(P) - 1)), np.zeros(3)); N.append(n / max(1e-12, np.linalg.norm(n)))
        for a, b in zip(f, f[1:] + f[:1]):
            if a != b: E.setdefault((min(a, b), max(a, b)), []).append(i)
    lim, S = math.cos(math.radians(angle)), []
    for (a, b), q in E.items():
        if len(q) != 2 or N[q[0]] @ N[q[1]] > lim or min(np.linalg.norm(N[q[0]]), np.linalg.norm(N[q[1]])) < .5: continue
        m0, m1 = V[list(F[q[0]])].mean(0), V[list(F[q[1]])].mean(0); out = (m1 - V[a]) @ N[q[0]] < 0
        if out == (not inner): S.append((a, b, N[q[0]], N[q[1]], q[0], q[1]))
    at = {}; [at.setdefault(p, []).append(i) for i, e in enumerate(S) for p in e[:2]]; used, out = set(), []
    same = lambda e, f: (e[2] @ f[2] > .999 and e[3] @ f[3] > .999) or (e[2] @ f[3] > .999 and e[3] @ f[2] > .999)
    for i, e in enumerate(S):
        if i in used: continue
        used.add(i); chain = [e[0], e[1]]; faces = [(e[4], e[5])]
        for end in (1, 0):
            while True:
                p, back = (chain[-1], chain[-2]) if end else (chain[0], chain[1]); d = unit(V[p] - V[back]); nxt = next((j for j in at[p] if j not in used and same(e, S[j]) and unit(V[S[j][0] if S[j][1] == p else S[j][1]] - V[p]) @ d > .999), None)
                if nxt is None: break
                used.add(nxt); q = S[nxt][0] if S[nxt][1] == p else S[nxt][1]; chain.append(q) if end else chain.insert(0, q); faces.append((S[nxt][4], S[nxt][5]) if e[2] @ S[nxt][2] > .999 else (S[nxt][5], S[nxt][4]))
        A, B = V[chain[0]], V[chain[-1]]; L = np.linalg.norm(B - A)
        if L < least: continue
        d = (B - A) / L; reach = []
        for k, n in ((0, e[2]), (1, e[3])): q = V[list(F[faces[0][k]])] - A; s = np.cross(n, d); reach.append(float(np.abs(q @ s).max()))
        out.append((A, B, e[2], e[3], reach[0], reach[1]))
    return out

class Edges:
    def __init__(s, sheet, lift=.0010, seed=1): s.sheet, s.lift, s.r = sheet, lift, np.random.default_rng(seed); s.V, s.F, s.U, s.C, s.N = [], [], [], [], []; s.n = s.count = 0; s.length = 0.0
    def strip(s, A, B, n1, n2, kind, wide=.05, much=.6, tint=(1, 1, 1), w1=9, w2=9, every=1.1, inner=False, miter=True):
        """One edge from A to B. n1, n2: the directions of its two faces. The strip bends over the edge; its shading runs from one face to the other, so that a hard edge catches the light like a round one."""
        A, B, n1, n2 = (np.asarray(q, float) for q in (A, B, n1, n2)); L = float(np.linalg.norm(B - A)); d = (B - A) / max(L, 1e-9); mean = unit(n1 + n2); s1, s2 = np.cross(n1, d), np.cross(n2, d); s1 = s1 * (1 if (s1 @ n2 > 0) == inner else -1); s2 = s2 * (1 if (s2 @ n1 > 0) == inner else -1); w1, w2 = min(wide, w1 * .5), min(wide, w2 * .5)
        k = max(2, int(math.ceil(L / every)) + 1); t = np.linspace(0, L, k); row = ROW[kind]; mid = (row + .5) / 8; dv = lambda w: w / HIGH / 8 * .98; u0 = s.r.uniform(0, 1); turn = 1 if s.r.random() < .5 else -1; hurt = np.clip(.42 + .58 * much + s.r.normal(0, .15, k) * (much < .98), 0, 1.0); hurt[[0, -1]] = np.minimum(1, hurt[[0, -1]] + .12 * (not inner)); cen = s.lift / max(.35, float(mean @ n1)) * mean; V, U, C, N = [], [], [], []
        for i, q in enumerate(t):
            P = A + d * q; cut = lambda w: (min(w, L * .5) if i == 0 else -min(w, L * .5) if i == k - 1 else 0) if miter else 0
            for p, v, n, w in ((P + s1 * w1 + n1 * s.lift + d * cut(w1), -dv(w1), n1, w1), (P + cen, 0, mean, 0), (P + s2 * w2 + n2 * s.lift + d * cut(w2), dv(w2), n2, w2)): V.append(p); U.append((u0 + turn * (q + (cut(w) if w else 0)) / LONG, mid + v)); C.append((*np.clip(tint, 0, 1), hurt[i])); N.append(n)
        b = s.n; up = np.cross(V[1] - V[0], V[3] - V[0]) @ n1 > 0
        for i in range(k - 1):
            for j in (0, 1): f = (b + i * 3 + j, b + i * 3 + j + 1, b + i * 3 + j + 4, b + i * 3 + j + 3); s.F.append(f if up else f[::-1])
        s.V += V; s.U += U; s.C += C; s.N += N; s.n += len(V); s.count += 1; s.length += L
    def _on(s, objs, kind, wide, much, tint, angle, inner, against, least, where, every):
        objs = objs if isinstance(objs, (list, tuple)) else [objs]; V, F = _solid(list({*objs, *(against or [])})); T = BVHTree.FromPolygons([tuple(v) for v in V], F); left = 0
        for A, B, n1, n2, w1, w2 in find(objs, angle, inner, least):
            m = unit(n1 + n2)
            if where and not where((A + B) / 2, m): continue
            if not inner:          # is there air in front of it?
                free = [q for q in (.12, .5, .88) if T.ray_cast(Vector(A + (B - A) * q + m * .004), Vector(m), .05)[0] is None]
                if len(free) < 2: left += 1; continue
            s.strip(A, B, n1, n2, kind, wide, much, tint, w1, w2, every, inner)
        return left
    def wear(s, objs, kind='plaster', wide=.05, much=.6, tint=(1, 1, 1), angle=35, against=None, least=.05, where=None, every=1.1): s._on(objs, kind, wide, much, tint, angle, False, against, least, where, every); return s
    def inner(s, objs, kind='grime', wide=.10, much=.7, tint=(1, 1, 1), angle=35, against=None, least=.05, where=None, every=1.1): s._on(objs, kind, wide, much, tint, angle, True, against, least, where, every); return s
    def joint(s, points, out, up=(0, 0, 1), kind='grime', wide=.12, much=.7, tint=(1, 1, 1), every=.9):
        """out: the direction the wall looks. up: the direction the ground looks."""
        for A, B in zip(points, points[1:]): s.strip(A, B, out, up, kind, wide, much, tint, every=every, inner=True, miter=False)
        return s
    def matter(s, name='edges'):
        m = bpy.data.materials.get(name)
        if m: return m
        m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']
        def pic(tag, c): x = n.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(os.path.abspath(f'{s.sheet}_{tag}.png'), check_existing=True); x.image.colorspace_settings.name = 'sRGB' if c else 'Non-Color'; x.image.alpha_mode = 'CHANNEL_PACKED' if c else 'NONE'; return x
        t = pic('color', True); v = n.new('ShaderNodeVertexColor'); v.layer_name = 'Color'; k = n.new('ShaderNodeMix'); k.data_type = 'RGBA'; k.blend_type = 'MULTIPLY'; k.inputs[0].default_value = 1; l.new(t.outputs[0], k.inputs[6]); l.new(v.outputs[0], k.inputs[7]); l.new(k.outputs[2], b.inputs['Base Color']); a = n.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; l.new(t.outputs[1], a.inputs[0]); l.new(v.outputs[1], a.inputs[1]); g = n.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .5; l.new(a.outputs[0], g.inputs[0]); l.new(g.outputs[0], b.inputs['Alpha'])
        q = n.new('ShaderNodeSeparateColor'); l.new(pic('orm', False).outputs[0], q.inputs[0]); l.new(q.outputs[1], b.inputs['Roughness']); l.new(q.outputs[2], b.inputs['Metallic']); r = n.new('ShaderNodeNormalMap'); r.uv_map = 'net'; l.new(pic('normal', False).outputs[0], r.inputs[1]); l.new(r.outputs[0], b.inputs['Normal']); m.surface_render_method = 'DITHERED'; m.use_backface_culling = True; return m
    def mesh(s, name='Edges'):
        """One object. In a game: no shadows from it, gone beyond about 25 m, drawn with a small offset toward the lens."""
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in s.V], [], s.F); me.materials.append(s.matter()); l = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', l); me.uv_layers.new(name='net').data.foreach_set('uv', np.array(s.U, 'f4')[l].ravel()); me.color_attributes.new('Color', 'BYTE_COLOR', 'POINT').data.foreach_set('color', np.array(s.C, 'f4').ravel()); me.shade_smooth(); me.normals_split_custom_set_from_vertices([tuple(q) for q in s.N]); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False; o['gone_from_meters'] = 25.0; return o
    def price(s): return dict(edges=s.count, meters=round(s.length, 1), triangles=len(s.F) * 2, draw_calls=1, materials=1)
