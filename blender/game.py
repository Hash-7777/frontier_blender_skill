# Made by Seif Hashish.
"""Assets a game can afford, made and MEASURED in Blender. Nothing here is a guess: every function returns or prints numbers.

  low  = low_from(high, 'lantern', tris=3000)     one light mesh from the full model: hidden faces gone, flat parts flat, outline kept
  unfold(low, size=1024)                          a net for the texture: even density, room between islands, hard edges on borders only
  maps = bake(high, low, 'out/maps', size=1024)   color, normal, occlusion+roughness+metal in one file, glow if anything glows
  dress(low, maps)                                one material that every engine reads
  L    = lods(low, (.5, .25, .1))                 lighter copies, each with the distance from which nobody can see the change
  C    = colliders(low, 'pieces', 4)              box, capsule, hull, or a few hulls
  body(C, 'steel', .06)                           its weight, its balance, when it tips, when it is too fast for the physics
  export([low, *L, *C], 'out/lantern', 'y-up')    'y-up' 'y-up-left' 'cm-z-up' 'web'
  facts(low); check(low, 'prop')                  what it costs; what is wrong with it

For living and moving things: weights(o), loop_gap(rig, clip), ground_speed(rig, clip, feet), wind(o), far_card(o, folder). For kits: snap(o, grid), trips(floors).
scripts/game_asset.py runs all of it from one folder. Why each number: guides/game/."""
import bpy, bmesh, heapq, math, os
import numpy as np
from bl_kit import chip
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

# most triangles of the nearest version, textures' longest side, most materials, for a mid-range machine; phone: a third, see guides/game/budgets.md
BUDGET = dict(small=(500, 512, 1), prop=(5000, 1024, 1), hero=(25000, 2048, 2), module=(1500, 1024, 1), weapon=(18000, 2048, 2), vehicle=(60000, 2048, 4), character=(45000, 2048, 4), crowd=(6000, 1024, 1), plant=(6000, 1024, 2), rock=(3000, 1024, 1))
TARGET = {'y-up': dict(file='glb', green='POS_Y'), 'web': dict(file='glb', green='POS_Y'), 'y-up-left': dict(file='fbx', green='POS_Y'), 'cm-z-up': dict(file='fbx', green='NEG_Y')}


# ---------------------------------------------------------------- looking at a mesh
def solid(o, name=None, world=True):
    """A plain copy with its modifiers worked in and, with world, its place, turn and size too."""
    d = bpy.context.evaluated_depsgraph_get(); m = bpy.data.meshes.new_from_object(o.evaluated_get(d), preserve_all_data_layers=True, depsgraph=d); c = bpy.data.objects.new(name or o.name, m); world and m.transform(o.matrix_world); world and o.matrix_world.determinant() < 0 and m.flip_normals(); bpy.context.scene.collection.objects.link(c); return c
def arrays(o):
    m = o.data; m.calc_loop_triangles(); T = np.empty(len(m.loop_triangles) * 3, 'i4'); m.loop_triangles.foreach_get('loops', T); V = np.empty(len(m.vertices) * 3, 'f4'); m.vertices.foreach_get('co', V); W = np.empty(len(m.loops), 'i4'); m.loops.foreach_get('vertex_index', W); return V.reshape(-1, 3), W, T.reshape(-1, 3)
def areas(o):
    V, W, T = arrays(o); P = V[W[T]] * np.array(o.scale); return .5 * np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
def uvs(o):
    u = o.data.uv_layers.active
    if not u: return None
    U = np.empty(len(o.data.loops) * 2, 'f4'); u.data.foreach_get('uv', U); return U.reshape(-1, 2)
def chip_vertices(o):
    """What the graphics chip really works on: a vertex counts again for every net border, hard edge and material that meets in it."""
    m = o.data; V, W, T = arrays(o); N = np.empty(len(m.loops) * 3, 'f4'); m.corner_normals.foreach_get('vector', N); U = uvs(o); M = np.empty(len(m.polygons), 'i4'); m.polygons.foreach_get('material_index', M); n = np.empty(len(m.polygons), 'i4'); m.polygons.foreach_get('loop_total', n)
    K = np.concatenate([W[:, None], np.round(N.reshape(-1, 3) * 200).astype('i4'), np.repeat(M, n)[:, None]] + ([np.round(U * 16384).astype('i4')] if U is not None else []), 1); return len(np.unique(K, axis=0))
def tree(o): V, W, T = arrays(o); return BVHTree.FromPolygons([tuple(v) for v in V], [tuple(t) for t in W[T]])
def net_use(o, g=512):
    """Shares of the texture: used, and laid over each other. Each material has a texture of its own: the largest one is counted for use, the worst for overlap."""
    U = uvs(o)
    if U is None: return 0.0, 0.0
    _, _, T = arrays(o); Mi = np.empty(len(T), 'i4'); o.data.loop_triangles.foreach_get('material_index', Mi); A = areas(o); main = max(set(Mi.tolist()), key=lambda k: A[Mi == k].sum()) if len(Mi) else 0; got = {}
    for k in set(Mi.tolist()):
        H = np.zeros((g, g), 'i2')
        for a, b, c in U[T[Mi == k]] * g:
            x0, y0 = np.maximum(np.floor(np.minimum(np.minimum(a, b), c) - .5), 0).astype(int); x1, y1 = np.minimum(np.ceil(np.maximum(np.maximum(a, b), c) + .5), g).astype(int); d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if x1 <= x0 or y1 <= y0 or abs(d) < 1e-9: continue
            X, Y = np.arange(x0, x1)[None] + .5, np.arange(y0, y1)[:, None] + .5; s = ((X - a[0]) * (c[1] - a[1]) - (Y - a[1]) * (c[0] - a[0])) / d; t = ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) / d; H[y0:y1, x0:x1] += (s > .001) & (t > .001) & (s + t < .999)
        got[k] = float((H > 0).mean()), float((H > 1).sum() / max(1, (H > 0).sum()))
    return got.get(main, (0.0, 0.0))[0], max((v[1] for v in got.values()), default=0.0)

