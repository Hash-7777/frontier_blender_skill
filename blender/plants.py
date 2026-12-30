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
import leaves as L
def _turn(a, d): return np.array([math.cos(a) * d[0] - math.sin(a) * d[1], math.sin(a) * d[0] + math.cos(a) * d[1], d[2] if len(d) > 2 else 0.0])
SPRAY = dict(broad=(.150, 6, 6, 'broad'), small=(.100, 8, 7, 'small'), toothed=(.135, 7, 7, 'toothed'), lobed=(.165, 6, 5, 'lobed'))          # length of a leaf in a spray of 1, side twigs, leaves on each, which leaf
def spray(kind, seed, k=None, A=None):
    """One spray in a square of side 1, its stalk at the middle of the lower side: a flat branch end as a tree holds it, leaves left and right in one plane, each turned to the light. A: the picture of leaves. Gives a leaves.Pen."""
    p = L.Pen(A or L.atlas('cache/leaves'), seed); p.k = k; r = p.r; hue = lambda: (np.array((1, 1, 1)) * (1 - (q := r.random() * .5)) + np.array((1.35, 1.22, .75)) * q) * r.uniform(.82, 1.16)
    def put(at, a, l, what, lift=0.0, tint=None, shade=1.0, **q): way = np.array([math.sin(a), math.cos(a), lift]); roll = r.normal(0, .42); side = np.array([way[1], -way[0], 0]); p.leaf(at, way, np.array([0, 0, 1.0]) + side * roll + way * .25, l, what, hue() if tint is None else tint, shade, **q)
    if kind in SPRAY:
        l0, side, per, what = SPRAY[kind]; bend = r.uniform(-.14, .14); mid = lambda t: np.array([bend * math.sin(t * 2.4), -.5 + t * .84, .05 * math.sin(t * 3)]); p.twig([mid(t) for t in np.linspace(0, 1, 9)], .009); jobs = []
        for j in range(side):
            t = .20 + .74 * j / side; s = (-1) ** j; a = s * r.uniform(.62, .98); l = .40 * (1 - t * .48) * r.uniform(.85, 1.1); o = mid(t); d = np.array([math.sin(a), math.cos(a), r.uniform(-.10, .16)]); e = lambda q, o=o, d=d, l=l: o + d * l * q - np.array([0, 0, .10 * l * q * q]); p.twig([e(q) for q in (0, .35, .7, 1)], .005)
            jobs += [(e(q), a + (-1) ** m * r.uniform(.55, .95) * (1.15 - .5 * q), r.uniform(-.08, .08)) for m, q in enumerate(np.linspace(.22, .96, per))] + [(e(1), a + r.normal(0, .15), .03)]
        jobs += [(mid(t), (-1) ** m * r.uniform(.55, .95), r.uniform(-.04, .08)) for m, t in enumerate(np.linspace(.42, .97, per))] + [(mid(1), bend, .05)]
        for o, a, z in sorted(jobs, key=lambda q: q[2]): put(o + np.array([0, 0, z * .3]), a, l0 * r.uniform(.70, 1.12), what, r.uniform(-.25, .10), shade=.80 + .20 * np.clip((z + .08) / .16, 0, 1), hang=r.uniform(.15, .85), fold=r.uniform(.12, .42), wave=.035)
    elif kind in ('petal', 'blossom', 'rose', 'daisy'):
        green = dict(petal='small', blossom='toothed', rose='toothed', daisy='small')[kind]; p.twig([(0, -.5, -.05), (.03, -.2, -.02), (-.02, .2, 0)], .009); [put(np.array([r.uniform(-.28, .28), r.uniform(-.44, .12), -.10]), r.uniform(-1.3, 1.3), r.uniform(.12, .17), green, r.uniform(-.2, .1)) for _ in range(9)]
        n, size, reach = dict(petal=(17, .115, .40), blossom=(13, .100, .40), rose=(4, .19, .26), daisy=(6, .150, .33))[kind]; c0 = r.uniform(.95, 1.05, 3)
        for j in range(n): a, q = j * 2.39996 + .4, reach * math.sqrt((j + .5) / n); o = np.array([math.cos(a) * q, math.sin(a) * q * 1.02 - .02, .02 + .10 * r.random()]); way = unit((o[0] * 1.3 + r.normal(0, .3), o[1] * 1.3 + r.normal(0, .3), .9)); p.bloom(o, way, size * r.uniform(.85, 1.12), kind, float(np.clip(r.normal(.82, .2), .12, 1)), float(np.clip(r.normal(.12, .2), 0, .9)), c0 * r.uniform(.94, 1.06), r.uniform(.90, 1.0))
    elif kind == 'feather':
        bend = r.uniform(-.08, .08); mid = lambda t: np.array([bend * t * t, -.5 + t * .96, 0]); p.twig([mid(t) for t in np.linspace(0, 1, 8)], .006, True)
        for t in np.linspace(.10, .97, 11):
            for s in (-1, 1):
                a = s * (1.05 - .45 * t); l = .44 * math.sin(math.pi * (.16 + .74 * t)) ** .8 * r.uniform(.92, 1.05); o = mid(t); d = np.array([math.sin(a), math.cos(a), -.12]); e = lambda q: o + d * l * q + np.array([0, -.10 * l * q * q, 0]); p.twig([e(q) for q in (0, .35, .7, 1)], .003, True); c = hue()
                for q in np.linspace(.07, 1, 17):
                    for w in (-1, 1): put(e(q), a + w * 1.02, .062 * math.sin(math.pi * (.12 + .8 * q)) ** .5, 'small', r.uniform(-.2, .2), c * r.uniform(.9, 1.1), k=(3, 2), hang=.1, wide=.75, old=0)
    elif kind == 'palm':          # drawn 3.2 times longer than wide and squeezed into the square
        p.twig([(0, -.5, .02), (0, 0, .02), (0, .49, .02)], .011, True)
        for q in np.linspace(.015, .985, 46):
            for s in (-1, 1): b = s * (1.0 - .62 * q + r.normal(0, .035)); put((0, (q - .5) * 3.2, 0), b, .56 * (math.sin(math.pi * min(1, .10 + q * .86)) ** .55) * r.uniform(.93, 1.0), 'small', r.uniform(-.12, .12), hue() * (1.05, .95, .95), k=(7, 2), fold=.6, hang=.10, wide=.16, wave=0, old=0)
        for v in p.V[1:]: v[:, 1] /= 3.2
    elif kind == 'grass':
        for j in range(44): x = r.normal(0, .15); a = x * 1.4 + r.normal(0, .22); l = r.uniform(.35, .92) * (1 - abs(x) * .8); put((x * .6, -.5, r.uniform(-.1, .1)), a, l, 'small', r.uniform(-.1, .1), np.array((1.25, 1.10, .85)) * r.uniform(.7, 1.25) * ((1, 1, 1) if r.random() < .8 else (1.9, 1.35, 1.3)), k=(7, 2), hang=r.uniform(-.1, .6), wide=.055, wave=0, old=0); p.V[-1][:, 0] += np.sign(a) * (p.V[-1][:, 1] + .5) ** 2 * r.uniform(0, .22)
    elif kind == 'fallen': a = r.uniform(-.3, .3); put((-.42 * math.sin(a), -.44, 0), a, .90, r.choice(['broad', 'lobed']), 0, np.array((2.1, 1.15, .7)) * r.uniform(.8, 1.2), old=2, k=(12, 8), hang=.05); p.twig([(-.5 * math.sin(a), -.5, 0), (-.42 * math.sin(a), -.42, 0)], .010)
    X = np.concatenate(p.V); f = min(1, .49 / np.abs(X[:, 0]).max(), .99 / (X[:, 1].max() + .5))
    for v in p.V: v[:, 0] *= f; v[:, 1] = np.maximum(-.5, (v[:, 1] + .5) * f - .5)
    return p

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
    os.makedirs(folder, exist_ok=True); n = math.ceil(math.sqrt(len(kinds))); n = 2 ** math.ceil(math.log2(n)); s = bpy.data.scenes.new('sheet'); keep = bpy.context.window.scene; bpy.context.window.scene = s; m = bpy.data.materials.new('ink'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); out = t.nodes.new('ShaderNodeOutputMaterial'); e = t.nodes.new('ShaderNodeEmission'); at = t.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'ink'; A0 = L.atlas(os.path.join(folder, 'leaves')); tx = t.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(A0['files']['color'], check_existing=True); tx.image.alpha_mode = 'CHANNEL_PACKED'; mu = t.nodes.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.clamp_result = False; mu.inputs[0].default_value = 1; t.links.new(tx.outputs[0], mu.inputs[6]); t.links.new(at.outputs['Color'], mu.inputs[7]); t.links.new(mu.outputs[2], e.inputs[0]); see = t.nodes.new('ShaderNodeMixShader'); clr = t.nodes.new('ShaderNodeBsdfTransparent'); cut = t.nodes.new('ShaderNodeMath'); cut.operation = 'GREATER_THAN'; cut.inputs[1].default_value = .5; t.links.new(tx.outputs[1], cut.inputs[0]); t.links.new(cut.outputs[0], see.inputs[0]); t.links.new(clr.outputs[0], see.inputs[1]); t.links.new(e.outputs[0], see.inputs[2]); t.links.new(see.outputs[0], out.inputs[0]); m.surface_render_method = 'DITHERED'; geo = t.nodes.new('ShaderNodeNewGeometry'); big = size * 2 if size <= 2048 else size
    for i, kind in enumerate(kinds):
        V, F, U, C, _, _ = spray(kind, seed * 100 + i, None, A0).arrays(); me = bpy.data.meshes.new('s'); me.from_pydata((V * (.94, .94, .5)).tolist(), [], F.tolist()); me.shade_smooth(); me.uv_layers.new(name='net').data.foreach_set('uv', U[F.ravel()].astype('f4').ravel()); a = me.color_attributes.new('ink', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[C, np.ones(len(C))].astype('f4').ravel()); me.materials.append(m); o = bpy.data.objects.new('s', me); o.location = (i % n + .5, i // n + .5, 0); s.collection.objects.link(o)
    d = bpy.data.cameras.new('c'); d.type = 'ORTHO'; d.ortho_scale = n; c = bpy.data.objects.new('c', d); c.location = (n / 2, n / 2, 5); s.collection.objects.link(c); s.camera = c; q = s.render; q.engine = 'BLENDER_EEVEE'; q.resolution_x = q.resolution_y = big; q.film_transparent = True; q.image_settings.file_format = 'OPEN_EXR'; q.image_settings.color_mode = 'RGBA'; q.image_settings.color_depth = '16'; s.eevee.taa_render_samples = 16; s.view_settings.view_transform = 'Raw'; got = []
    for what in ('color', 'normal'):
        if what == 'normal': w = t.nodes.new('ShaderNodeVectorMath'); w.operation = 'MULTIPLY_ADD'; w.inputs[1].default_value = w.inputs[2].default_value = (.5, .5, .5); t.links.new(geo.outputs['Normal'], w.inputs[0]); t.links.new(w.outputs[0], e.inputs[0])
        q.filepath = os.path.abspath(f'{folder}/ink.exr'); bpy.ops.render.render(write_still=True, scene=s.name); im = bpy.data.images.load(q.filepath); a = np.empty(big * big * 4, 'f4'); im.pixels.foreach_get(a); a = a.reshape(big, big, 4); bpy.data.images.remove(im); os.remove(q.filepath); k = big // size; got.append(a.reshape(size, k, size, k, 4).mean((1, 3)) if k > 1 else a)
    bpy.context.window.scene = keep; bpy.data.scenes.remove(s); col, nor = got; A = np.clip(col[..., 3], 0, 1); C = _fill(col[..., :3], A) * 1.35; N = _fill(nor[..., :3], A) * 2 - 1; N[..., :2] *= np.sign(N[..., 2:] + 1e-6); N[..., 2] = np.abs(N[..., 2]) + .25; N = unit(N); srgb = np.where(C <= .0031308, C * 12.92, 1.055 * np.maximum(C, 1e-9) ** (1 / 2.4) - .055); B = []
    for i, kind in enumerate(kinds): x, y = i % n * size // n, i // n * size // n; a = A[y:y + size // n, x:x + size // n]; j, l = np.nonzero(a > .25); P = np.stack([l + .5, j + .5], 1) / (size // n) - .5; B.append(dict(kind=kind, seed=seed * 100 + i, x=i % n / n, y=i // n / n, s=1 / n, cut=_dop(P[:: max(1, len(P) // 20000)]).tolist(), full=round(float((a > .5).mean()), 3)))
    files = {}
    for tag, px, color in (('color', np.dstack([np.clip(srgb, 0, 1), np.clip(A * 1.1, 0, 1)]), True), ('normal', np.dstack([N * .5 + .5, np.ones_like(A)]), False)): im = bpy.data.images.new('plants ' + tag, size, size, alpha=color); im.colorspace_settings.name = 'sRGB' if color else 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED' if color else 'NONE'; im.pixels.foreach_set(px.astype('f4').ravel()); im.filepath_raw = files[tag] = os.path.abspath(f'{folder}/plants_{tag}.png'); im.file_format = 'PNG'; im.save()
    S = dict(files=files, cells=B, cover=cover(A), leaves=os.path.join(folder, 'leaves')); json.dump(S, open(f'{folder}/plants.json', 'w'), indent=1); print(f'plants: {len(kinds)} sprays on {size} x {size}; cards are {np.mean([_area(c["cut"]) for c in B]):.0%} of a square, leaves fill {np.mean([c["full"] / _area(c["cut"]) for c in B]):.0%} of the cards; far copies x {S["cover"]}'); return S
def _area(P): P = np.asarray(P); x, y = P.T; return abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2
def leaf_matter(S, name='plants', thin=.0):
    """The one material of all plants. thin: how much light comes through (.45 looks right). An exported file keeps 0: there the game's own shader does it."""
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']; m.use_backface_culling = False; m.surface_render_method = 'DITHERED'
    def pic(p, c): x = n.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(p, check_existing=True); x.image.colorspace_settings.name = 'sRGB' if c else 'Non-Color'; x.image.alpha_mode = 'CHANNEL_PACKED' if c else 'NONE'; return x
    t = pic(S['files']['color'], True); v = n.new('ShaderNodeVertexColor'); v.layer_name = 'Color'; k = n.new('ShaderNodeMix'); k.data_type = 'RGBA'; k.blend_type = 'MULTIPLY'; k.inputs[0].default_value = 1; l.new(t.outputs[0], k.inputs[6]); l.new(v.outputs[0], k.inputs[7]); l.new(k.outputs[2], b.inputs['Base Color']); g = n.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .5; l.new(t.outputs[1], g.inputs[0]); l.new(g.outputs[0], b.inputs['Alpha']); b.inputs['Roughness'].default_value = .62; b.inputs['Specular IOR Level'].default_value = .32; q = n.new('ShaderNodeNormalMap'); q.inputs[0].default_value = .7; l.new(pic(S['files']['normal'], False).outputs[0], q.inputs[1]); geo = n.new('ShaderNodeNewGeometry'); flip = n.new('ShaderNodeMath'); flip.operation = 'MULTIPLY_ADD'; flip.inputs[1].default_value = -2; flip.inputs[2].default_value = 1; l.new(geo.outputs['Backfacing'], flip.inputs[0]); up = n.new('ShaderNodeVectorMath'); up.operation = 'SCALE'; l.new(q.outputs[0], up.inputs[0]); l.new(flip.outputs[0], up.inputs['Scale']); l.new((up if thin else q).outputs[0], b.inputs['Normal'])          # the back of a card is lit like its front
    dot = n.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; l.new(geo.outputs['True Normal'], dot.inputs[0]); l.new(geo.outputs['Incoming'], dot.inputs[1]); side = n.new('ShaderNodeMath'); side.operation = 'ABSOLUTE'; l.new(dot.outputs['Value'], side.inputs[0]); ramp = n.new('ShaderNodeMapRange'); [setattr(ramp.inputs[i], 'default_value', q) for i, q in ((1, .06), (2, .30), (3, 1.01), (4, .5))]; l.new(side.outputs[0], ramp.inputs[0]); thin and l.new(ramp.outputs[0], g.inputs[1])          # seen from the side a card is a streak: there it fades
    if thin: z = n.new('ShaderNodeBsdfTranslucent'); w = L.shine_through(n, l, k.outputs[2], (1.65, 1.55, .58), thin * 1.7); l.new(w, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .16; l.new(w, z.inputs[0]); x = n.new('ShaderNodeAddShader'); y = n.new('ShaderNodeBsdfTransparent'); h = n.new('ShaderNodeMixShader'); l.new(b.outputs[0], x.inputs[0]); l.new(z.outputs[0], x.inputs[1]); l.new(g.outputs[0], h.inputs[0]); l.new(y.outputs[0], h.inputs[1]); l.new(x.outputs[0], h.inputs[2]); l.new(h.outputs[0], n['Material Output'].inputs[0]); b.inputs['Alpha'].default_value = 1; [l.remove(e) for e in list(b.inputs['Alpha'].links)]
    return m
def bark_matter(folder='', color='#8c7a66', name='bark'):
    """folder: where tiles.py put bark_color.png and its two sisters."""
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']; b.inputs['Roughness'].default_value = .92; b.inputs['Base Color'].default_value = (*lin(color), 1); p = os.path.join(folder, 'bark_color.png')
    if folder and os.path.exists(p): t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.abspath(p), check_existing=True); l.new(t.outputs[0], b.inputs['Base Color']); x = n.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(os.path.abspath(p.replace('color', 'normal')), check_existing=True); x.image.colorspace_settings.name = 'Non-Color'; q = n.new('ShaderNodeNormalMap'); l.new(x.outputs[0], q.inputs[1]); l.new(q.outputs[0], b.inputs['Normal'])
    return m

# ---------------------------------------------------------------- growing
def grow(high, wide, roots, seed=1, clear=.3, shape='ball', lam=.50, most=2600, years=40, lean=.05):
    """A tree is a fight for light. Every twig shades what is below it; every bud measures its light; the sum of it runs down to the foot, comes back as growth, and at each fork
    the better lit side gets more. Branches that earn less than they cost are dropped: so the trunk becomes clear and the crown gets its gaps. lam: .46 a shrub, .50 round, .54 a spire.
    Gives points and their parents."""
    r = np.random.default_rng(seed); h = max(high, wide) / 44; A_, B_, DEEP = .135, 1.75, 7; n = np.array((int(wide * 1.25 / h) + 9, int(wide * 1.25 / h) + 9, int(high * 1.12 / h) + 6)); o = np.array((-n[0] * h / 2, -n[1] * h / 2, -2 * h)); x, y, z = np.meshgrid(*((np.arange(k) + .5) * h + q for k, q in zip(n, o)), indexing='ij'); lo = high * clear; mid = (high + lo) / 2 if shape != 'umbrella' else high * .70; half = (high - lo) / 2 if shape != 'umbrella' else high * .30
    a = np.arctan2(y, x); lobe = 1 + .13 * np.sin(a * 3 + r.uniform(0, 6)) + .09 * np.sin(a * 5 + r.uniform(0, 6)) + .12 * np.sin(z / high * 9 + a * 2 + r.uniform(0, 6)); w = wide / 2 * lobe; u = (z - mid) / half; u = np.where(z < mid, u * .70, u); e = (np.hypot(x, y) / w) ** 2 + np.abs(u) ** (2 if shape != 'umbrella' else 3) if shape != 'spire' else (np.hypot(x, y) / (w * np.clip(1.08 - (z - lo) / (high - lo), .02, 1))) ** 2; WISH = np.where(z > high, 4, np.clip((e - .80) * 5, 0, 4)); foot = z < lo; WISH = np.where(foot & (np.hypot(x, y) > 1.7 * h + max(float(np.hypot(*np.asarray(q)[:2])) for R in roots for q in R)), np.maximum(WISH, 1.1), np.where(foot, 0, WISH)) if shape != 'fountain' else np.where(z < h, 2, np.where(z < mid, np.clip((np.hypot(x, y) / w - .95) * 5, 0, 4), WISH)); S = np.zeros(n)
    P, up, D, main, side, bud, live = [], [], [], [], [], [], []          # main, side: the node that goes on, the branch that leaves; bud: where a sleeping bud looks, or None
    cell = lambda q: tuple(np.clip(((q - o) / h).astype(int), 1, n - 2))
    def shade(q, k=1):
        i, j, l = cell(q)
        for d in range(DEEP): l >= d and S[max(0, i - d):i + d + 1, max(0, j - d):j + d + 1, l - d].__iadd__(k * A_ * B_ ** -d)
    def put(q, parent, d):
        P.append(q); up.append(parent); D.append(d); main.append(-1); side.append(-1); live.append(True); t = unit(np.cross(d, (.31, .12, .94) if abs(d[2]) < .9 else (1, .2, 0))); b = np.cross(d, t); g = len(P) * 2.39996 + r.normal(0, .35); e = math.radians(r.normal(56, 9)); bud.append(math.cos(e) * d + math.sin(e) * (math.cos(g) * t + math.sin(g) * b)); shade(q); return len(P) - 1
    base = []
    for R in roots:
        last = -1
        for q in R: k = put(np.asarray(q, float), last, np.array((0, 0, 1.0))); last >= 0 and main.__setitem__(last, k); base += [k] if last < 0 else []; bud[k] = None if P[k][2] < lo * .55 else bud[k]; last = k
    light = lambda q: max(0.0, 1 + A_ - S[cell(q)] - WISH[cell(q)])
    for year in range(years):
        m = len(P); Q = np.zeros(m); N = np.ones(m)
        for i in range(m - 1, -1, -1):
            if not live[i]: continue
            Q[i] = (Q[main[i]] if main[i] >= 0 else light(P[i])) + (Q[side[i]] if side[i] >= 0 else light(P[i]) * .9 if bud[i] is not None else 0); N[i] += (N[main[i]] if main[i] >= 0 else 0) + (N[side[i]] if side[i] >= 0 else 0)
        if year > 3:
            for i in range(m):
                k = side[i]
                if live[i] and k >= 0 and N[k] > 2 and Q[k] / N[k] < .10 + .10 * (P[k][2] < lo):          # it no longer pays for itself
                    todo = [k]
                    while todo: j = todo.pop(); live[j] = False; shade(P[j], -1); todo += [c for c in (main[j], side[j]) if c >= 0]
                    side[i] = -1; bud[i] = None
        if sum(live) > most: break
        V = np.zeros(m); V[base] = [min(2.4 * Q[b], 420) for b in base]; new = []
        for i in range(m):
            if not live[i] or V[i] <= 0: continue
            qm = Q[main[i]] if main[i] >= 0 else light(P[i]); ql = Q[side[i]] if side[i] >= 0 else light(P[i]) * .9 if bud[i] is not None else 0; t = lam * qm + (1 - lam) * ql
            if t <= 0: continue
            vm, vl = V[i] * lam * qm / t, V[i] * (1 - lam) * ql / t
            if main[i] >= 0: V[main[i]] = vm
            else: new.append((i, vm, D[i], True))
            if side[i] >= 0: V[side[i]] = vl
            elif bud[i] is not None: new.append((i, vl, bud[i], False))
        grew = 0
        for i, v, d, on in new:
            k = min(int(v), 3)
            if k < 1: continue
            l = h * float(np.clip(v / k, .8, 1.25)); at = i
            for step in range(k):
                c = cell(P[at]); T = S + 0 if 0 else None; g = np.array([(S[c[0] + (a == 0), c[1] + (a == 1), c[2] + (a == 2)] + WISH[c[0] + (a == 0), c[1] + (a == 1), c[2] + (a == 2)]) - (S[c[0] - (a == 0), c[1] - (a == 1), c[2] - (a == 2)] + WISH[c[0] - (a == 0), c[1] - (a == 1), c[2] - (a == 2)]) for a in range(3)]); d = unit(d + .34 * -g / max(.3, float(np.linalg.norm(g))) + (0, 0, lean) + r.normal(0, .10, 3)); q = P[at] + d * l
                if light(q) <= .02: break
                j = put(q, at, d); grew += 1
                if at == i and not on: side[at] = j; bud[at] = None
                else: main[at] = j
                at = j
        if not grew: break
    keep = [i for i in range(len(P)) if live[i]]; new = {q: i for i, q in enumerate(keep)}; return np.array([P[i] for i in keep]), np.array([new.get(up[i], -1) for i in keep])

class Plant:
    def __init__(s, S, wood=None): s.S = S; s.wood = wood; s.cap = 1e9; s.cards = dict(at=[], way=[], out=[], size=[], cell=[], tint=[], shade=[], n=[]); s.tubes = []; s.strips = []; s.solid = None; s.middle = np.zeros(3); s.reach = np.ones(3); s.matter = None; s.fit = {1: 1.0, 1.0: 1.0}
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
        c = s.cards; n = len(c['at']); near = min(1, s.cap / max(1, n)); I = s.order[:max(6, round(n * share * near))] if n else []; grow_ = s.fit.get(share, share ** -.40 * near ** -.34); V, F, U, C, N, W = [], [], [], [], [], []; b = 0; r = np.random.default_rng(5); top = max(1e-6, s.middle[2] + s.reach[2])
        for i in I:
            e = s.S['cells'][c['cell'][i]]; Q = np.array(e['cut']); m = c['n'][i] if share > .5 else max(1, c['n'][i] - 1); size = c['size'][i] * grow_ * (1 if share > .5 else math.sqrt(c['n'][i] / m)); y = c['way'][i]; o = unit(c['out'][i] - y * (c['out'][i] @ y)); x = np.cross(y, o); ball = unit((c['at'][i] - s.middle) / s.reach); lo = Q[:, 1] + .5
            for j in range(m):
                a = (j - (m - 1) / 2) * math.pi / max(m, 1) * .92; X = x * math.cos(a) + o * math.sin(a); O = np.cross(X, y); O = O if O @ (ball + (0, 0, .2)) >= 0 else -O; bow = -.32 * Q[:, 0] ** 2 - .16 * lo ** 2; P = c['at'][i] + (Q[:, :1] * X + lo[:, None] * y + bow[:, None] * O) * size; X, Q_ = (X, Q) if np.cross(X, y) @ O > 0 else (X, Q[::-1]); P = P if Q_ is Q else P[::-1]; V.append(P); k = len(P); F.append([(b, b + t, b + t + 1) for t in range(1, k - 1)]); U.append(np.stack([e['x'] + (Q_[:, 0] + .5) * e['s'], e['y'] + (Q_[:, 1] + .5) * e['s']], 1)); C.append(np.tile(c['tint'][i] * c['shade'][i], (k, 1)) * (.86 + .14 * (Q_[:, 1:] + .5))); N.append(unit(ball * .72 + O * .28 + unit(P - s.middle) * .25)); W.append(np.stack([np.full(k, np.clip(P[:, 2].mean() / top, 0, 1) ** 1.6), np.full(k, r.random()), Q_[:, 1] + .5], 1)); b += k
        for P, tint, cell, wide in s.strips:          # palm leaves: one strip along its rib, folded
            e = s.S['cells'][cell]; k = 7 if share > .5 else 4; P = P[np.linspace(0, len(P) - 1, k).round().astype(int)]; d = unit(np.gradient(P, axis=0)); x = unit(np.cross(d, (0, 0, 1))); up = np.cross(x, d); t = np.linspace(0, 1, k); G = [P + x * z * wide / 2 + up * (abs(z) * wide * .20) for z in (-1, 0, 1)]; V.append(np.stack(G, 1).reshape(-1, 3)); q = np.arange(k * 3).reshape(k, 3) + b; F.append([tuple(f) for a in (0, 1) for f in np.r_[np.stack([q[:-1, a], q[:-1, a + 1], q[1:, a + 1]], 1), np.stack([q[:-1, a], q[1:, a + 1], q[1:, a]], 1)]]); U.append(np.stack([e['x'] + np.tile((.03, .5, .97), k) * e['s'], e['y'] + np.repeat(.03 + t * .94, 3) * e['s']], 1)); C.append(np.repeat(np.asarray(tint)[None] * (.55 + .45 * np.clip(t * 2.5, 0, 1))[:, None], 3, 0)); N.append(unit(np.repeat(up, 3, 0) + unit(np.stack(G, 1).reshape(-1, 3) - s.middle) * .5)); W.append(np.stack([np.repeat(.4 + t * .6, 3), np.full(k * 3, r.random()), np.tile((1, 0, 1), k)], 1)); b += k * 3
        return (np.concatenate(V), [f for g in F for f in g], np.concatenate(U), np.concatenate(C), np.concatenate(N), np.concatenate(W)) if V else None
    def mesh(s, name='Plant', share=1.0, link=True):
        """One object. Colors: 'Color' multiplies the picture; 'wind' red how far it bends, green each spray's own moment, blue the flutter at its rim."""
        w = s._wood(.013 if share > .8 else .022 if share > .3 else .05, 1 if share > .8 else 2 if share > .3 else 3); f = s._leaves(share); me = bpy.data.meshes.new(name); V, F, U, C, N, W, M = [], [], [], [], [], [], []; b = 0
        for part, k in ((w, 0), (f, 1)):
            if part is None: continue
            V.append(part[0]); F += [tuple(int(i) + b for i in q) for q in part[1]]; U.append(part[2]); C.append(part[3]); W.append(part[-1]); M += [k] * len(part[1]); N.append(part[4] if k else np.zeros((len(part[0]), 3))); b += len(part[0])
        me.from_pydata(np.concatenate(V).tolist(), [], F); me.shade_smooth(); U, C, N, W = map(np.concatenate, (U, C, N, W)); l = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', l); me.uv_layers.new(name='net').data.foreach_set('uv', U[l].astype('f4').ravel()); me.color_attributes.new('Color', 'BYTE_COLOR', 'POINT').data.foreach_set('color', np.c_[np.clip(C / 1.3, 0, 1), np.ones(len(C))].astype('f4').ravel()); me.color_attributes.new('wind', 'BYTE_COLOR', 'POINT').data.foreach_set('color', np.c_[np.clip(W, 0, 1), np.ones(len(W))].astype('f4').ravel()); me.color_attributes.active_color_index = 0; me.color_attributes.render_color_index = 0
        [me.materials.append(x) for x in (s.wood or bark_matter(), s.matter or leaf_matter(s.S))]; s.wood, s.matter = me.materials[0], me.materials[1]; me.polygons.foreach_set('material_index', M); me.update(); A = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('normal', A); A = A.reshape(-1, 3); me.normals_split_custom_set_from_vertices(np.where(np.abs(N).sum(1, keepdims=True) > 0, N, A).tolist()); o = bpy.data.objects.new(name, me); link and bpy.context.scene.collection.objects.link(o); return o
    def real(s, name='Plant', k=(4, 2), link=True):
        """For films: every leaf is built, with its fold, its veins and light through it, and moves by itself. A tree is three to six hundred thousand faces; the wood is the same as in mesh()."""
        A = L.atlas(s.S['leaves']); w = s._wood(.006, 1); c = s.cards; V, F, C, W, M = [w[0]], [w[1]], [w[3] / 1.3], [w[4]], [np.zeros(len(w[1]), 'i4')]; U = [w[2]]; b = len(w[0]); r = np.random.default_rng(6); top = max(1e-6, s.middle[2] + s.reach[2]); got = {}
        for i in range(len(c['at'])):
            e = s.S['cells'][c['cell'][i]]; key = (e['kind'], int(r.integers(5))); X0, G, U0, C0, I, T = got[key] if key in got else got.setdefault(key, spray(e['kind'], 900 + 37 * key[1], k, A).arrays()); y = c['way'][i]; o = unit(c['out'][i] - y * (c['out'][i] @ y)); x = np.cross(y, o); lo = X0[:, 1] + .5
            for j in range(1 if e['kind'] in ('grass', 'palm') else 2):
                a = r.normal(0, .30) + j * r.uniform(.5, 1.2) * r.choice((-1, 1)); X = x * math.cos(a) + o * math.sin(a); O = np.cross(X, y); O, X_ = (O, X) if O @ (c['out'][i] + (0, 0, .3)) >= 0 else (-O, -X); P = c['at'][i] + (X0[:, :1] * X_ + lo[:, None] * y * (1 - .25 * j) + (X0[:, 2:] * 1.2 - .20 * X0[:, :1] ** 2 - .18 * lo[:, None] ** 2) * O) * c['size'][i]; own = r.random(int(I.max()) + 1); V.append(P); F.append(G + b); C.append(C0 * c['tint'][i] * (.35 + .65 * c['shade'][i]) * (.88 + .24 * own[I])[:, None]); U.append(U0); W.append(np.stack([np.clip(P[:, 2] / top, 0, 1) ** 1.6, (own[I] * .35 + r.random() * .65) % 1, T], 1)); M.append(np.ones(len(G), 'i4')); b += len(P)
        V, F, C, W, M, U = map(np.concatenate, (V, F, C, W, M, U)); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype('f4').ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.astype('i4').ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(len(F), dtype='i4') * 4); me.polygons.foreach_set('material_index', M); me.uv_layers.new(name='net').data.foreach_set('uv', U[F.ravel()].astype('f4').ravel())
        for tag, q in (('Color', C), ('wind', W)): me.color_attributes.new(tag, 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.c_[np.clip(q, 0, 4), np.ones(len(q))].astype('f4').ravel())
        me.color_attributes.active_color_index = 0; me.color_attributes.render_color_index = 0; [me.materials.append(x) for x in (s.wood or bark_matter(), L.matter(A))]; me.update(calc_edges=True); me.shade_smooth(); o = bpy.data.objects.new(name, me); link and bpy.context.scene.collection.objects.link(o); return o
    def price(s, share=1.0):
        """Triangles, and how often the chip paints the same dot: all card area as seen from the side, over the outline of the plant."""
        f = s._leaves(share); w = s._wood(.013 if share > .8 else .022 if share > .3 else .05, 1 if share > .8 else 2 if share > .3 else 3); V = f[0]; T = np.array(f[1]); n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]) / 2; L = []
        for a in (0, 1.05, 2.1): d = np.array((math.cos(a), math.sin(a), .12)); d = unit(d); x = unit(np.cross(d, (0, 0, 1))); z = np.cross(x, d); q = np.stack([V @ x, V @ z], 1); g = np.ptp(q, axis=0).max() / 48; k = ((q[T].mean(1) - q.min(0)) / g).astype(int); L.append(np.abs(n @ d).sum() / (len(np.unique(k[:, 0] * 1000 + k[:, 1])) * g * g))
        return dict(triangles=int(len(T) + (len(w[1]) * 2 if w else 0)), cards=int(min(s.cap, len(s.cards['at'])) * share), layers=round(float(np.mean(L)), 1), materials=2)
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
def tree(S, kind='broad', high=7.0, wide=6.0, stems=1, seed=1, most=2600, clear=.32, shape='ball', thick=None, wood=None, spray_=None, fan=2, tint=((1, 1, 1), (1.18, 1.14, .82)), cards=300):
    """clear: the share of its height that stays free of leaves. fan: cards at each twig, so that one of them always shows its face. cards: how many places with leaves mesh() keeps for a game; real() builds them all."""
    r = np.random.default_rng(seed); s = Plant(S, wood); s.cap = cards; reach = np.array((wide / 2, wide / 2, high * (1 - clear) / 2 * (1.0 if shape != 'umbrella' else 1.3))); s.middle = np.array((0, 0, high - reach[2] if shape != 'umbrella' else high * (clear + .12))); s.reach = reach; roots = []; fork = high * (.86 if shape == 'spire' else clear * r.uniform(.62, .85))
    for i in range(stems): a = i * 2 * math.pi / max(1, stems) + r.uniform(0, 1); o = np.array((math.cos(a), math.sin(a), 0)) * (.09 * high / 7 if stems > 1 else 0); lean = np.array((math.cos(a), math.sin(a), 0)) * (.20 if stems > 1 else .04); z = np.r_[-.18, 0, .10, .26, np.arange(.55, fork, .30)]; roots.append([o + lean * max(0, q) * (1 + q * .12) + (r.normal(0, .02, 3) * (q > .3)) + np.array((0, 0, q)) for q in z])
    P, up = grow(high * .97, wide * .94, roots, seed, clear, shape, dict(fountain=.46, spire=.54).get(shape, .50), most); s.tubes, Q, R, kids = _tubes(P, up, thick or (.022 * high + .02) * (.72 if stems > 1 else 1)); size = spray_ or {'broad': .82, 'small': .64, 'feather': .70, 'petal': .55, 'toothed': .74, 'lobed': .80, 'blossom': .46, 'rose': .5, 'daisy': .5}.get(kind, .7) * (max(high, wide) / 7) ** .6; low = s.middle[2] - reach[2] * .2
    ends = [i for i in range(len(P)) if not kids[i]] + [i for i in range(len(P)) if kids[i] and up[i] >= 0 and R[i] < R.max() * .16 and r.random() < .55 and Q[i][2] > high * clear]
    for i in ends: d = unit(Q[i] - Q[up[i]]); out = unit((Q[i] - s.middle) / reach); way = unit(d * .70 + out * .38 + r.normal(0, .24, 3) - np.array((0, 0, .16))); young = np.clip(np.linalg.norm((Q[i] - s.middle) / reach) * 1.2 - .35 + r.normal(0, .18), 0, 1); s.add(Q[i] - way * size * .22, way, unit(out * .7 + (0, 0, .8) + r.normal(0, .25, 3)), size * r.uniform(.82, 1.16), s.pick(kind, r), (np.array(tint[0]) * (1 - young) + np.array(tint[1]) * young) * r.uniform(.90, 1.08), fan)
    return s.settle(seed, spare=.20)
def bush(S, high=2.2, wide=2.8, seed=1, leaves='small', flowers=None, bloom=.55, stems=6, most=1500, cards=230, wood=None, tints=((1, 1, 1), (.92, .84, 1.06))):
    """Down to the ground, on stems that are seen. Flowers open where the light is: outside and above."""
    r = np.random.default_rng(seed); s = tree(S, leaves, high, wide, stems, seed, most, .10, 'fountain', .007 * high + .010, wood, .40 * (high / 2.2) ** .5, 2); c = s.cards; s.cap = cards; s.middle[2] = high * .30; sh = np.asarray(c['shade'])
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
    for p in A: a = r.uniform(0, 6.3); d = np.array((math.cos(a), math.sin(a), 0)); s.add(p + (0, 0, .006 if lie else -.02), unit(d + (0, 0, r.uniform(0, .25))) if lie else unit(d * .18 + (0, 0, 1)), unit((r.normal(0, .25), r.normal(0, .25), 1)) if lie else np.array((-d[1], d[0], .3)), size * r.uniform(.6, 1.25), s.pick(kind, r), np.ones(3) * r.uniform(.92, 1.3), 1 if lie else 2)
    s.cards['shade'] = np.ones(len(A)); s.order = r.permutation(len(A)); return s
