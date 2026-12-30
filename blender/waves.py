# Made by Seif Hashish.
"""Water that the wind has made. The size of the waves is not chosen: it follows from the wind and from how far it has blown over open water.

  W = Water(wind=6, reach=400, way=(1, .3), deep=4, loop=0)          reach in meters: a pond 60, a canal 200, a lake 3,000, a coast 60,000. W.tall says how high the waves are, W.long how long
  o = W.sheet((-20, 0), (30, 40), eye=(0, 0, 1.7), ripples='cache/tiles/ripples', ground=lambda x, y: ...)          finer near the eye. ground: height of the bottom: shallow water is clear and foams at its edge
  W.at(x, y, t)          how high, and which way it leans: the same numbers that move the sheet
  W.afloat(boat, (4, 1.4))          rides on the waves under its own length: a long hull lies calmer than a short one
  W.shader()          the same waves for the game
  rings(S, clock, much)          rain on a puddle, as a relief for any Surface"""
import math, os
import numpy as np
import bpy
from mathutils import Vector
from bl_kit import bake, sec, link, lin
from surfaces import Surface, N

G = 9.81
class Water:
    def __init__(s, wind=5.0, reach=300.0, way=(1, .3), deep=6.0, loop=0.0, many=12, seed=2):
        r = np.random.default_rng(seed); x = G * reach / wind ** 2; s.tall = min(.24 * wind ** 2 / G, .0016 * wind ** 2 / G * x ** .5); T = .286 * wind / G * x ** (1 / 3); s.long = G * T * T / 2 / math.pi; s.deep, s.loop, s.wind = deep, loop, wind; a0 = math.atan2(way[1], way[0]); s.way = (math.cos(a0), math.sin(a0))
        L = s.long * np.geomspace(.28, 1.9, many) * r.uniform(.93, 1.07, many); k = 2 * math.pi / L; w = np.sqrt(G * k * np.tanh(k * deep)); w0 = 2 * math.pi / T; e = w ** -5.0 * np.exp(-1.25 * (w0 / w) ** 4) * 3.3 ** np.exp(-((w - w0) / (.08 * w0)) ** 2 / 2) * np.abs(np.gradient(w)); amp = np.sqrt(2 * e); amp *= s.tall / (4 * np.sqrt((amp ** 2 / 2).sum())); a = a0 + r.normal(0, 1, many) * np.where(w > w0, .55, .28)
        if loop: n = np.maximum(1, np.round(w * loop / 2 / math.pi)); w = n * 2 * math.pi / loop
        s.kx, s.ky, s.w, s.a, s.p = k * np.cos(a), k * np.sin(a), w, amp, r.uniform(0, 6.283, many); s.k = k; s.sharp = min(1.0, .75 / max(1e-6, (k * amp).sum()))          # crests are pointed, never so much that they loop
    def at(s, x, y, t):
        """(height, slope in x, slope in y) where the water is at rest at x, y."""
        f = np.multiply.outer(np.asarray(x, float), s.kx) + np.multiply.outer(np.asarray(y, float), s.ky) - s.w * t + s.p; c, q = np.cos(f), np.sin(f); return (q * s.a).sum(-1), (c * s.a * s.kx).sum(-1), (c * s.a * s.ky).sum(-1)
    def move(s, P, t): f = P[:, :1] * s.kx + P[:, 1:2] * s.ky - s.w * t + s.p; c, q = np.cos(f), np.sin(f); return P + np.stack([(c * s.a * s.kx / s.k).sum(1) * s.sharp, (c * s.a * s.ky / s.k).sum(1) * s.sharp, (q * s.a).sum(1)], 1)
    def sheet(s, lo, hi, eye=(0, 0, 1.7), level=0.0, ripples=None, ground=None, name='Water', least=None, deepcolor='#0c2b2e', shallow='#3f6b5e', foam=1.0):
        fine = least or max(.05, s.long / 9); axis = lambda a, b, e: (lambda q: np.unique(np.clip(q, a, b)))(np.r_[e - (g := np.r_[0, np.cumsum(fine * np.maximum(1, np.geomspace(1, 24, 130) * .8))])[::-1], e + g[1:], a, b]); X, Y = axis(lo[0], hi[0], eye[0]), axis(lo[1], hi[1], eye[1]); n = len(Y); x, y = np.meshgrid(X, Y, indexing='ij'); V = np.stack([x.ravel(), y.ravel(), np.full(x.size, level)], 1); i = np.arange(x.size).reshape(x.shape); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
        me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F.tolist()); me.shade_smooth(); d = np.full(len(V), s.deep) if ground is None else np.maximum(0, level - np.array([ground(*q) for q in V[:, :2]])); calm = np.clip(d / max(.05, s.tall * 1.6), .12, 1); far = np.clip(1.6 - np.linalg.norm(V[:, :2] - np.array(eye[:2]), axis=1) / (s.long * 60), 0, 1)
        for tag, q in (('deep', d), ('calm', calm * far)): me.attributes.new(tag, 'FLOAT', 'POINT').data.foreach_set('value', q.astype('f4'))
        o = link(bpy.data.objects.new(name, me)); s._move(o); me.materials.append(s.matter(ripples, deepcolor, shallow, foam)); o.visible_shadow = False; return o          # a clear sheet that throws a shadow is worked out again for every lamp: four fifths of a picture's time once
    def _move(s, o):
        T = bpy.data.node_groups.new('waves', 'GeometryNodeTree'); T.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); T.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); n, l = T.nodes, T.links; a, z = n.new('NodeGroupInput'), n.new('NodeGroupOutput'); o.modifiers.new('waves', 'NODES').node_group = T; tm = n.new('ShaderNodeValue'); bake(tm.outputs[0], 'default_value', sec); t = N(T, tm.outputs[0]); ps = n.new('GeometryNodeInputPosition'); se = n.new('ShaderNodeSeparateXYZ'); l.new(ps.outputs[0], se.inputs[0]); X, Y = N(T, se.outputs[0]), N(T, se.outputs[1]); at = n.new('GeometryNodeInputNamedAttribute'); at.data_type = 'FLOAT'; at.inputs[0].default_value = 'calm'; calm = N(T, next(q for q in at.outputs if q.enabled and q.name == 'Attribute')); dx = dy = dz = None
        for kx, ky, w, am, p, k in zip(s.kx, s.ky, s.w, s.a, s.p, s.k): f = X * float(kx) + Y * float(ky) - t * float(w) + float(p); c, q = f.cos(), f.sin() * float(am); u, v = c * float(am * kx / k * s.sharp), c * float(am * ky / k * s.sharp); dx, dy, dz = (u, v, q) if dx is None else (dx + u, dy + v, dz + q)
        c = n.new('ShaderNodeCombineXYZ'); [l.new((q * calm).sock, c.inputs[i]) for i, q in enumerate((dx, dy, dz))]; sp = n.new('GeometryNodeSetPosition'); l.new(a.outputs[0], sp.inputs['Geometry']); l.new(c.outputs[0], sp.inputs['Offset']); l.new(sp.outputs[0], z.inputs[0])
    def ride(s, o, over=.012):
        """Foam, leaves, a net of light: whatever lies on the water goes up and down with it."""
        me = o.data; me.vertices.foreach_set('co', (np.array([v.co for v in me.vertices]) + (0, 0, over)).astype('f4').ravel()); me.attributes.new('calm', 'FLOAT', 'POINT').data.foreach_set('value', np.ones(len(me.vertices), 'f4')); s._move(o); return o
    def matter(s, ripples=None, deepcolor='#0c2b2e', shallow='#3f6b5e', foam=1.0, name='water'):
        """Its color is mostly what it mirrors. Straight down one sees into it; shallow it is clear; foam lies where the bottom comes near and where a crest is steep."""
        S = Surface(name, True); a = S.n.new('ShaderNodeAttribute'); a.attribute_name = 'deep'; d = N(S.t, a.outputs['Fac']); v, k = S.value(); clock = (lambda f: sec(f)); bake(k, 'default_value', clock); lace = S.noise(3.2, 5, .7, .8).step(.42, .62) * S.noise(14, 4, .7).step(.38, .60); swash = d + (S.noise(1.4, 3, .6, .3, None, S.at(S.x + v * .10, S.y, v * .25)) - .5) * .22; edge = swash.step(.015, .16, 1, 0) * lace.step(.10, .5, .25, 1) * foam; col = S.color(shallow, (d.step(.1, 1.6), deepcolor), (edge.min(1), '#e4e8e4')); up = None
        if ripples:
            tex = []
            for size, sx, sy, turn, much in ((.37, 1.2, .3, .25, .42), (1.0, .9, .25, 0, .55), (2.7, -.35, .62, .6, .50)):
                L = 2.0 * size; T_ = s.loop or 0; go = lambda u: (round(u * .22 * (1 + s.wind * .12) / L * T_) / T_ if T_ else u * .22 * (1 + s.wind * .12) / L); ca, sa = math.cos(turn), math.sin(turn); U = S.at((S.x * ca + S.y * sa) / L + v * go(sx), (S.y * ca - S.x * sa) / L + v * go(sy), 0); x = S.n.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(os.path.abspath(ripples + '_normal.png'), check_existing=True); x.image.colorspace_settings.name = 'Non-Color'; S.l.new(U, x.inputs[0]); q = S.n.new('ShaderNodeSeparateColor'); S.l.new(x.outputs[0], q.inputs[0]); tex.append(((N(S.t, q.outputs[0]) - .5) * much, (N(S.t, q.outputs[1]) - .5) * much))
            cam = S.n.new('ShaderNodeCameraData'); near = N(S.t, cam.outputs['View Distance']).step(4, 90, 1, .28) * min(1.6, .55 + s.wind * .10); g = S.n.new('ShaderNodeCombineXYZ'); near0 = N(S.t, cam.outputs['View Distance']).step(3, 26, 1, 0); [S.l.new(((tex[0][i] * near0 + tex[1][i] + tex[2][i]) * near).sock, g.inputs[i]) for i in (0, 1)]; ad = S.n.new('ShaderNodeVectorMath'); S.l.new(S.geo.outputs['Normal'], ad.inputs[0]); S.l.new(g.outputs[0], ad.inputs[1]); nz = S.n.new('ShaderNodeVectorMath'); nz.operation = 'NORMALIZE'; S.l.new(ad.outputs[0], nz.inputs[0]); up = nz.outputs[0]
        m = S.done(col, edge * .55 + .035, spec=.5); S.I['IOR'].default_value = 1.333; up and S.l.new(up, S.I['Normal'])
        clear = d.step(.02, 1.1, .12, 1).max(edge); t = S.n.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (.80, .92, .88, 1); fr = S.n.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.333; up and S.l.new(up, fr.inputs['Normal']); x = S.n.new('ShaderNodeMixShader'); S.l.new(clear.max(N(S.t, fr.outputs[0])).min(1).sock, x.inputs[0]); S.l.new(t.outputs[0], x.inputs[1]); S.l.new(S.b.outputs[0], x.inputs[2]); S.l.new(x.outputs[0], S.n['Material Output'].inputs[0]); m.surface_render_method = 'DITHERED'; m.use_raytrace_refraction = False; return m
    def afloat(s, o, size=(4.0, 1.4), sink=0.0, heave=1.0):
        """A hull does not follow each wave: it lies on the average of the water under it, a moment late."""
        x0, y0 = o.location.x, o.location.y; a0 = o.rotation_euler.z; ca, sa = math.cos(a0), math.sin(a0); u, v = np.meshgrid(np.linspace(-.5, .5, 7) * size[0], np.linspace(-.5, .5, 5) * size[1]); u, v = u.ravel(), v.ravel(); X, Y = x0 + u * ca - v * sa, y0 + u * sa + v * ca
        def lie(f): h = s.at(X, Y, sec(f) - .12)[0]; return h.mean() * heave + sink, (h * u).sum() / (u * u).sum(), (h * v).sum() / (v * v).sum()
        o.rotation_mode = 'XYZ'; bake(o, 'location', lambda f: lie(f)[0], index=2); bake(o, 'rotation_euler', lambda f: math.atan(lie(f)[2]), index=0); bake(o, 'rotation_euler', lambda f: -math.atan(lie(f)[1]), index=1); return o
    def shader(s):
        v = lambda x: f'{x:.4f}'; rows = ',\n    '.join(f'vec4({v(a)}, {v(b)}, {v(c)}, {v(d)})' for a, b, c, d in zip(s.kx, s.ky, s.w, s.a)); n = len(s.a)
        return f'''// Waves by Seif Hashish. p: place at rest (z up), t: seconds. Gives the place, and the direction of the surface in n.
const vec4 WAVE[{n}] = vec4[{n}](
    {rows});          // number of waves in x, in y, turns a second, height
const float START[{n}] = float[{n}]({', '.join(v(q) for q in s.p)});
vec3 waves(vec3 p, float t, float calm, out vec3 n) {{
  vec3 o = p; vec2 g = vec2(0.0);
  for (int i = 0; i < {n}; i++) {{
    vec4 w = WAVE[i]; float f = dot(p.xy, w.xy) - w.z * t + START[i]; float a = w.w * calm;
    o.xy += normalize(w.xy) * cos(f) * a * {v(s.sharp)}; o.z += sin(f) * a; g += w.xy * cos(f) * a;
  }}
  n = normalize(vec3(-g, 1.0)); return o;
}}'''