def facts(o, size=1024):
    m = o.data; V, W, T = arrays(o); A = areas(o); b = bmesh.new(); b.from_mesh(m); lost = sum(1 for v in b.verts if not v.link_faces); open_ = sum(1 for e in b.edges if len(e.link_faces) == 1); many = sum(1 for e in b.edges if len(e.link_faces) > 2); twin = len(bmesh.ops.find_doubles(b, verts=b.verts, dist=1e-5)['targetmap']); against = sum(1 for e in b.edges if e.is_manifold and not e.is_contiguous); b.free(); D = np.array(o.dimensions)
    f = dict(name=o.name, triangles=len(T), vertices=len(V), chip_vertices=chip_vertices(o), materials=len({p.material_index for p in m.polygons}), size=[round(float(x), 4) for x in D], scale_applied=all(abs(s - 1) < 1e-4 for s in o.scale), loose=lost, open_edges=open_, bad_edges=many, doubles=twin, turned_faces=against, empty_faces=int((A < 1e-10).sum()), slots=len(o.material_slots))
    U = uvs(o)
    if U is not None:
        P = U[T]; q = .5 * np.abs((P[:, 1, 0] - P[:, 0, 0]) * (P[:, 2, 1] - P[:, 0, 1]) - (P[:, 1, 1] - P[:, 0, 1]) * (P[:, 2, 0] - P[:, 0, 0])); ok = (A > 1e-10) & (q > 1e-12); d = np.sqrt(q[ok] / A[ok]) * size; w = A[ok]; use, over = net_use(o)
        if len(d): i = np.argsort(d); c = np.cumsum(w[i]) / w.sum(); f.update(texels_per_meter=round(float(d[i][np.searchsorted(c, .5)])), density_spread=round(float(d[i][min(len(d) - 1, np.searchsorted(c, .95))] / max(1e-6, d[i][np.searchsorted(c, .05)])), 2))
        f.update(net_used=round(use, 3), net_overlap=round(over, 3), outside=bool((U < -1e-3).any() or (U > 1.001).any()))
    return f

def check(o, kind='prop', size=None, budget=None):
    """(faults, notes): faults must be mended before the asset ships, notes are worth a look."""
    most, tex, mats = budget or BUDGET[kind]; f = facts(o, size or tex); bad, look = [], []; say = lambda c, t, w=bad: c and w.append(t)
    say(f['triangles'] > most, f"{f['triangles']} triangles, the budget of a {kind} is {most}"); say(f['materials'] > mats, f"{f['materials']} materials, {mats} at most: each is one more draw call"); say(not f['scale_applied'], 'its scale is not applied: physics, light and children will be wrong'); say(f['loose'], f"{f['loose']} loose points"); say(f['doubles'], f"{f['doubles']} points lie on others: weld them"); say(f['bad_edges'], f"{f['bad_edges']} edges with more than two faces"); say(f['turned_faces'], f"{f['turned_faces']} edges where one face looks in and its neighbor out"); say(f['empty_faces'], f"{f['empty_faces']} faces without area")
    say(f['open_edges'], f"{f['open_edges']} open edges: fine for cloth, leaves and walls seen from one side, holes elsewhere", look); say(f['chip_vertices'] > 1.6 * f['vertices'], f"the chip sees {f['chip_vertices']} vertices, the mesh has {f['vertices']}: too many net borders or hard edges", look); say(f['slots'] > f['materials'], 'material slots nothing uses', look); say(max(f['size']) > 60 or max(f['size']) < .01, f"it is {max(f['size'])} m long: is the size true?", look)
    if 'net_used' not in f: bad.append('no net for the texture (UV)')
    else: say(f['outside'], 'the net leaves the texture', look); say(f['net_overlap'] > .02, f"{f['net_overlap']:.0%} of the net lies over itself: right only for mirrored or repeated parts, wrong for baked shadows", look); say(f['net_used'] < .5, f"only {f['net_used']:.0%} of the texture is used", look); say(f.get('density_spread', 1) > 2.2, f"the texture is {f.get('density_spread')} times finer in some places than in others", look)
    return bad, look


# ---------------------------------------------------------------- from the full model to a light one
def _only(o):
    for q in bpy.context.selected_objects: q.select_set(False)
    o.hide_set(False); o.select_set(True); bpy.context.view_layer.objects.active = o
def _edit(o, fn):
    _only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    try: fn()
    finally: bpy.ops.object.mode_set(mode='OBJECT')
def join(objs, name):
    """One mesh from many, modifiers worked in. The originals stay."""
    C = [solid(o) for o in objs if o.type in ('MESH', 'CURVE', 'FONT', 'SURFACE')]
    for q in bpy.context.selected_objects: q.select_set(False)
    for c in C: c.select_set(True)
    bpy.context.view_layer.objects.active = C[0]; len(C) > 1 and bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = o.data.name = name; return o
def weld(o, dist=1e-5):
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=dist); bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=1e-6); [b.verts.remove(v) for v in [v for v in b.verts if not v.link_faces]]; b.to_mesh(o.data); b.free(); return o
def outward(o):
    """Closed parts whose skin looks inward are turned round: an engine draws only the side that looks at the player. Returns how many were wrong."""
    b = bmesh.new(); b.from_mesh(o.data); b.normal_update(); n = 0
    for P in _patches(b, set()):
        if any(len(e.link_faces) != 2 for f in P for e in f.edges): continue
        v = sum(f.calc_center_median().dot(f.normal) * f.calc_area() for f in P)
        if v < 0: bmesh.ops.reverse_faces(b, faces=P); n += 1
    n and b.to_mesh(o.data); b.free(); return n
def drop_hidden(o, rays=26):
    """Faces no light and no eye can reach, because other parts close them in, cost work and texture. Out with them."""
    t = tree(o); g = (1 + 5 ** .5) / 2; D = [Vector((math.cos(2 * math.pi * i / g) * math.sqrt(1 - z * z), math.sin(2 * math.pi * i / g) * math.sqrt(1 - z * z), z)) for i in range(rays * 2) for z in [1 - (2 * i + 1) / (2 * rays)]]; far = max(o.dimensions) * 3; gone = []
    for p in o.data.polygons:
        n = p.normal; pts = [p.center] + [p.center.lerp(o.data.vertices[v].co, .8) for v in p.vertices]
        up = max(2e-5, .1 * math.sqrt(p.area))
        if not any(t.ray_cast(c + n * up + d * 2e-5, d, far)[0] is None for c in pts for d in D if d.dot(n) > .05): gone.append(p.index)
    b = bmesh.new(); b.from_mesh(o.data); b.faces.ensure_lookup_table(); lost = set(gone)
    for _ in range(3 if len(b.faces) > 8000 else 1): lost -= {i for i in lost if any(f.index not in lost for v in b.faces[i].verts for f in v.link_faces)} if len(lost) < len(b.faces) else set()          # a pit in a rough skin is not hidden: what touches something seen stays
    gone = [f.index for P in _patches(b, set()) for f in P if f.index in lost or all(q.index in set_ for q in P)] if (set_ := set(gone)) else []
    bmesh.ops.delete(b, geom=[b.faces[i] for i in gone], context='FACES'); b.to_mesh(o.data); b.free(); return len(gone)
def lighter(o, tris, flat=2.0):
    """Down to so many triangles. Flat stretches go first, they cost nothing to lose; then the edges that change the shape least."""
    _only(o)
    if flat: m = o.modifiers.new('flat', 'DECIMATE'); m.decimate_type = 'DISSOLVE'; m.angle_limit = math.radians(flat); m.delimit = {'MATERIAL', 'SHARP'}; bpy.ops.object.modifier_apply(modifier='flat')
    t = o.modifiers.new('tri', 'TRIANGULATE'); t.keep_custom_normals = False; bpy.ops.object.modifier_apply(modifier='tri')
    for _ in range(4):
        n = len(o.data.polygons)
        if n <= tris: break
        m = o.modifiers.new('less', 'DECIMATE'); m.ratio = max(.005, tris / n * .995); m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='less')
    return weld(o, 1e-6)
