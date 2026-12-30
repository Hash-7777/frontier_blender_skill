# Made by Seif Hashish.
"""Plants a game can afford: real leaves drawn once onto one sheet, cards cut close around them, crowns that grow like trees. Game units, meters.

  S = sheet('out/plants', ['broad'] * 3 + ['small'] * 3 + ['petal'] * 2 + ['feather', 'feather', 'palm', 'grass'], 2048)      one picture, one material for every plant of a place
  T = tree(S, 'broad', high=7, wide=6, stems=2, seed=3);  B = bush(S, high=2.4, wide=3.2, flowers='petal');  H = hedge(S, 6, .8, 1.6)
  V = vine(S, [(0, 0, 2), (4, 0, 2)], out=(0, -1, 0), drop=1.4);  P = palm(S, high=8);  G = tufts(S, points)
  T.mesh('Tree')                    an object: wood and leaves, two materials, colors for shade, wind for the shader, shading from the whole crown
  T.lods('Tree', (1, .45, .18, .06))     fewer and larger cards, never thinner ones: the crown stays as full as it was. Prints how full, measured
  T.price()                         triangles, layers painted over each other, how much of the cards is empty

What makes them look alive: light through the leaves (thin()), darkness that grows inward and is measured, young leaves outside and old ones inside,
flowers only where sun reaches, wood that is seen, a foot that spreads into the ground. What there never is: a dark shell inside the crown."""
import bpy, json, math, os
import numpy as np
from mathutils import Vector
from bl_kit import chip

def lin(h): c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def unit(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

# ---------------------------------------------------------------- the leaves themselves, drawn once
GREEN = dict(broad=('#75904f', '#a0ae63', '#617d49'), small=('#6c8752', '#889c5c', '#587348'), feather=('#82985a', '#a0b068', '#6e8650'), palm=('#5a6f38', '#76854a', '#4b5e33'), grass=('#6d7f3c', '#8d9150', '#a59a62'), petal=('#c2337a', '#d14f8f', '#a82468'), fallen=('#b08a3c', '#8d6330', '#c2a552'))
class Pen:
    """Collects leaves as small bent sheets with a fold, a rib and veins."""
    def __init__(p, seed): p.r = np.random.default_rng(seed); p.V, p.F, p.C, p.n = [], [], [], 0
    def leaf(p, at, way, side, L, W, color, fold=.35, curl=.25, k=(8, 4), veins=7, tip=1.0, shade=1.0):
        a, b = k; t, u = np.meshgrid(np.linspace(0, 1, a + 1), np.linspace(-1, 1, b + 1), indexing='ij'); way, side = unit(way), unit(side); up = np.cross(side, way); w = (np.maximum(t, 1e-3) ** .62 * np.maximum(1 - t, 0) ** (.72 * tip)); w = w / w.max() * W / 2
        X = np.asarray(at, float) + (t * L)[..., None] * way + (u * w)[..., None] * side + (np.abs(u) * w * fold - curl * L * t * t)[..., None] * up; rib = np.exp(-(u / .10) ** 2); vein = np.exp(-(((t * veins + np.abs(u) * 1.4) % 1 - .5) / .12) ** 2) * (np.abs(u) > .08); c = color * (1 + .32 * rib + .14 * vein - .12 * np.abs(u) + p.r.normal(0, .02, t.shape))[..., None] * shade; i = np.arange((a + 1) * (b + 1)).reshape(a + 1, b + 1) + p.n
        p.V.append(X.reshape(-1, 3)); p.C.append(c.reshape(-1, 3)); p.F.append(np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)); p.n += i.size
    def twig(p, P, w, color='#6a5a40'):
        P = np.asarray(P, float); d = unit(np.gradient(P, axis=0)); s = np.stack([-d[:, 1], d[:, 0], 0 * d[:, 0]], 1) * (w * np.linspace(1, .4, len(P)))[:, None]; i = np.arange(len(P)) * 2 + p.n; p.V.append(np.stack([P - s, P + s], 1).reshape(-1, 3)); p.C.append(np.tile(lin(color), (len(P) * 2, 1))); p.F.append(np.stack([i[:-1], i[1:], i[1:] + 1, i[:-1] + 1], 1)); p.n += len(P) * 2
    def hue(p, kind): G = [lin(c) for c in GREEN[kind]]; return (G[0] * (1 - (q := p.r.random())) + G[p.r.integers(1, 3)] * q) * p.r.uniform(.88, 1.12)