def rings(S, clock, much=.5, size=.22, every=1.0):
    """Drops on still water: in every cell a ring starts at its own moment, runs outward and dies. much: how many cells are hit. Gives a relief N, about -1 to 1. every: seconds, make the clip a whole number of them and it loops."""
    v, k = S.value(); bake(k, 'default_value', lambda f: clock(f) / every); out = None
    for i, z in enumerate((3.1, 8.7, 14.9)):
        x = S.n.new('ShaderNodeTexVoronoi'); x.voronoi_dimensions = '2D'; x.feature = 'F1'; x.inputs['Scale'].default_value = 1 / size; S.l.new(S.at(S.x + z, S.y - z * .7, 0), x.inputs['Vector']); d = N(S.t, x.outputs['Distance']) * size; q = S.n.new('ShaderNodeSeparateColor'); S.l.new(x.outputs['Color'], q.inputs[0]); a = (v + N(S.t, q.outputs[0]) + i * .37).frac(); hit = N(S.t, q.outputs[1]).step(1 - much - .001, 1 - much, 0, 1); r = a * size * .62; e = ((d - r) * (1 / (size * .055))); w = (e * e * -1).exp() * (d * (6.283 / (size * .075)) - a * 48).sin() * a.step(0, .06) * a.step(.25, .95, 1, 0) * hit; out = w if out is None else out + w
    return out

def foam_matter(name='foam'):
    """For places.waterline: a broken line of bubbles, thick at the hull, thin outward."""
    m = bpy.data.materials.get(name)
    if m: return m
    S = Surface(name, True); u = S.n.new('ShaderNodeUVMap'); q = S.n.new('ShaderNodeSeparateXYZ'); S.l.new(u.outputs[0], q.inputs[0]); out = N(S.t, q.outputs[1]); v, k = S.value(); bake(k, 'default_value', sec); lace = S.noise(9, 5, .7, .6, None, S.at(S.x, S.y, v * .30)).step(.36, .60) * .7 + S.noise(38, 3, .6).step(.4, .6) * .5; a = (lace - out * 1.05 + .22).step(.0, .35); S.done('#dfe5e1', .75, [(S.noise(60, 3), .004)]); S.l.new(a.sock, S.I['Alpha']); S.m.surface_render_method = 'DITHERED'; return S.m