def drop_small(o, share=.015, keep=.90):
    """Loose parts that from afar are less than a dot (wires, screws, handles) go whole: a collapsed wire looks like a splinter. At least 'keep' of the surface stays."""
    b = bmesh.new(); b.from_mesh(o.data); P = sorted(((sum(f.calc_area() for f in p), p) for p in _patches(b, set())), key=lambda x: x[0]); all_ = sum(a for a, _ in P); lost, out = 0, []
    for a, p in P[:-1]:
        if a > share * all_ or lost + a > (1 - keep) * all_: break
        lost += a; out += p
    out and bmesh.ops.delete(b, geom=out, context='FACES'); b.to_mesh(o.data); b.free(); return len(out)
def smooth(o, angle=40): [setattr(p, 'use_smooth', True) for p in o.data.polygons]; o.data.set_sharp_from_angle(angle=math.radians(angle)); return o
def low_from(objs, name, tris=5000, hidden=True):
    """The better way is to build the light model from the same numbers with fewer sides. This is the quick way, good for props, rocks and sculpted things; a face that must talk needs its loops laid by hand (guides/game/mesh.md)."""
    o = weld(join(objs if isinstance(objs, (list, tuple)) else [objs], name)); outward(o); before = len(arrays(o)[2]); out = drop_hidden(o) if hidden and before < 400000 else 0; lighter(o, tris); hidden and before >= 400000 and drop_hidden(o); smooth(o); print(f'{name}: {before} triangles became {len(o.data.polygons)}, {out} hidden faces left out'); return o
def distance(a, b, most=20000):
    """How far two shapes stand apart, in meters: the worst hundredth is left out, one lost bolt is not the outline."""
    def one(p, q):
        V, W, T = arrays(p); P = np.concatenate([V, V[W[T]].mean(1)]); P = P[np.random.default_rng(1).permutation(len(P))[:most]]; t = tree(q); d = [t.find_nearest(Vector(x)) for x in P]; return np.array([x[3] for x in d if x[3] is not None])
    return float(np.percentile(np.concatenate([one(a, b), one(b, a)]), 99))


# ---------------------------------------------------------------- the net and the texture
def _patches(b, cut):
    """Faces that hang together without crossing a cut."""
    seen, out = set(), []
    for f in b.faces:
        if f in seen: continue
        q, P = [f], []; seen.add(f)
        while q:
            g = q.pop(); P.append(g)
            for e in g.edges:
                if e not in cut and len(e.link_faces) == 2:
                    h = e.link_faces[0] if e.link_faces[1] is g else e.link_faces[1]
                    if h not in seen: seen.add(h); q.append(h)
        out.append(P)
    return out
def _grow(F, angle, least=.012):
    """Cuts for a rough or soft skin: large pieces grown from the broadest face outward, over every small bump, until the skin has really turned away."""
    N = {f: f.normal * f.calc_area() for f in F}; side = {f: [(g, e) for e in f.edges for g in e.link_faces if g is not f and g in N] for f in F}
    for _ in range(3): N = {f: sum((N[g] for g, _ in side[f]), N[f] * 1.0) for f in F}
    N = {f: n.normalized() for f, n in N.items()}; of, area, turn = {}, {}, math.cos(math.radians(max(angle, 45)))
    for f in sorted(F, key=lambda f: -f.calc_area()):
        if f in of: continue
        k = len(area); area[k] = 0.0; mean = Vector(); H = [(0.0, f.index, f)]
        while H:
            _, _, g = heapq.heappop(H)
            if g in of or (mean.length > 0 and N[g].dot(mean.normalized()) < turn): continue
            of[g] = k; area[k] += g.calc_area(); mean += N[g] * g.calc_area(); m = mean.normalized(); [heapq.heappush(H, (1 - N[h].dot(m), h.index, h)) for h, _ in side[g] if h not in of]
    all_ = sum(area.values())
    for k in sorted(area, key=area.get):                      # crumbs join the neighbor they share the longest border with
        if area[k] > all_ * least: continue
        with_ = {}; mine = [f for f in F if of[f] == k]
        for f in mine:
            for g, e in side[f]:
                if of[g] != k: with_[of[g]] = with_.get(of[g], 0) + e.calc_length()
        if with_: to = max(with_, key=with_.get); area[to] += area[k]; area[k] = 0; of.update((f, to) for f in mine)
    return {e for f in F for g, e in side[f] if of[g] != of[f]} | {e for f in F for e in f.edges if len(e.link_faces) != 2}
def _open_up(P, cut):
    """Cuts one patch until it lies flat like a sheet: a tube along its length, a ball from pole to pole, a ring twice."""
    F = set(P)
    for _ in range(12):
        E = {e for f in P for e in f.edges}; rim = {e for e in E if e in cut or sum(f in F for f in e.link_faces) == 1}; V = {v for e in E for v in e.verts}; on = {v for e in rim for v in e.verts}; loops, left = [], set(on)
        while left:
            q = [left.pop()]; L = set(q)
            while q:
                v = q.pop()
                for e in v.link_edges:
                    if e in rim: w = e.other_vert(v); w in left and (left.discard(w), L.add(w), q.append(w))
            loops.append(L)
        def walk(start, goal, ban=()):
            D = {v: 0.0 for v in start}; H = [(0.0, i, v) for i, v in enumerate(start)]; heapq.heapify(H); came = {}; n = len(H); last = None
            while H:
                d, _, v = heapq.heappop(H)
                if d > D[v]: continue
                last = v
                if goal and v in goal: break
                for e in v.link_edges:
                    if e not in E or e in ban: continue
                    w = e.other_vert(v); x = d + e.calc_length() * (1.0 if not e.is_manifold else 1.15 - min(1, abs(e.calc_face_angle(0))) * .5)
                    if x < D.get(w, 1e18): D[w] = x; came[w] = (v, e); n += 1; heapq.heappush(H, (x, n, w))
            else:
                if goal: return None
            way = []
            while last in came: last, e = came[last]; way.append(e)
            return way
        if not loops: v = next(iter(V)); far = walk([v], None); t = far[0].verts[0] if far else v; way = walk([t], None)
        elif len(loops) > 1: way = walk(list(loops[0]), set().union(*loops[1:]))
        else:
            # one rim: flat already, unless it still hangs together through a hole (a handle)
            inner = E - rim; g = {}; root = lambda f: f if g.get(f, f) is f else root(g[f]); chi = len(V) - len(E) + len(P) if len(on) == len(rim) else 1
            if chi >= 1: return True
            way = next((w for e in inner for w in [None]), None)
        if not way: return False
        cut.update(way)
        if any(len(e.link_faces) < 2 for e in way) and len(way) < 1: return False
    return False