def _turn(a, d): return np.array([math.cos(a) * d[0] - math.sin(a) * d[1], math.sin(a) * d[0] + math.cos(a) * d[1], d[2] if len(d) > 2 else 0.0])
def spray(kind, seed):
    """One spray in a square of side 1, its stalk at the middle of the lower side."""
    p = Pen(seed); r = p.r; flat = lambda way, roll: unit(np.array([way[1], -way[0], 0]) * math.cos(roll) + np.array([0, 0, 1]) * math.sin(roll))
    def put(at, a, L, W, k=(8, 4), color=None, shade=1.0, **q): way = np.array([math.sin(a), math.cos(a), r.uniform(-.25, .25)]); p.leaf(at, way, flat(way, r.normal(0, .5)), L, W, p.hue(kind) if color is None else color, k=k, shade=shade, **q)
    if kind in ('broad', 'small'):
        L, side, step_, per = (.158, 7, .085, 8) if kind == 'broad' else (.115, 9, .05, 9); bend = r.uniform(-.12, .12); mid = lambda t: np.array([bend * math.sin(t * 2.4), -.5 + t * .80, .02]); p.twig([mid(t) for t in np.linspace(0, 1, 9)], .008); jobs = []
        for j in range(side): t = .22 + .70 * j / side; s = (-1) ** j; a = s * r.uniform(.65, 1.0); l = (.40 if kind == 'broad' else .36) * (1 - t * .42); o = mid(t); d = np.array([math.sin(a), math.cos(a), r.uniform(-.2, .2)]); p.twig([o + d * l * q for q in (0, .4, .8)], .005); jobs += [(o + d * l * q, a + (-1) ** m * r.uniform(.45, .85), r.uniform(-.12, .1)) for m, q in enumerate(np.linspace(.18, 1, per))] + [(o + d * l, a, .05)]
        jobs += [(mid(t), (-1) ** m * r.uniform(.5, .9), r.uniform(-.1, .1)) for m, t in enumerate(np.linspace(.3, 1, per))] + [(mid(1), bend, .08)]
        for o, a, z in sorted(jobs, key=lambda q: q[2]): l = L * r.uniform(.72, 1.1); put(o + np.array([0, 0, z]), a, l, l * r.uniform(.44, .54), shade=.70 + .30 * np.clip((z + .12) / .2, 0, 1), curl=r.uniform(.05, .35))
    elif kind == 'petal':
        for j in range(7): a = r.uniform(-1.2, 1.2); l = r.uniform(.13, .19); put(np.array([r.uniform(-.25, .25), r.uniform(-.40, .15), -.12]), a, l, l * .55, color=lin('#50692f') * r.uniform(.7, 1), shade=.75)
        p.twig([(0, -.5, -.05), (.03, -.2, -.02), (-.02, .2, 0)], .008)
        for j in range(23):
            a, q = j * 2.4, .41 * math.sqrt((j + .5) / 23); o = np.array([math.cos(a) * q, math.sin(a) * q * 1.05 - .02, .02 + .1 * r.random()]); c = p.hue(kind); turn = r.uniform(0, 6.3); sh = r.uniform(.78, 1.0)
            for m in range(3): b = turn + m * 2.094 + r.normal(0, .15); way = np.array([math.sin(b), math.cos(b), .75]); l = r.uniform(.105, .135); p.leaf(o, way, unit(np.cross(way, (0, 0, 1))), l, l * .86, c * r.uniform(.92, 1.08), fold=.25, curl=-.18, k=(7, 6), veins=5, shade=sh)
            p.leaf(o + np.array([0, 0, .06]), (math.sin(turn), math.cos(turn), .3), (math.cos(turn), -math.sin(turn), 0), .035, .028, lin('#e9e2c0'), k=(3, 2))
    elif kind == 'feather':
        bend = r.uniform(-.08, .08); mid = lambda t: np.array([bend * t * t, -.5 + t * .96, 0]); p.twig([mid(t) for t in np.linspace(0, 1, 8)], .006, '#6c7a3c')
        for t in np.linspace(.10, .97, 11):
            for s in (-1, 1):
                a = s * (1.05 - .45 * t); l = .44 * math.sin(math.pi * (.16 + .74 * t)) ** .8 * r.uniform(.92, 1.05); o = mid(t); d = np.array([math.sin(a), math.cos(a), -.12]); e = lambda q: o + d * l * q + np.array([0, -.10 * l * q * q, 0]); p.twig([e(q) for q in (0, .35, .7, 1)], .003, '#6c7a3c'); c = p.hue(kind); sh = r.uniform(.82, 1.05)
                for q in np.linspace(.07, 1, 17):
                    for w in (-1, 1): b = a + w * 1.02; m = .062 * math.sin(math.pi * (.12 + .8 * q)) ** .5; p.leaf(e(q), (math.sin(b), math.cos(b), .1), (math.cos(b), -math.sin(b), r.uniform(-.3, .3)), m, m * .40, c * r.uniform(.9, 1.1), k=(3, 2), shade=sh, tip=.6)
    elif kind == 'palm':          # drawn 3.2 times longer than wide and squeezed into the square
        p.twig([(0, -.5, .02), (0, 0, .02), (0, .49, .02)], .011, '#9a9a5c')
        for q in np.linspace(.015, .985, 46):
            for s in (-1, 1): b = s * (1.0 - .62 * q + r.normal(0, .035)); m = .56 * (math.sin(math.pi * min(1, .10 + q * .86)) ** .55) * r.uniform(.93, 1.0); way = np.array([math.sin(b), math.cos(b), r.uniform(-.12, .12)]); p.leaf((0, (q - .5) * 3.2, 0), way, flat(way, r.normal(0, .25)), m, .040, p.hue(kind), fold=.6, curl=.10, k=(7, 2), veins=0, tip=1.1)
        for v in p.V[1:]: v[:, 1] /= 3.2
    elif kind == 'grass':
        for j in range(44): x = r.normal(0, .15); a = x * 1.4 + r.normal(0, .22); l = r.uniform(.35, .92) * (1 - abs(x) * .8); way = np.array([math.sin(a), math.cos(a), 0]); p.leaf((x * .6, -.5, r.uniform(-.1, .1)), way, (way[1], -way[0], r.uniform(-.4, .4)), l, .020, p.hue(kind), k=(7, 2), veins=0, curl=r.uniform(-.2, .2), tip=1.4); p.V[-1][:, 0] += np.sign(a) * (p.V[-1][:, 1] + .5) ** 2 * r.uniform(0, .22)
    elif kind == 'fallen': a = r.uniform(-.3, .3); p.leaf((-.42 * math.sin(a), -.44, 0), (math.sin(a), math.cos(a), 0), (math.cos(a), -math.sin(a), .1), .90, .40, p.hue(kind), k=(12, 8), veins=8, curl=.05); p.twig([(-.5 * math.sin(a), -.5, 0), (-.42 * math.sin(a), -.42, 0)], .010)
    V, C, F = np.concatenate(p.V), np.concatenate(p.C), np.concatenate(p.F); k = min(1, .49 / np.abs(V[:, 0]).max(), .99 / (V[:, 1].max() + .5)); V[:, 0] *= k; V[:, 1] = np.maximum(-.5, (V[:, 1] + .5) * k - .5); return V, C, F

def _fill(c, a):
    """The color of the leaves runs on under the empty places: no light rim, no dark one, at any distance."""
    if min(a.shape) <= 2: return c / np.maximum(a, 1e-6)[..., None] * (a > 1e-6)[..., None]
    h, w = a.shape; q = lambda x: x.reshape(h // 2, 2, w // 2, 2, *x.shape[2:]).mean((1, 3)); small = _fill(q(c), q(a)); up = small.repeat(2, 0).repeat(2, 1); return c + up * (1 - a)[..., None] if h > 2 else up
def cover(a, cut=.5, levels=6):
    """How much the small copies of the picture must be strengthened so that far leaves stay as many as near ones."""
    full = (a > cut).mean(); out = []
    for _ in range(levels): lo, hi = .5, 4.0; [(lo, hi) for _ in range(18) if [m := (lo + hi) / 2, (hi := m) if (a * m > cut).mean() > full else (lo := m)]]; out.append(round((lo + hi) / 2, 2)); a = a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2).mean((1, 3))
    out[0] = 1.0; return out
def _dop(P, k=8):
    """The smallest corner figure with k fixed directions around all points: cards are cut along it."""
    A = np.arange(k) * 2 * math.pi / k + math.pi / k; N = np.stack([np.cos(A), np.sin(A)], 1); d = (P @ N.T).max(0) + .006; Q = []
    for i in range(k): j = (i + 1) % k; Q.append(np.linalg.solve(np.stack([N[i], N[j]]), (d[i], d[j])))
    return np.clip(np.array(Q), -.5, .5)