def _stretch(o):
    """For every face how much finer or coarser its net is than its island's middle, and which island it is in."""
    b = bmesh.new(); b.from_mesh(o.data); u = b.loops.layers.uv.active; b.faces.ensure_lookup_table(); out = {}
    for P in _patches(b, {e for e in b.edges if e.seam}):
        r = []
        for f in P: a = [l[u].uv for l in f.loops]; q = abs(sum(a[i].x * a[(i + 1) % len(a)].y - a[(i + 1) % len(a)].x * a[i].y for i in range(len(a)))) / 2; r.append((math.sqrt(q / max(1e-14, f.calc_area())), f.calc_area(), f.index))
        r.sort(); d = np.array([x[0] for x in r]); c = np.cumsum([x[1] for x in r]); lo, mid, hi = (d[min(len(d) - 1, int(np.searchsorted(c, c[-1] * q)))] for q in (.03, .5, .97)); worst = max(hi / max(mid, 1e-12), mid / max(lo, 1e-12)); [out.__setitem__(i, worst) for _, _, i in r]
    b.free(); return out
def _straighten(o, thin=.24):
    """Narrow bent strips (wires, rims, belts) lie straight in the net: a bow wastes the whole texture inside it."""
    b = bmesh.new(); b.from_mesh(o.data); u = b.loops.layers.uv.active; n = 0
    for P in _patches(b, {e for e in b.edges if e.seam}):
        L = [l for f in P for l in f.loops]; A = np.array([l[u].uv for l in L], 'f8'); m = A.mean(0); Q = A - m
        if len(L) < 12 or np.ptp(Q, axis=0).min() < 1e-9: continue
        M = np.c_[2 * Q, np.ones(len(Q))]; c, *_ = np.linalg.lstsq(M, (Q ** 2).sum(1), rcond=None); R = Q - c[:2]; r = np.hypot(*R.T); mid = (r.min() + r.max()) / 2
        if np.ptp(r) / mid > thin: continue
        w = np.arctan2(R[:, 1], R[:, 0]); k = np.sort(np.unique(np.round(w, 5))); g = np.diff(np.r_[k, k[0] + 2 * math.pi]); start = k[(int(np.argmax(g)) + 1) % len(k)]; w = (w - start + 1e-4) % (2 * math.pi)
        if w.max() * mid < np.ptp(r) * 2.5: continue
        for l, x, y in zip(L, w * mid, r): l[u].uv = (x, y)
        n += 1
    b.to_mesh(o.data); b.free(); return n
def unfold(o, size=1024, gap=None, angle=62, most=1.7):
    """Even density everywhere, islands far enough apart for the small copies of the texture. Cut first where the shape turns sharply, then closed shapes are opened
    along their shortest line; what still stretches more than 'most' is cut finer, and only that."""
    gap = gap or max(3, size // 170); [o.data.uv_layers.remove(u) for u in list(o.data.uv_layers)]; o.data.uv_layers.new(name='net'); todo, hard, soft = None, set(), set()
    for turn in (angle, 38, 22, None):
        b = bmesh.new(); b.from_mesh(o.data); b.faces.ensure_lookup_table()
        if turn is None:
            b.free(); m = o.data; pick = np.zeros(len(m.polygons), bool); pick[list(todo)] = True; _only(o); bpy.context.tool_settings.mesh_select_mode = (False, False, True); m.vertices.foreach_set('select', np.zeros(len(m.vertices), bool)); m.edges.foreach_set('select', np.zeros(len(m.edges), bool)); m.polygons.foreach_set('select', pick); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=math.radians(55), island_margin=0, correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); borders(o); break
        cut = {e for e in b.edges if e.seam} if todo else set(); F = set(b.faces) if todo is None else {b.faces[i] for i in todo}; cut |= {e for f in F for e in f.edges if len(e.link_faces) != 2 or e.calc_face_angle(0) > math.radians(turn)}; bad = set()
        if sum(P[0] in F for P in _patches(b, cut)) > len(F) / 30 + 8 or (todo and len(F) > 60 and soft & {f.index for f in F}):          # a rough or soft skin: its bends are no edges, a few large pieces are better
            soft |= {f.index for f in F}; cut = {e for e in b.edges if e.seam and not all(f in F for f in e.link_faces)} | _grow(F, {angle: 70, 38: 55}.get(turn, 42))
        for P in _patches(b, cut):
            if P[0] in F and not _open_up(P, cut): bad |= {f.index for f in P}
        for e in b.edges: e.seam = e in cut
        b.to_mesh(o.data); b.free(); hard |= bad; _edit(o, lambda: bpy.ops.uv.unwrap(method='ANGLE_BASED', fill_holes=False, margin=0)); S = _stretch(o); todo = {i for i, w in S.items() if w > most} | bad; os.environ.get('SAY') and print(f'   {turn}: {len(set(S.values()))} pieces, {len(todo)} of {len(S)} faces stretch, {len(bad)} not opened, {len(soft)} soft')
        if not todo: break
    _straighten(o)
    def fn(): bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(udim_source='CLOSEST_UDIM', rotate=True, scale=True, margin_method='FRACTION', margin=gap / size, shape_method='CONCAVE')
    _edit(o, fn); borders(o); return net_use(o)
def borders(o, angle=30):
    """Hard edges exactly where the net is cut and the shape turns; everything else soft."""
    b = bmesh.new(); b.from_mesh(o.data); u = b.loops.layers.uv.active
    for e in b.edges:
        cut = len(e.link_faces) != 2
        if not cut: f, g = e.link_faces; at = lambda F: {l.vert.index: l[u].uv.copy() for l in F.loops if l.vert in e.verts}; p, q = at(f), at(g); cut = any((p[k] - q[k]).length > 1e-5 for k in p)
        e.seam = cut; e.smooth = not (cut and len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(angle))
    for f in b.faces: f.smooth = True
    b.to_mesh(o.data); b.free()

def _shine(m, what):
    """The material shows one of its own values as light, so that it can be baked as it is. Returns what puts it back."""
    t = m.node_tree; n, l = t.nodes, t.links; out = next((x for x in n if x.type == 'OUTPUT_MATERIAL' and x.is_active_output), None) or n.new('ShaderNodeOutputMaterial'); b = next((x for x in n if x.type == 'BSDF_PRINCIPLED'), None); was = out.inputs['Surface'].links[0].from_socket if out.inputs['Surface'].links else None; e = n.new('ShaderNodeEmission'); e.inputs[1].default_value = 1; src = b and b.inputs[{'color': 'Base Color', 'rough': 'Roughness', 'metal': 'Metallic', 'glow': 'Emission Color'}[what]]
    if src is None: e.inputs[0].default_value = (.5, .5, .5, 1) if what == 'rough' else (0, 0, 0, 1)
    elif src.is_linked: l.new(src.links[0].from_socket, e.inputs[0])
    else: v = src.default_value; e.inputs[0].default_value = tuple(v) if hasattr(v, '__len__') else (v, v, v, 1)
    if what == 'glow' and b: s = b.inputs['Emission Strength']; (l.new(s.links[0].from_socket, e.inputs[1]) if s.is_linked else setattr(e.inputs[1], 'default_value', min(1.0, s.default_value)))
    l.new(e.outputs[0], out.inputs['Surface'])
    def back(): was and l.new(was, out.inputs['Surface']); n.remove(e)
    return back
def _pixels(im): a = np.empty(len(im.pixels), 'f4'); im.pixels.foreach_get(a); return a.reshape(im.size[1], im.size[0], 4)
def _save(name, a, path, color):
    h, w = a.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=False); im.colorspace_settings.name = 'sRGB' if color else 'Non-Color'; P = np.ones((h, w, 4), 'f4'); P[..., :a.shape[2]] = a; im.pixels.foreach_set(P.ravel()); im.filepath_raw = path; im.file_format = 'PNG'; im.save(); return im
def bake(high, low, folder, size=1024, out=None, samples=48, green='POS_Y'):
    """Everything the full model shows, onto the net of the light one. out: how far the light one is blown up to look for the full one (meters);
    without it, a little more than the two stand apart. Drawn at twice the size and halved, so edges are soft."""
    high = high if isinstance(high, (list, tuple)) else [high]; os.makedirs(folder, exist_ok=True); s = bpy.context.scene; keep = s.render.engine, s.cycles.samples, s.cycles.use_denoising; big = size * 2 if size <= 2048 else size; full = join(high, low.name + ' full'); out = out or max(.0015, distance(low, full, 6000) * 1.6); s.render.engine = 'CYCLES'; s.cycles.use_denoising = False; chip()
    m = bpy.data.materials.new('bake'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); m.node_tree.nodes.active = t; mats = list(low.data.materials); low.data.materials.clear(); low.data.materials.append(m); [setattr(p, 'material_index', 0) for p in low.data.polygons]; got = {}
    M = [x for x in full.data.materials if x and x.use_nodes]; lit = any((b := next((n for n in x.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)) and (b.inputs['Emission Strength'].is_linked or b.inputs['Emission Strength'].default_value > 0) for x in M)
    for what in ('color', 'rough', 'metal') + (('glow',) if lit else ()) + ('normal', 'dark'):
        side = size if what == 'dark' else big; im = bpy.data.images.new('b ' + what, side, side, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709' if what in ('color', 'glow') else 'Non-Color'; t.image = im; back = [_shine(x, what) for x in M] if what not in ('normal', 'dark') else []; _only(low); full.select_set(True); s.cycles.samples = samples if what == 'dark' else 1 if what != 'normal' else 4
        bpy.ops.object.bake(type={'normal': 'NORMAL', 'dark': 'AO'}.get(what, 'EMIT'), use_selected_to_active=True, cage_extrusion=out, max_ray_distance=out * 3, margin=max(8, side // 64), margin_type='EXTEND', use_clear=True, **({'normal_space': 'TANGENT', 'normal_g': green} if what == 'normal' else {})); [b() for b in back]; a = _pixels(im)[..., :3]; k = side // size
        if k > 1: a = a.reshape(size, k, size, k, 3).mean((1, 3))
        if what == 'normal': n = a * 2 - 1; a = n / np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-6) * .5 + .5
        got[what] = a; bpy.data.images.remove(im)
    bpy.data.objects.remove(full); low.data.materials.clear(); [low.data.materials.append(x) for x in mats]; bpy.data.materials.remove(m); s.render.engine, s.cycles.samples, s.cycles.use_denoising = keep; srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - .055); p = os.path.join(folder, low.name); files = {}
    def put(tag, a, color): files[tag] = f'{p}_{tag}.png'; _save(f'{low.name}_{tag}', a, files[tag], color)
    put('color', np.clip(srgb(np.clip(got['color'], 0, 1)), 0, 1), True); put('normal', got['normal'], False); put('orm', np.stack([got['dark'][..., 0], np.clip(got['rough'][..., 0], .04, 1), got['metal'][..., 0]], 2), False); lit and got['glow'].max() > .01 and put('glow', np.clip(srgb(np.clip(got['glow'], 0, 1)), 0, 1), True)
    print(f'{low.name}: baked {", ".join(files)} at {size}, looking {out * 1000:.1f} mm out'); return files
def dress(o, files, name=None):
    """One material from the maps, wired the way exporters expect it."""
    m = bpy.data.materials.new(name or o.name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']
    def pic(p, color): t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.abspath(p), check_existing=True); t.image.colorspace_settings.name = 'sRGB' if color else 'Non-Color'; return t.outputs[0]
    l.new(pic(files['color'], True), b.inputs['Base Color']); q = n.new('ShaderNodeSeparateColor'); l.new(pic(files['orm'], False), q.inputs[0]); l.new(q.outputs[1], b.inputs['Roughness']); l.new(q.outputs[2], b.inputs['Metallic']); k = n.new('ShaderNodeNormalMap'); l.new(pic(files['normal'], False), k.inputs[1]); l.new(k.outputs[0], b.inputs['Normal'])
    if 'glow' in files: l.new(pic(files['glow'], True), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1
    g = bpy.data.node_groups.get('glTF Material Output') or bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree'); 'Occlusion' in [i.name for i in g.interface.items_tree] or g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat'); x = n.new('ShaderNodeGroup'); x.node_tree = g; l.new(q.outputs[0], x.inputs['Occlusion']); o.data.materials.clear(); o.data.materials.append(m); return m


# ---------------------------------------------------------------- far away, and to bump into
def seen_from(error, height=1080, view=60, pixels=1.5): return error * height / (2 * math.tan(math.radians(view) / 2) * pixels)
def lods(o, shares=(.5, .25, .1), height=1080, view=60, pixels=1.5, name=None):
    """Lighter copies named _LOD1, _LOD2 ... Each carries 'from' (meters: from here on the change is smaller than 'pixels' on a screen of this
    height) and 'share' (how much of the screen's height the thing then fills). A copy that saves less than a quarter is not worth its memory."""
    base = name or o.name.removesuffix('_LOD0'); o.name = base + '_LOD0'; n0 = len(arrays(o)[2]); out, last = [], n0; big = max(o.dimensions); o['from'] = 0.0; o['share'] = 1.0
    for k, s in enumerate(shares, 1):
        c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c); c.name = c.data.name = f'{base}_LOD{k}'; s <= .12 and drop_small(c, .03, .80); lighter(c, max(12, int(n0 * s)), flat=0); n = len(arrays(c)[2])
        if n > .75 * last: bpy.data.objects.remove(c); print(f'  LOD{k} left out: it would only save {1 - n / last:.0%}'); continue
        e = distance(o, c); d = max(seen_from(e, height, view, pixels), (out[-1]['from'] if out else 0) * 1.25); c['from'], c['share'], c['error_mm'] = round(d, 2), round(big / (2 * d * math.tan(math.radians(view) / 2)), 4) if d else 1.0, round(e * 1000, 2); out.append(c); last = n; print(f"  {c.name}: {n} triangles, {c['error_mm']} mm off, from {c['from']} m ({c['share']:.0%} of the screen's height)")
    return out
def _hull(points, name, most=32):
    b = bmesh.new(); [b.verts.new(p) for p in points]; r = bmesh.ops.convex_hull(b, input=b.verts); bmesh.ops.delete(b, geom=list({g for g in r['geom_interior'] + r['geom_unused'] if isinstance(g, bmesh.types.BMVert)}), context='VERTS'); m = bpy.data.meshes.new(name); b.to_mesh(m); b.free(); o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o)
    if len(m.vertices) > most: P = np.array([v.co for v in m.vertices]); keep = [int(np.argmax(P @ d)) for d in np.stack([np.array((math.cos(2.39996 * i) * math.sqrt(1 - z * z), math.sin(2.39996 * i) * math.sqrt(1 - z * z), z)) for i in range(most) for z in [1 - (2 * i + 1) / most]])]; bpy.data.objects.remove(o); return _hull([tuple(p) for p in P[sorted(set(keep))]], name, 999)
    return o