def sheet(folder, kinds, size=2048, seed=1):
    """Draws every spray once and returns the sheet: pictures, material, and for each spray where it lies and how its card is cut."""
    os.makedirs(folder, exist_ok=True); n = math.ceil(math.sqrt(len(kinds))); n = 2 ** math.ceil(math.log2(n)); s = bpy.data.scenes.new('sheet'); keep = bpy.context.window.scene; bpy.context.window.scene = s; m = bpy.data.materials.new('ink'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); out = t.nodes.new('ShaderNodeOutputMaterial'); e = t.nodes.new('ShaderNodeEmission'); at = t.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'ink'; t.links.new(e.outputs[0], out.inputs[0]); t.links.new(at.outputs['Color'], e.inputs[0]); geo = t.nodes.new('ShaderNodeNewGeometry'); big = size * 2 if size <= 2048 else size
    for i, kind in enumerate(kinds):
        V, C, F = spray(kind, seed * 100 + i); me = bpy.data.meshes.new('s'); me.from_pydata((V * (.94, .94, .5)).tolist(), [], F.tolist()); me.shade_smooth(); a = me.color_attributes.new('ink', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[C, np.ones(len(C))].astype('f4').ravel()); me.materials.append(m); o = bpy.data.objects.new('s', me); o.location = (i % n + .5, i // n + .5, 0); s.collection.objects.link(o)
    d = bpy.data.cameras.new('c'); d.type = 'ORTHO'; d.ortho_scale = n; c = bpy.data.objects.new('c', d); c.location = (n / 2, n / 2, 5); s.collection.objects.link(c); s.camera = c; q = s.render; q.engine = 'BLENDER_EEVEE'; q.resolution_x = q.resolution_y = big; q.film_transparent = True; q.image_settings.file_format = 'OPEN_EXR'; q.image_settings.color_mode = 'RGBA'; q.image_settings.color_depth = '16'; s.eevee.taa_render_samples = 16; s.view_settings.view_transform = 'Raw'; got = []
    for what in ('color', 'normal'):
        if what == 'normal': w = t.nodes.new('ShaderNodeVectorMath'); w.operation = 'MULTIPLY_ADD'; w.inputs[1].default_value = w.inputs[2].default_value = (.5, .5, .5); t.links.new(geo.outputs['Normal'], w.inputs[0]); t.links.new(w.outputs[0], e.inputs[0])
        q.filepath = os.path.abspath(f'{folder}/ink.exr'); bpy.ops.render.render(write_still=True, scene=s.name); im = bpy.data.images.load(q.filepath); a = np.empty(big * big * 4, 'f4'); im.pixels.foreach_get(a); a = a.reshape(big, big, 4); bpy.data.images.remove(im); os.remove(q.filepath); k = big // size; got.append(a.reshape(size, k, size, k, 4).mean((1, 3)) if k > 1 else a)
    bpy.context.window.scene = keep; bpy.data.scenes.remove(s); col, nor = got; A = np.clip(col[..., 3], 0, 1); C = _fill(col[..., :3], A) * 1.3; N = _fill(nor[..., :3], A) * 2 - 1; N[..., :2] *= np.sign(N[..., 2:] + 1e-6); N[..., 2] = np.abs(N[..., 2]) + .25; N = unit(N); srgb = np.where(C <= .0031308, C * 12.92, 1.055 * np.maximum(C, 1e-9) ** (1 / 2.4) - .055); B = []
    for i, kind in enumerate(kinds): x, y = i % n * size // n, i // n * size // n; a = A[y:y + size // n, x:x + size // n]; j, l = np.nonzero(a > .25); P = np.stack([l + .5, j + .5], 1) / (size // n) - .5; B.append(dict(kind=kind, x=i % n / n, y=i // n / n, s=1 / n, cut=_dop(P[:: max(1, len(P) // 20000)]).tolist(), full=round(float((a > .5).mean()), 3)))
    files = {}
    for tag, px, color in (('color', np.dstack([np.clip(srgb, 0, 1), np.clip(A * 1.1, 0, 1)]), True), ('normal', np.dstack([N * .5 + .5, np.ones_like(A)]), False)): im = bpy.data.images.new('plants ' + tag, size, size, alpha=color); im.colorspace_settings.name = 'sRGB' if color else 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED' if color else 'NONE'; im.pixels.foreach_set(px.astype('f4').ravel()); im.filepath_raw = files[tag] = os.path.abspath(f'{folder}/plants_{tag}.png'); im.file_format = 'PNG'; im.save()
    S = dict(files=files, cells=B, cover=cover(A)); json.dump(S, open(f'{folder}/plants.json', 'w'), indent=1); print(f'plants: {len(kinds)} sprays on {size} x {size}; cards are {np.mean([_area(c["cut"]) for c in B]):.0%} of a square, leaves fill {np.mean([c["full"] / _area(c["cut"]) for c in B]):.0%} of the cards; far copies x {S["cover"]}'); return S
def _area(P): P = np.asarray(P); x, y = P.T; return abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2
def leaf_matter(S, name='plants', thin=.0):
    """The one material of all plants. thin: how much light comes through (.45 looks right). An exported file keeps 0: there the game's own shader does it."""
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']; m.use_backface_culling = False; m.surface_render_method = 'DITHERED'
    def pic(p, c): x = n.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(p, check_existing=True); x.image.colorspace_settings.name = 'sRGB' if c else 'Non-Color'; x.image.alpha_mode = 'CHANNEL_PACKED' if c else 'NONE'; return x
    t = pic(S['files']['color'], True); v = n.new('ShaderNodeVertexColor'); v.layer_name = 'Color'; k = n.new('ShaderNodeMix'); k.data_type = 'RGBA'; k.blend_type = 'MULTIPLY'; k.inputs[0].default_value = 1; l.new(t.outputs[0], k.inputs[6]); l.new(v.outputs[0], k.inputs[7]); l.new(k.outputs[2], b.inputs['Base Color']); g = n.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .5; l.new(t.outputs[1], g.inputs[0]); l.new(g.outputs[0], b.inputs['Alpha']); b.inputs['Roughness'].default_value = .62; b.inputs['Specular IOR Level'].default_value = .32; q = n.new('ShaderNodeNormalMap'); q.inputs[0].default_value = .7; l.new(pic(S['files']['normal'], False).outputs[0], q.inputs[1]); l.new(q.outputs[0], b.inputs['Normal'])
    geo = n.new('ShaderNodeNewGeometry'); dot = n.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; l.new(geo.outputs['True Normal'], dot.inputs[0]); l.new(geo.outputs['Incoming'], dot.inputs[1]); side = n.new('ShaderNodeMath'); side.operation = 'ABSOLUTE'; l.new(dot.outputs['Value'], side.inputs[0]); ramp = n.new('ShaderNodeMapRange'); [setattr(ramp.inputs[i], 'default_value', q) for i, q in ((1, .06), (2, .30), (3, 1.01), (4, .5))]; l.new(side.outputs[0], ramp.inputs[0]); thin and l.new(ramp.outputs[0], g.inputs[1])          # seen from the side a card is a streak: there it fades
    if thin: z = n.new('ShaderNodeBsdfTranslucent'); w = n.new('ShaderNodeMix'); w.data_type = 'RGBA'; w.blend_type = 'MULTIPLY'; w.inputs[0].default_value = 1; l.new(k.outputs[2], w.inputs[6]); w.inputs[7].default_value = (1.65, 1.55, .58, 1); l.new(w.outputs[2], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .16; l.new(w.outputs[2], z.inputs[0]); x = n.new('ShaderNodeMixShader'); x.inputs[0].default_value = thin; y = n.new('ShaderNodeBsdfTransparent'); h = n.new('ShaderNodeMixShader'); l.new(b.outputs[0], x.inputs[1]); l.new(z.outputs[0], x.inputs[2]); l.new(g.outputs[0], h.inputs[0]); l.new(y.outputs[0], h.inputs[1]); l.new(x.outputs[0], h.inputs[2]); l.new(h.outputs[0], n['Material Output'].inputs[0]); b.inputs['Alpha'].default_value = 1; [l.remove(e) for e in list(b.inputs['Alpha'].links)]
    return m
def bark_matter(folder='', color='#8c7a66', name='bark'):
    """folder: where tiles.py put bark_color.png and its two sisters."""
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']; b.inputs['Roughness'].default_value = .92; b.inputs['Base Color'].default_value = (*lin(color), 1); p = os.path.join(folder, 'bark_color.png')
    if folder and os.path.exists(p): t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.abspath(p), check_existing=True); l.new(t.outputs[0], b.inputs['Base Color']); x = n.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(os.path.abspath(p.replace('color', 'normal')), check_existing=True); x.image.colorspace_settings.name = 'Non-Color'; q = n.new('ShaderNodeNormalMap'); l.new(x.outputs[0], q.inputs[1]); l.new(q.outputs[0], b.inputs['Normal'])
    return m

# ---------------------------------------------------------------- growing
def grow(goals, roots, step=.26, near=.42, far=3.0, most=260):
    """Branches reach for free light: every goal pulls the nearest tip, and is used up when one gets there. Returns points and their parents."""
    P, up = [np.asarray(q, float) for R in roots for q in R], []
    for R in roots: b = len(up); up += [-1] + list(range(b, b + len(R) - 1))
    G = np.asarray(goals, float); P = np.array(P); up = np.array(up); r = np.random.default_rng(1)
    for _ in range(most):
        if not len(G): break
        D = np.linalg.norm(G[:, None] - P[None], axis=2); who = D.argmin(1); d = D[np.arange(len(G)), who]; on = d < (far if len(P) > 40 else 99); new = []
        for i in np.unique(who[on]): v = unit((unit(G[on & (who == i)] - P[i])).mean(0) + r.normal(0, .10, 3) + (0, 0, .06)); q = P[i] + v * step; (np.linalg.norm(P - q, axis=1).min() > step * .35) and new.append((i, q))
        if not new: G = G[d > d.min() + 1e-6]; continue
        up = np.r_[up, [i for i, _ in new]]; P = np.vstack([P, [q for _, q in new]]); G = G[np.linalg.norm(G[:, None] - P[None], axis=2).min(1) > near]
    return P, up
class Plant:
    def __init__(s, S, wood=None): s.S = S; s.wood = wood; s.cards = dict(at=[], way=[], out=[], size=[], cell=[], tint=[], shade=[], n=[]); s.tubes = []; s.strips = []; s.solid = None; s.middle = np.zeros(3); s.reach = np.ones(3); s.matter = None; s.fit = {1: 1.0, 1.0: 1.0}
    def pick(s, kind, r): return int(r.choice([i for i, c in enumerate(s.S['cells']) if c['kind'] == kind]))
    def add(s, at, way, out, size, cell, tint, n=1): c = s.cards; [c[k].append(v) for k, v in zip(('at', 'way', 'out', 'size', 'cell', 'tint', 'n'), (np.asarray(at, float), unit(way), unit(out), size, cell, np.asarray(tint, float), n))]
    def settle(s, seed=0, dark=.68, spare=0.0):
        """How much light each card gets: counted from what hangs between it and the sky."""
        c = s.cards; A = np.array(c['at']); n = len(A); w = np.zeros(n); R = float(np.max(s.reach)) * .55 + .3; Z = np.array(c['size'])
        for i in range(n): d = A - A[i]; l = np.linalg.norm(d, axis=1); m = (l < R) & (l > .02); w[i] = (np.maximum(0, d[m] @ np.array((.25, -.15, .95)) / l[m]) * Z[m] ** 2 * (1 - l[m] / R)).sum()
        if spare: B = (A - s.middle) / s.reach; q = np.array([np.exp(-4 * np.linalg.norm(A - A[i], axis=1) / R) @ np.maximum(0, (A - A[i]) @ unit(B[i] + 1e-6)) for i in range(n)]); on = q <= np.quantile(q, 1 - spare); [c.__setitem__(k, [v for v, z in zip(c[k], on) if z]) for k in c if k != 'shade']; w = w[on]; n = len(w)          # what nobody can see behind the others is not painted
        w = w / max(1e-6, np.percentile(w, 92)); c['shade'] = 1 - (1 - dark) * np.clip(w, 0, 1) ** .75; s.order = np.random.default_rng(seed).permutation(n); return s
    def _wood(s, least, less):
        V, F, U, C, W = [], [], [], [], []; n = 0; top = max((p[:, 2].max() for p, _ in s.tubes), default=1)
        for P, R in s.tubes:
            if R[0] < least: continue
            keep = R >= least * .5; keep[:2] = True; P, R = P[keep], R[keep]
            if len(P) > 3:          # a ring only where the branch has really turned or thinned
                i, d_ = [0], unit(np.diff(P, axis=0)); lim = math.cos(.20 * less ** .5)
                for j in range(1, len(P) - 1):
                    if d_[j] @ d_[i[-1]] < lim or R[j] < R[i[-1]] * (.72 if less == 1 else .55) or (R[0] > .05 and P[j, 2] < .5): i.append(j)
                i.append(len(P) - 1); P, R = P[i], R[i]
            k = int(np.clip(round((3 + R[0] * 36) / less ** .6), 3, 9)); d = unit(np.gradient(P, axis=0)); a = np.cross(d[0], (.31, .95, .02)); a = unit(a); around = max(1, round(2 * math.pi * R[0] * 1.2)); run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; th = np.linspace(0, 2 * math.pi, k + 1)
            for i in range(len(P)): a = unit(a - d[i] * (a @ d[i])); b = np.cross(d[i], a); lobe = 1 + (.30 * np.cos(5 * th + 1) + .12 * np.cos(3 * th)) * math.exp(-max(0, P[i, 2]) / .22) * (R[0] > .05); V.append(P[i] + (np.cos(th)[:, None] * a + np.sin(th)[:, None] * b) * (R[i] * lobe)[:, None]); U.append(np.stack([th / 2 / math.pi * around, np.full(k + 1, run[i])], 1)); C.append(np.full((k + 1, 3), .55 + .45 * min(1, R[i] / .05 + .3)) * (1 - .45 * math.exp(-max(0, P[i, 2]) / .10) * (R[0] > .03))); W.append(np.tile((max(0, P[i, 2] / top) ** 1.7 * .6, .5, 0), (k + 1, 1)))
            q = np.arange(len(P) * (k + 1)).reshape(len(P), k + 1) + n; F.append(np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], -1).reshape(-1, 4)); n += q.size
        return (np.concatenate(V), np.concatenate(F), np.concatenate(U), np.concatenate(C), np.concatenate(W)) if V else None
    def _leaves(s, share):
        c = s.cards; n = len(c['at']); I = s.order[:max(6, round(n * share))] if n else []; grow_ = s.fit.get(share, share ** -.40); V, F, U, C, N, W = [], [], [], [], [], []; b = 0; r = np.random.default_rng(5); top = max(1e-6, s.middle[2] + s.reach[2])
        for i in I:
            e = s.S['cells'][c['cell'][i]]; Q = np.array(e['cut']); m = c['n'][i] if share > .5 else max(1, c['n'][i] - 1); size = c['size'][i] * grow_ * (1 if share > .5 else math.sqrt(c['n'][i] / m)); y = c['way'][i]; o = unit(c['out'][i] - y * (c['out'][i] @ y)); x = np.cross(y, o); ball = unit((c['at'][i] - s.middle) / s.reach); lo = Q[:, 1] + .5
            for j in range(m):
                a = (j - (m - 1) / 2) * math.pi / max(m, 1) * .92; X = x * math.cos(a) + o * math.sin(a); O = np.cross(X, y); O = O if O @ (ball + (0, 0, .2)) >= 0 else -O; bow = -.32 * Q[:, 0] ** 2 - .16 * lo ** 2; P = c['at'][i] + (Q[:, :1] * X + lo[:, None] * y + bow[:, None] * O) * size; X, Q_ = (X, Q) if np.cross(X, y) @ O > 0 else (X, Q[::-1]); P = P if Q_ is Q else P[::-1]; V.append(P); k = len(P); F.append([(b, b + t, b + t + 1) for t in range(1, k - 1)]); U.append(np.stack([e['x'] + (Q_[:, 0] + .5) * e['s'], e['y'] + (Q_[:, 1] + .5) * e['s']], 1)); C.append(np.tile(c['tint'][i] * c['shade'][i], (k, 1)) * (.86 + .14 * (Q_[:, 1:] + .5))); N.append(unit(ball * .72 + O * .28 + unit(P - s.middle) * .25)); W.append(np.stack([np.full(k, np.clip(P[:, 2].mean() / top, 0, 1) ** 1.6), np.full(k, r.random()), Q_[:, 1] + .5], 1)); b += k
        for P, tint, cell, wide in s.strips:          # palm leaves: one strip along its rib, folded
            e = s.S['cells'][cell]; k = 7 if share > .5 else 4; P = P[np.linspace(0, len(P) - 1, k).round().astype(int)]; d = unit(np.gradient(P, axis=0)); x = unit(np.cross(d, (0, 0, 1))); up = np.cross(x, d); t = np.linspace(0, 1, k); G = [P + x * z * wide / 2 + up * (abs(z) * wide * .20) for z in (-1, 0, 1)]; V.append(np.stack(G, 1).reshape(-1, 3)); q = np.arange(k * 3).reshape(k, 3) + b; F.append([tuple(f) for a in (0, 1) for f in np.r_[np.stack([q[:-1, a], q[:-1, a + 1], q[1:, a + 1]], 1), np.stack([q[:-1, a], q[1:, a + 1], q[1:, a]], 1)]]); U.append(np.stack([e['x'] + np.tile((.03, .5, .97), k) * e['s'], e['y'] + np.repeat(.03 + t * .94, 3) * e['s']], 1)); C.append(np.repeat(np.asarray(tint)[None] * (.55 + .45 * np.clip(t * 2.5, 0, 1))[:, None], 3, 0)); N.append(unit(np.repeat(up, 3, 0) + unit(np.stack(G, 1).reshape(-1, 3) - s.middle) * .5)); W.append(np.stack([np.repeat(.4 + t * .6, 3), np.full(k * 3, r.random()), np.tile((1, 0, 1), k)], 1)); b += k * 3
        return (np.concatenate(V), [f for g in F for f in g], np.concatenate(U), np.concatenate(C), np.concatenate(N), np.concatenate(W)) if V else None
    def mesh(s, name='Plant', share=1.0, link=True):
        """One object. Colors: 'Color' multiplies the picture; 'wind' red how far it bends, green each spray's own moment, blue the flutter at its rim."""
        w = s._wood(.010 if share > .8 else .022 if share > .3 else .05, 1 if share > .8 else 2 if share > .3 else 3); f = s._leaves(share); me = bpy.data.meshes.new(name); V, F, U, C, N, W, M = [], [], [], [], [], [], []; b = 0
        for part, k in ((w, 0), (f, 1)):
            if part is None: continue
            V.append(part[0]); F += [tuple(int(i) + b for i in q) for q in part[1]]; U.append(part[2]); C.append(part[3]); W.append(part[-1]); M += [k] * len(part[1]); N.append(part[4] if k else np.zeros((len(part[0]), 3))); b += len(part[0])
        me.from_pydata(np.concatenate(V).tolist(), [], F); me.shade_smooth(); U, C, N, W = map(np.concatenate, (U, C, N, W)); l = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', l); me.uv_layers.new(name='net').data.foreach_set('uv', U[l].astype('f4').ravel()); me.color_attributes.new('Color', 'BYTE_COLOR', 'POINT').data.foreach_set('color', np.c_[np.clip(C / 1.3, 0, 1), np.ones(len(C))].astype('f4').ravel()); me.color_attributes.new('wind', 'BYTE_COLOR', 'POINT').data.foreach_set('color', np.c_[np.clip(W, 0, 1), np.ones(len(W))].astype('f4').ravel()); me.color_attributes.active_color_index = 0; me.color_attributes.render_color_index = 0
        [me.materials.append(x) for x in (s.wood or bark_matter(), s.matter or leaf_matter(s.S))]; s.wood, s.matter = me.materials[0], me.materials[1]; me.polygons.foreach_set('material_index', M); me.update(); A = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('normal', A); A = A.reshape(-1, 3); me.normals_split_custom_set_from_vertices(np.where(np.abs(N).sum(1, keepdims=True) > 0, N, A).tolist()); o = bpy.data.objects.new(name, me); link and bpy.context.scene.collection.objects.link(o); return o
    def price(s, share=1.0):
        """Triangles, and how often the chip paints the same dot: all card area as seen from the side, over the outline of the plant."""
        f = s._leaves(share); w = s._wood(.010 if share > .8 else .022 if share > .3 else .05, 1 if share > .8 else 2 if share > .3 else 3); V = f[0]; T = np.array(f[1]); n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]) / 2; L = []
        for a in (0, 1.05, 2.1): d = np.array((math.cos(a), math.sin(a), .12)); d = unit(d); x = unit(np.cross(d, (0, 0, 1))); z = np.cross(x, d); q = np.stack([V @ x, V @ z], 1); g = np.ptp(q, axis=0).max() / 48; k = ((q[T].mean(1) - q.min(0)) / g).astype(int); L.append(np.abs(n @ d).sum() / (len(np.unique(k[:, 0] * 1000 + k[:, 1])) * g * g))
        return dict(triangles=int(len(T) + (len(w[1]) * 2 if w else 0)), cards=int(len(s.cards['at']) * share), layers=round(float(np.mean(L)), 1), materials=2)
    def lods(s, name, shares=(1, .45, .18, .06), height=1080, view=60):
        """Each far copy is made as full as the near one: its cards grow until the measured cover fits. It says from how many meters nobody sees the change."""
        out = [s.mesh(f'SM_{name}', 1)]; full = fullness(out[0]); tall = s.middle[2] + s.reach[2]; print(f'  {out[0].name}: {tris(out[0]):,} triangles, {s.price()["layers"]} layers')
        for i, q in enumerate(shares[1:], 1):
            lo, hi, k = .7, 4.0, q ** -.40
            for _ in range(5): s.fit[q] = k; o = s.mesh('try', q); f = fullness(o) / full; m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m); lo, hi = (k, hi) if f < 1 else (lo, k); k = k if abs(f - 1) < .05 else float(np.clip(k * f ** -.6, lo + (hi - lo) * .1, hi - (hi - lo) * .1))
            o = s.mesh(f'SM_{name}_LOD{i}', q); mean = float(np.mean(s.cards['size'])) * s.fit[q] if s.cards['at'] else tall * .10; o['from_meters'] = round(mean * .16 * height / (2 * math.tan(math.radians(view) / 2)) / 3, 1); out.append(o); print(f'  {o.name}: {tris(o):,} triangles, {s.price(q)["layers"]} layers, {fullness(o) / full:.0%} as full, from {o["from_meters"]} m')
        return out
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def fullness(o, size=160):
    """What share of a square around it the plant covers, seen from two sides."""
    s = bpy.data.scenes.new('full'); keep = bpy.context.window.scene; bpy.context.window.scene = s; q = bpy.data.objects.new('q', o.data); s.collection.objects.link(q); V = np.empty(len(o.data.vertices) * 3, 'f4'); o.data.vertices.foreach_get('co', V); V = V.reshape(-1, 3); lo, hi = V.min(0), V.max(0); mid = (lo + hi) / 2; d = bpy.data.cameras.new('c'); d.type = 'ORTHO'; d.ortho_scale = 1.0; c = bpy.data.objects.new('c', d); s.collection.objects.link(c); s.camera = c; r = s.render; r.engine = 'BLENDER_EEVEE'; r.resolution_x = r.resolution_y = size; r.film_transparent = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; s.eevee.taa_render_samples = 8; p = os.path.join(bpy.app.tempdir, 'full.png'); r.filepath = p; tot = 0
    for a in (0, math.pi / 2): d.ortho_scale = 1; w = float(np.ptp(V, axis=0).max()) * 1.1; d.ortho_scale = w; c.location = Vector(mid) + Vector((math.sin(a), -math.cos(a), 0)) * w * 2; c.rotation_euler = (math.pi / 2, 0, a); d.clip_end = w * 5; bpy.ops.render.render(write_still=True, scene=s.name); im = bpy.data.images.load(p); x = np.empty(size * size * 4, 'f4'); im.pixels.foreach_get(x); bpy.data.images.remove(im); tot += x[3::4].mean() * w * w / 2
    bpy.context.window.scene = keep; bpy.data.scenes.remove(s); return tot