def colliders(o, kind='hull', n=4, target='y-up'):
    """What the game bumps into: never the picture itself. Named UCX_<thing>_00 for the engines that find it by its name. The cheapest first: a ball, a box,
    a capsule, a hull, several hulls; never the mesh itself for something that moves, and never a true cylinder, it rolls and stands badly."""
    V = arrays(o)[0]; base = o.name.removesuffix('_LOD0'); lo, hi = V.min(0), V.max(0); nm = lambda i: f'UCX_{base}_{i:02d}' if target == 'cm-z-up' else f'{base}_collider_{i:02d}'
    if kind == 'box': C = [_hull([(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])], nm(0))]
    elif kind == 'capsule': r = max(hi[0] - lo[0], hi[1] - lo[1]) / 2; r = min(r, (hi[2] - lo[2]) / 2); c = (lo + hi) / 2; C = [_hull([(c[0] + r * math.cos(a) * math.cos(e), c[1] + r * math.sin(a) * math.cos(e), (hi[2] - r if e >= 0 else lo[2] + r) + r * math.sin(e)) for a in np.linspace(0, 2 * math.pi, 12, False) for e in (-math.pi / 2, -.8, -.001, .001, .8, math.pi / 2)], nm(0), 80)]
    elif kind == 'hull': C = [_hull([tuple(v) for v in V], nm(0))]
    else:          # cut where a cut saves the most empty space
        parts = [V[W] for W in [np.unique(arrays(o)[1])]]; vol = lambda P: (lambda h: (h, _volume(h)))(_hull([tuple(p) for p in P], 'try')); H = [vol(parts[0])]
        while len(parts) < n:
            best = None
            for i, P in enumerate(parts):
                for ax in range(3):
                    a, b = P[:, ax].min(), P[:, ax].max()
                    for q in (.25, .4, .5, .6, .75):
                        c = a + (b - a) * q; L, R = P[P[:, ax] <= c], P[P[:, ax] >= c]; edge = _slice(o, ax, c, P)
                        if len(edge): L, R = np.concatenate([L, edge]), np.concatenate([R, edge])
                        if len(L) < 4 or len(R) < 4: continue
                        try: h1, v1 = vol(L); h2, v2 = vol(R)
                        except Exception: continue
                        win = H[i][1] - v1 - v2; bpy.data.objects.remove(h1); bpy.data.objects.remove(h2)
                        if best is None or win > best[0]: best = win, i, L, R
            if not best or best[0] < .04 * H[0][1]: break
            _, i, L, R = best; bpy.data.objects.remove(H[i][0]); parts[i:i + 1] = [L, R]; H[i:i + 1] = [vol(L), vol(R)]
        C = [h for h, _ in H]; [setattr(h, 'name', nm(i)) for i, h in enumerate(C)]
    for c in C: c.data.name = c.name; c['collider'] = kind
    print(f"  {len(C)} collider{'s' * (len(C) > 1)}, {sum(len(c.data.polygons) for c in C)} faces"); return C
def _volume(o): b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); v = abs(b.calc_volume()); b.free(); return v
def _slice(o, ax, c, P):
    """Where the edges of the mesh cross the cut, inside this part."""
    V, W, T = arrays(o); E = np.concatenate([W[T][:, [0, 1]], W[T][:, [1, 2]], W[T][:, [2, 0]]]); a, b = V[E[:, 0]], V[E[:, 1]]; m = (a[:, ax] - c) * (b[:, ax] - c) < 0; a, b = a[m], b[m]
    if not len(a): return a
    t = ((c - a[:, ax]) / (b[:, ax] - a[:, ax]))[:, None]; q = a + (b - a) * t; lo, hi = P.min(0) - 1e-4, P.max(0) + 1e-4; return q[((q >= lo) & (q <= hi)).all(1)]


# ---------------------------------------------------------------- weight and balance
#              kilograms a cubic meter, grip, bounce
STUFF = dict(steel=(7850, .55, .10), iron=(7200, .55, .08), brass=(8500, .45, .15), aluminum=(2700, .50, .12), glass=(2500, .40, .20), wood=(620, .55, .25), oak=(750, .55, .25), plastic=(1050, .40, .35), rubber=(1100, .95, .75), stone=(2600, .70, .10), concrete=(2400, .75, .08), clay=(1900, .60, .10), ice=(917, .05, .10), paper=(700, .50, .05), cloth=(300, .70, .02), flesh=(1000, .80, .05), food=(900, .60, .05))
def body(C, what='wood', fill=1.0, hz=60):
    """How it behaves when it falls, out of its colliders: mass, balance point, how far it can lean before it tips, and from which speed on it can jump through a thin wall
    between two steps of the physics. fill: how much of the volume is really material (a tin lantern .06, a full crate .5, a stone 1)."""
    kg, grip, bounce = STUFF[what]; M, X = 0.0, np.zeros(3); I = np.zeros((3, 3)); thin = 1e9; D = np.array([(math.cos(2.39996 * i) * math.sqrt(1 - z * z), math.sin(2.39996 * i) * math.sqrt(1 - z * z), z) for i in range(200) for z in [1 - (2 * i + 1) / 200]] + [(1, 0, 0), (0, 1, 0), (0, 0, 1)])
    canon = (np.ones((3, 3)) + np.eye(3)) / 120; S = np.zeros((3, 3))
    for c in C:
        V, W, T = arrays(c); mid = V.mean(0); P = V[W[T]] - mid; P = np.where((np.einsum('ij,ij->i', np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), P.mean(1)) < 0)[:, None, None], P[:, ::-1], P); d = np.linalg.det(P); m = d.sum() / 6 * kg * fill; cm = (d[:, None] * P.sum(1)).sum(0) / 24 * kg * fill / m; M += m; X += m * (cm + mid); s = sum(a.T @ canon @ a * k for a, k in zip(P, d)) * kg * fill; q = mid; S += s + m * (np.outer(cm, q) + np.outer(q, cm) + np.outer(q, q)); thin = min(thin, float(np.ptp(V @ D.T, axis=0).min()))
    X /= M; S -= M * np.outer(X, X); I = np.eye(3) * np.trace(S) - S; A = np.concatenate([arrays(c)[0] for c in C]); z0 = A[:, 2].min(); foot = A[A[:, 2] < z0 + .06 * np.ptp(A[:, 2])][:, :2] - X[:2]; lean = min(math.degrees(math.atan2((foot @ np.array((math.cos(w), math.sin(w)))).max(), X[2] - z0)) for w in np.linspace(0, 2 * math.pi, 72, False)); out = max(np.ptp(A, axis=0))
    M, lean, thin = float(M), float(lean), float(thin); return dict(kg=round(M, 3), balance=[round(float(x), 4) for x in X], inertia=[round(float(x), 6) for x in np.diag(I)], grip=grip, bounce=bounce, tips_at=round(lean, 1), thinnest=round(thin, 4), swept_above=round(thin * hz, 1), small=bool(out < .1), big=bool(out > 10))
def trips(floors, step=.03, tol=2e-4):
    """Where a wheel, a foot or a rolling barrel would stumble on a floor made of pieces: a corner of one piece in the middle of another's edge, or an edge a little higher than its neighbor.
    Cut the pieces so that corners meet corners, and join the colliders of one floor into one body."""
    out = []
    for i, p in enumerate(floors):
        V = arrays(solid(p, 'try'))[0]; bpy.data.objects.remove(bpy.data.objects['try']) if 'try' in bpy.data.objects else None
        for q in floors:
            if q is p: continue
            c = solid(q, 'try'); W, _, _ = arrays(c); E = np.array([e.vertices[:] for e in c.data.edges if len(c.data.edges)]); bpy.data.objects.remove(c); a, b = W[E[:, 0]], W[E[:, 1]]; d = b - a; L = (d ** 2).sum(1); ok = L > 1e-10; a, d, L = a[ok], d[ok], L[ok]
            for v in V: t = np.clip(((v - a) * d).sum(1) / L, 0, 1); near = a + d * t[:, None] - v; side = np.hypot(near[:, 0], near[:, 1]); up = np.abs(near[:, 2]); far = np.minimum(t, 1 - t) * np.sqrt(L); mid = (side < tol) & (up < tol) & (far > .005); high = (side < tol) & (up > tol) & (up < step); mid.any() and not ((side < tol) & (up < tol) & (far <= .005)).any() and out.append((p.name, q.name, 'corner in the middle of an edge', tuple(round(float(x), 3) for x in v))); high.any() and out.append((p.name, q.name, f'a step of {up[high].min() * 1000:.1f} mm', tuple(round(float(x), 3) for x in v)))
    return sorted(set(out))


# ---------------------------------------------------------------- living and moving things
def weights(o, most=4, least=.01):
    """At most so many bones a point, sums of one, nothing left behind. Returns (points that had more, points without any bone)."""
    many = none = 0; G = o.vertex_groups; use = {g.index for g in G}
    for v in o.data.vertices:
        w = sorted(((g.weight, g.group) for g in v.groups if g.group in use and g.weight > least), reverse=True); many += len(w) > most; none += not w; w = w[:most]; s = sum(x for x, _ in w) or 1; keep = {g: x / s for x, g in w}
        for g in [q.group for q in v.groups]: G[g].remove([v.index]) if g not in keep else None
        for g, x in keep.items(): G[g].add([v.index], x, 'REPLACE')
    return many, none
def _pose(rig, f): bpy.context.scene.frame_set(int(f), subframe=f % 1); bpy.context.view_layer.update(); return {b.name: (rig.matrix_world @ b.matrix).copy() for b in rig.pose.bones}
def _play(rig, clip): rig.animation_data_create(); rig.animation_data.action = clip; clip.slots and setattr(rig.animation_data, 'action_slot', clip.slots[0]); return clip.frame_range
def loop_gap(rig, clip, root=None):
    """How badly a cycle closes: millimeters, degrees, and the jerk in speed at the seam. Good: under 1 mm, .5 degree, 15 percent."""
    a, b = _play(rig, clip); A, B, A1, B1 = _pose(rig, a), _pose(rig, b), _pose(rig, a + 1), _pose(rig, b - 1); go = (B[root].translation - A[root].translation) if root else Vector()
    mm = max((B[n].translation - go - A[n].translation).length for n in A) * 1000; deg = max(math.degrees(A[n].to_quaternion().rotation_difference(B[n].to_quaternion()).angle) for n in A); V = [((A1[n].translation - A[n].translation), (B[n].translation - B1[n].translation)) for n in A]; top = max(max(p.length, q.length) for p, q in V) or 1e-9; return dict(mm=round(mm, 2), degrees=round(deg, 2), jerk=round(max((p - q).length for p, q in V) / top, 3))
def ground_speed(rig, clip, feet, low=.02):
    """For a walk on the spot: how fast the game must move the body so that no foot slides, and how much they still slide (meters a second)."""
    a, b = _play(rig, clip); fps = bpy.context.scene.render.fps; F = [_pose(rig, f) for f in range(int(a), int(b) + 1)]; S = []
    for n in feet:
        z = [p[n].translation.z for p in F]; g = min(z) + low; S += [(F[i + 1][n].translation - F[i][n].translation) * fps for i in range(len(F) - 1) if z[i] < g and z[i + 1] < g]
    if not S: return None
    v = -sum(S, Vector()) / len(S); return dict(meters_a_second=round(math.hypot(v.x, v.y), 3), slide=round(max(math.hypot(s.x + v.x, s.y + v.y) for s in S), 3))
def wind(o, stiff=1.6):
    """Colors for a wind shader: red how far it bends (0 at the foot), green each leaf's own moment, blue the flutter at its rim."""
    V, W, _ = arrays(o); z = (V[:, 2] - V[:, 2].min()) / max(1e-6, np.ptp(V[:, 2])); n = len(V); lab = np.arange(n); E = np.empty(len(o.data.edges) * 2, 'i4'); o.data.edges.foreach_get('vertices', E); E = E.reshape(-1, 2)
    while True:
        m = np.minimum(lab[E[:, 0]], lab[E[:, 1]]); new = lab.copy(); np.minimum.at(new, E[:, 0], m); np.minimum.at(new, E[:, 1], m); new = new[new]
        if (new == lab).all(): break
        lab = new
    C = np.ones((n, 4), 'f4'); C[:, 0] = z ** stiff; C[:, 1] = (np.sin(lab * 12.9898 + 4.1) * 43758.5453) % 1; mid = np.stack([np.bincount(lab, V[:, k], n)[lab] for k in range(3)], 1) / np.bincount(lab, minlength=n)[lab][:, None]; r = np.linalg.norm(V - mid, axis=1); top = np.zeros(n); np.maximum.at(top, lab, r); C[:, 2] = r / np.maximum(top[lab], 1e-6); c = o.data.color_attributes.new('wind', 'BYTE_COLOR', 'POINT'); c.data.foreach_set('color', C.ravel()); return o