def _tubes(P, up, thick, tip=.006, power=2.35):
    """Every branch as thick as what it feeds: areas add up on the way down."""
    n = len(P); r = np.full(n, tip ** power); kids = [[] for _ in range(n)]
    for i in range(n - 1, -1, -1):
        if up[i] >= 0: r[up[i]] += r[i]; kids[up[i]].append(i)
    r = r ** (1 / power); base = max(r[i] for i in range(n) if up[i] < 0); r = tip + (r - r.min()) * (thick - tip) / max(1e-9, base - r.min()); Q = P.copy()
    for _ in range(3):
        for i in range(n):
            if up[i] >= 0 and kids[i]: Q[i] = Q[i] * .5 + (Q[up[i]] + Q[max(kids[i], key=lambda k: r[k])]) * .25
    out = []; todo = [i for i in range(n) if up[i] < 0]
    while todo:
        i = todo.pop(); c = [i] if up[i] < 0 else [up[i], i]
        while kids[c[-1]]: k = sorted(kids[c[-1]], key=lambda k: -r[k]); todo += k[1:]; c.append(k[0])
        R = r[c].copy(); R[0] = R[1] if up[i] >= 0 and len(c) > 1 else R[0]; z = Q[c]; R = R * (1 + .85 * np.exp(-np.maximum(0, z[:, 2]) / .16) * (R[0] > .05)); out.append((z, R))
    return out, Q, r, kids