def far_card(o, folder, size=256, n=2):
    """What stands for a tree or a bush beyond its last far copy: its picture from n sides on crossed cards. Drawn in even light; the game's own light does the rest."""
    os.makedirs(folder, exist_ok=True); s = bpy.context.scene; r = s.render; keep = [(q, q.hide_render) for q in bpy.data.objects if q.type != 'CAMERA']; old = s.camera, s.world, r.engine, r.resolution_x, r.resolution_y, r.film_transparent, r.image_settings.color_mode, s.view_settings.view_transform, r.filepath; V = arrays(o)[0]; lo, hi = V.min(0), V.max(0); mid = (lo + hi) / 2; wide = float(max(np.hypot(*(V[:, :2] - mid[:2]).T).max() * 2, hi[2] - lo[2])) * 1.04; mw = o.matrix_world.copy(); o.matrix_world = Matrix(); [setattr(q, 'hide_render', q is not o) for q, _ in keep]
    w = bpy.data.worlds.new('even'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); s.world = w; d = bpy.data.cameras.new('card'); d.type = 'ORTHO'; d.ortho_scale = wide; c = bpy.data.objects.new('card', d); s.collection.objects.link(c); s.camera = c; r.engine = 'BLENDER_EEVEE'; r.resolution_x = r.resolution_y = size; r.film_transparent = True; r.image_settings.color_mode = 'RGBA'; s.view_settings.view_transform = 'Standard'; A = np.zeros((size, size * n, 4), 'f4'); v, f, uv = [], [], []
    for i in range(n):
        a = math.pi * i / n; out = np.array((math.sin(a), -math.cos(a), 0)); c.location = Vector(mid + out * wide * 2); c.rotation_euler = (math.pi / 2, 0, a); r.filepath = os.path.abspath(f'{folder}/{o.name}_side{i}.png'); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(r.filepath); A[:, i * size:(i + 1) * size] = _pixels(im); bpy.data.images.remove(im); os.remove(r.filepath); x = np.array((math.cos(a), math.sin(a), 0)) * wide / 2; z = np.array((0, 0, wide / 2)); v += [tuple(mid - x - z), tuple(mid + x - z), tuple(mid + x + z), tuple(mid - x + z)]; f.append(tuple(range(4 * i, 4 * i + 4))); uv += [(i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1)]
    p = os.path.abspath(f'{folder}/{o.name}_card.png'); im = bpy.data.images.new('card', size * n, size, alpha=True); im.pixels.foreach_set(A.ravel()); im.filepath_raw = p; im.file_format = 'PNG'; im.save(); m = bpy.data.materials.new(o.name + ' card'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; b = m.node_tree.nodes['Principled BSDF']; m.node_tree.links.new(t.outputs[0], b.inputs['Base Color']); m.node_tree.links.new(t.outputs[1], b.inputs['Alpha']); me = bpy.data.meshes.new(o.name + '_card'); me.from_pydata(v, [], f); u = me.uv_layers.new(name='net'); u.data.foreach_set('uv', np.array(uv, 'f4').ravel()); me.materials.append(m); q = bpy.data.objects.new(o.name + '_card', me); s.collection.objects.link(q)
    bpy.data.objects.remove(c); o.matrix_world = mw; [setattr(k, 'hide_render', h) for k, h in keep]; s.camera, s.world, r.engine, r.resolution_x, r.resolution_y, r.film_transparent, r.image_settings.color_mode, s.view_settings.view_transform, r.filepath = old; return q


# ---------------------------------------------------------------- kits and handing over
def snap(o, grid=1.0, tol=.001):
    """A module of a kit fits when its foot stands in its corner and its length and width are whole steps of the grid. Returns what does not."""
    V = arrays(o)[0]; lo, hi = V.min(0), V.max(0); bad = []
    for k, n in enumerate('xyz'):
        s = hi[k] - lo[k]
        if n != 'z' and s > grid * .5 and abs(s / grid - round(s / grid)) * grid > tol: bad.append(f'{n}: {s:.4f} m is no whole step of {grid} m')
        if n != 'z' and s > grid * .5 and abs(lo[k] / grid - round(lo[k] / grid)) * grid > tol: bad.append(f'{n}: it begins at {lo[k]:.4f}, off the grid')
    abs(lo[2]) > tol and bad.append(f'its foot is {lo[2]:.4f} m from the ground'); return bad
def stand(o, how='foot'):
    """Where the thing is held: 'foot' the middle of its base, 'corner' for modules, 'center'."""
    V = arrays(o)[0]; lo, hi = V.min(0), V.max(0); p = Vector({'foot': ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]), 'corner': tuple(lo), 'center': tuple((lo + hi) / 2)}[how]); o.data.transform(Matrix.Translation(-p)); return p
def export(objs, path, target='y-up'):
    """y-up: meters, Y up, one .glb. web: the same with small pictures. y-up-left: meters, Y up, left-handed, .fbx. cm-z-up: centimeters, Z up, .fbx with its LODs in one group."""
    objs = [o for o in objs if o]; T = TARGET[target]; p = f'{path}.{T["file"]}'; os.makedirs(os.path.dirname(p) or '.', exist_ok=True)
    for q in bpy.context.selected_objects: q.select_set(False)
    extra = []; L = [o for o in objs if '_LOD' in o.name]
    if target == 'cm-z-up' and len(L) > 1: e = bpy.data.objects.new(L[0].name.rsplit('_LOD', 1)[0], None); e['fbx_type'] = 'LodGroup'; bpy.context.scene.collection.objects.link(e); extra.append(e); [setattr(o, 'parent', e) for o in L]
    for o in objs + extra: o.hide_set(False); o.select_set(True)
    if T['file'] == 'glb': bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_extras=True, **({'export_image_format': 'WEBP', 'export_image_quality': 82} if target == 'web' else {}))
    else: bpy.ops.export_scene.fbx(filepath=p, use_selection=True, axis_forward='-Z', axis_up='Y', apply_unit_scale=True, apply_scale_options='FBX_SCALE_ALL' if target == 'y-up-left' else 'FBX_SCALE_NONE', bake_space_transform=target == 'y-up-left', mesh_smooth_type='FACE', use_tspace=True, use_custom_props=True, add_leaf_bones=False, bake_anim_use_all_actions=True, bake_anim_use_nla_strips=False, path_mode='COPY', embed_textures=True)
    for o in L: o.parent = None
    [bpy.data.objects.remove(e) for e in extra]; print(f'  {p}: {os.path.getsize(p) / 1e6:.2f} MB'); return p