def _crown(n, mid, reach, r, shape='ball', hollow=.45):
    """Goals for the branches: most of them near the outside, where the light is, in a few lobes so that no crown is an egg."""
    lobes = unit(r.normal(0, 1, (7, 3))); out = []
    while len(out) < n:
        v = unit(r.normal(0, 1, 3)); q = (hollow ** 3 + (1 - hollow ** 3) * r.random()) ** (1 / 3) * (.80 + .26 * max(0, float((lobes @ v).max())) ** 6)
        if shape == 'umbrella': v = v * (1, 1, 1); q = q if v[2] > -.05 else 0
        if shape == 'fountain' and v[2] < -.85: q = 0
        if q: p = np.asarray(mid) + v * q * np.asarray(reach); p[2] > .25 and out.append(p)
    return np.array(out)
def tree(S, kind='broad', high=7.0, wide=6.0, stems=1, seed=1, goals=430, clear=.32, shape='ball', thick=None, wood=None, spray_=None, fan=2, tint=((1, 1, 1), (1.18, 1.14, .82))):
    """clear: the share of its height that stays free of leaves. fan: cards at each twig, so that one of them always shows its face."""
    r = np.random.default_rng(seed); s = Plant(S, wood); reach = np.array((wide / 2, wide / 2, high * (1 - clear) / 2 * (1.0 if shape != 'umbrella' else 1.3))); s.middle = np.array((0, 0, high - reach[2] if shape != 'umbrella' else high * (clear + .12))); s.reach = reach; G = _crown(goals, s.middle, reach * .90, r, shape); roots = []; fork = high * clear * r.uniform(.75, 1.0)
    for i in range(stems): a = i * 2 * math.pi / max(1, stems) + r.uniform(0, 1); o = np.array((math.cos(a), math.sin(a), 0)) * (.09 * high / 7 if stems > 1 else 0); lean = np.array((math.cos(a), math.sin(a), 0)) * (.20 if stems > 1 else .04); z = np.r_[-.18, 0, .10, .26, np.arange(.55, fork, .30)]; roots.append([o + lean * max(0, q) * (1 + q * .12) + (r.normal(0, .02, 3) * (q > .3)) + np.array((0, 0, q)) for q in z])
    P, up = grow(G, roots, step=.030 * max(high, wide), near=(.024 if kind == 'feather' else .030) * max(high, wide), far=.5 * max(high, wide)); s.tubes, Q, R, kids = _tubes(P, up, thick or (.022 * high + .02) * (.72 if stems > 1 else 1)); size = spray_ or {'broad': .82, 'small': .64, 'feather': .70, 'petal': .55}.get(kind, .7) * (max(high, wide) / 7) ** .6; low = s.middle[2] - reach[2] * .2
    ends = [i for i in range(len(P)) if not kids[i]] + [i for i in range(len(P)) if kids[i] and up[i] >= 0 and R[i] < R.max() * .16 and r.random() < .55 and Q[i][2] > high * clear]
    for i in ends: d = unit(Q[i] - Q[up[i]]); out = unit((Q[i] - s.middle) / reach); way = unit(d * .55 + out * .55 + r.normal(0, .30, 3) - np.array((0, 0, .12))); young = np.clip(np.linalg.norm((Q[i] - s.middle) / reach) * 1.2 - .35 + r.normal(0, .18), 0, 1); s.add(Q[i] - way * size * .22, way, unit(out + (0, 0, .5) + r.normal(0, .25, 3)), size * r.uniform(.82, 1.16), s.pick(kind, r), (np.array(tint[0]) * (1 - young) + np.array(tint[1]) * young) * r.uniform(.90, 1.08), fan)
    return s.settle(seed, spare=.20)
def bush(S, high=2.2, wide=2.8, seed=1, leaves='small', flowers=None, bloom=.55, stems=6, goals=460, wood=None, tints=((1, 1, 1), (.92, .84, 1.06))):
    """Down to the ground, on stems that are seen. Flowers open where the light is: outside and above."""
    r = np.random.default_rng(seed); s = tree(S, leaves, high, wide, stems, seed, goals, .10, 'fountain', .007 * high + .010, wood, .40 * (high / 2.2) ** .5, 2); c = s.cards; s.middle[2] = high * .30; sh = np.asarray(c['shade'])
    if flowers:
        A = np.array(c['at']); lit = sh + .30 * (A[:, 2] / high) + r.normal(0, .07, len(sh)); cut = np.quantile(lit, 1 - bloom); patch = np.sin(A @ r.normal(0, 1.6, 3) + r.uniform(0, 6)) * .5 + .5
        for i in np.nonzero(lit > cut)[0]: c['cell'][i] = s.pick(flowers, r); c['tint'][i] = (np.array(tints[0]) * (1 - patch[i]) + np.array(tints[1]) * patch[i]) * r.uniform(.88, 1.08); c['size'][i] *= .92; c['way'][i] = unit(c['way'][i] * .6 + unit(A[i] - s.middle) * .7)
    return s
def hedge(S, long=4.0, deep=.7, high=1.5, seed=1, kind='small', dense=30, wood=None):
    """Cut by hand: nearly flat sides, a soft top, leaves that break the edge, thin at the foot where stems show. Its inside is a plain dark body: here one is right, nobody can look in."""
    r = np.random.default_rng(seed); s = Plant(S, wood); s.middle = np.array((0, 0, high * .45)); s.reach = np.array((long / 2, deep / 2, high * .6)); sides = [((0, -1, 0), long, high), ((0, 1, 0), long, high), ((-1, 0, 0), deep, high), ((1, 0, 0), deep, high), ((0, 0, 1), long, deep)]
    for n, a, b in sides:
        n = np.array(n, float); x = np.array((1., 0, 0)) if abs(n[0]) < .5 else np.array((0, 1., 0)); y = np.array((0, 0, 1.)) if n[2] < .5 else np.array((0, 1., 0)); k = max(1, int(a * b * dense))
        for _ in range(k):
            u, v = r.uniform(-.5, .5), r.random(); foot = n[2] < .5 and v < .13
            if foot and r.random() < .3: continue
            at = (n * (long / 2, deep / 2, 0) if n[2] < .5 else np.array((0, 0, high))) + x * u * a + (y * v * b if n[2] < .5 else y * (v - .5) * b); at = at + n * (r.normal(-.05, .035) + .04 * math.sin(at[0] * 2.1 + at[2] * 3 + seed)); way = unit(y * r.uniform(.2, 1) + x * r.normal(0, .8) + n * r.uniform(.10, .55)); s.add(at - way * .12, way, n + r.normal(0, .30, 3), r.uniform(.44, .62), s.pick(kind, r), np.array((1, 1, 1)) * (1 + .22 * (n[2] > .5)) * r.uniform(.85, 1.12), 1)
    s.settle(seed, .62); s.cards['shade'] = s.cards['shade'] * np.clip(.55 + np.array(s.cards['at'])[:, 2] / high * .55, 0, 1); s.tubes = [(np.array([(x, y, -.1), (x + r.normal(0, .03), y, .15), (x + r.normal(0, .06), y * .8, high * .4)]), np.array((.022, .018, .012))) for x, y in zip(np.arange(-long / 2 + .2, long / 2 - .1, .34), r.uniform(-deep * .28, deep * .28, 99))]; s.solid = (np.array((long / 2 - .10, deep / 2 - .10)), .05, high - .08); return s
def core(s, name='Hedge_core'):
    """The dark body inside a hedge: ten triangles."""
    (a, b), lo, hi = s.solid; V = [(x, y, z) for z in (lo, hi) for x, y in ((-a, -b), (a, -b), (a, b), (-a, b))]; me = bpy.data.meshes.new(name); me.from_pydata(V, [], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)]); m = bpy.data.materials.new(name); m.use_nodes = True; e = m.node_tree.nodes['Principled BSDF']; e.inputs['Base Color'].default_value = (*lin('#33451f'), 1); e.inputs['Roughness'].default_value = 1; e.inputs['Specular IOR Level'].default_value = 0; me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def vine(S, edge, out=(0, -1, 0), drop=1.4, seed=1, leaves='small', flowers=None, bloom=.4, dense=20, wood=None):
    """Hangs from the top of a wall: long and short strands, a heap along the edge, wall seen between them."""
    r = np.random.default_rng(seed); s = Plant(S, wood); E = np.array(edge, float); seg = np.linalg.norm(np.diff(E, axis=0), axis=1); L = seg.sum(); out = unit(out); at = lambda q: E[(i := min(len(seg) - 1, int(np.searchsorted(np.cumsum(seg), q))))] + (E[i + 1] - E[i]) * ((q - (np.cumsum(seg)[i] - seg[i])) / seg[i]); s.middle = E.mean(0) - out * .5 - (0, 0, drop * .4); s.reach = np.array((L / 2 + .3, .6, drop * .7 + .3)); ph = r.uniform(0, 6, 3)
    for q in np.arange(.05, L - .02, 1 / max(2.0, dense / 3.2)):
        o = at(q) + out * .05; far = drop * np.clip(.42 + .34 * math.sin(q * 1.9 + ph[0]) + .24 * math.sin(q * 4.3 + ph[1]) + r.normal(0, .12), .10, 1); P = [o + (0, 0, .05)]; [s.add(o + out * r.uniform(-.22, .10) + (0, 0, r.uniform(-.02, .14)), unit(out * r.uniform(.1, .8) + (r.normal(0, .5), 0, r.uniform(.1, .8))), (0, 0, 1) + out * .6 + r.normal(0, .2, 3), r.uniform(.34, .50), s.pick(leaves, r), np.ones(3) * r.uniform(.95, 1.2), 2) for _ in range(2)]
        for z in np.arange(.10, far, .17): P.append(o + (r.normal(0, .05), 0, -z) + out * (.03 + .05 * math.sin(z * 5 + q * 3))); end = z / far; s.add(P[-1] + (0, 0, .04), unit((r.normal(0, .55), 0, -1) + out * r.uniform(.15, .55)), out + (0, 0, .35) + r.normal(0, .25, 3), r.uniform(.30, .44) * (1 - .35 * end), s.pick(leaves, r), np.ones(3) * r.uniform(.85, 1.12), 1)
        len(P) > 2 and r.random() < .5 and s.tubes.append((np.array(P), np.linspace(.013, .006, len(P))))
    s.settle(seed, .5)
    if flowers: A = np.array(s.cards['at']); lit = np.asarray(s.cards['shade']) * .6 + .5 * (np.sin(A @ np.array((1.7, 0, 1.1)) + ph[2]) * .5 + .5) + r.normal(0, .08, len(A)); [s.cards['cell'].__setitem__(i, s.pick(flowers, r)) for i in np.nonzero(lit > np.quantile(lit, 1 - bloom))[0]]
    return s
def palm(S, high=7.0, fronds=34, long=2.9, seed=1, wood=None):
    """Upright young leaves in the middle, arching ones around them, a skirt of dry ones below."""
    r = np.random.default_rng(seed); s = Plant(S, wood); lean = r.normal(0, .05, 2); z = np.r_[-.15, 0, .15, .4, np.arange(.8, high, .45), high]; P = np.stack([lean[0] * z * z / high, lean[1] * z * z / high, z], 1); s.tubes = [(P, .19 + .06 * np.exp(-np.maximum(z, 0) / .5) + .03 * np.exp(-((z - high) / .5) ** 2))]; top = P[-1]; s.middle = top - (0, 0, .4); s.reach = np.array((long, long, long * .8))
    for i in range(fronds): q = i / fronds; a = i * 2.39996 + r.normal(0, .12); el = 1.42 - 1.75 * q ** .85 + r.normal(0, .06); d = np.array((math.cos(a), math.sin(a), 0)); l = long * (.72 + .28 * math.sin(math.pi * min(1, q + .25))) * r.uniform(.92, 1.05); t = np.linspace(0, 1, 9); e = el - (1.15 + .35 * q) * t ** 1.4; st = np.stack([np.cos(e), np.sin(e)], 1) * l / 8; C = np.vstack([[0, 0], np.cumsum(st[:-1], 0)]); W = top + d * (.10 + C[:, :1]) + np.array((0, 0, 1)) * (C[:, 1:] - .25 * q); dry = q > .86; s.strips.append((W, np.array((1.7, 1.12, .62)) * .62 if dry else np.array((1, 1, 1)) * r.uniform(.86, 1.12) * (1.10 - .38 * q), s.pick('palm', r), l * .34 * (.6 if dry else 1)))
    s.order = np.arange(0); s.cards['shade'] = []; return s
def tufts(S, points, size=.32, seed=1, kind='grass', lie=False, way=None):
    """Grass in crossed pairs, or (lie=True) fallen leaves on the ground."""
    r = np.random.default_rng(seed); s = Plant(S); A = np.asarray(points, float); s.middle = A.mean(0) - (0, 0, 40); s.reach = np.array((40., 40, 40))
    for p in A: a = r.uniform(0, 6.3); d = np.array((math.cos(a), math.sin(a), 0)); s.add(p + (0, 0, .006 if lie else -.02), unit(d + (0, 0, r.uniform(0, .25))) if lie else unit(d * .18 + (0, 0, 1)), unit((r.normal(0, .25), r.normal(0, .25), 1)) if lie else np.array((-d[1], d[0], .3)), size * r.uniform(.6, 1.25), s.pick(kind, r), np.ones(3) * r.uniform(.72, 1.15), 1 if lie else 2)
    s.cards['shade'] = np.ones(len(A)); s.order = r.permutation(len(A)); return s
