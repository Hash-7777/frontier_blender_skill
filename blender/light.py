# Made by Seif Hashish.
"""True light, for a film ray by ray, for a game once and for all.

  sun = hour(17.2, lat=30, day=200)          the sun and sky of that hour at that place: height, direction, color and strength follow from it, and the exposure of the lens with them
  F = bake_light(things, 'out/light/yard', size=1024, samples=96, sun=False)          every ray of the sky and every bounce, followed once and kept in one picture on a second net called 'light'
  wear(things, F)                            shows them with it here, as the game will: color x picture x F['times']
  into_corners(things)                       the same without any picture: kept in the corners of the net. Free, and good enough for small things and dense nets

sun=False leaves the sun to the game, which can move its shadows; the picture holds sky and bounce. sun=True keeps everything: the cheapest there is, for places where nothing moves."""
import json, math, os
import numpy as np
import bpy

def hour(h, lat=30.0, day=172, north=90.0, haze=.06, make=True, **q):
    """h: solar time, 17.5 is half past five. north: which way north lies in the scene, 90 is along +y. Gives the sun, or with make=False the numbers."""
    d = math.radians(23.44) * math.sin(2 * math.pi * (284 + day) / 365); p, t = math.radians(lat), math.radians(15 * (h - 12)); e = math.asin(math.sin(p) * math.sin(d) + math.cos(p) * math.cos(d) * math.cos(t)); az = math.atan2(-math.sin(t) * math.cos(d), math.sin(d) * math.cos(p) - math.cos(d) * math.cos(t) * math.sin(p)); up = math.degrees(e)          # az: from north toward east
    air = lambda u: 1 / (math.sin(math.radians(max(u, .1))) + .50572 * (max(u, .1) + 6.07995) ** -1.6364); wave = np.array((.61, .55, .465)); tau = .008735 * wave ** -4.08 + haze * wave ** -1.3; T = np.exp(-air(up) * tau); full = np.exp(-tau) @ (.2126, .7152, .0722); lum = float(T @ (.2126, .7152, .0722) / full)
    n = dict(up=round(max(up, -6), 2), turn=round((north - math.degrees(az)) % 360, 2), sun=round(6.4 * lum * min(1, max(0, (up + .8) / 1.6)), 3), warm=tuple(np.round(T / T.max(), 3).tolist()), strength=.145); ground = n['sun'] * math.sin(max(e, .02)) + 1.1 * min(1, .12 + max(0, up) / 30); n['exposure'] = round(-.30 + .48 * math.log2(4.6 / max(ground, .12)), 2)
    if not make: return n
    import daylight; ex = n.pop('exposure'); n.update(q); n['up'] = max(n['up'], 1.0); bpy.context.scene.view_settings.exposure = ex; return daylight.daylight(**n)

def _second_net(O, size, gap):
    bpy.ops.object.select_all(action='DESELECT'); keep = []
    for o in O:
        me = o.data; u = me.uv_layers.get('light') or me.uv_layers.new(name='light'); keep.append(next((q.name for q in me.uv_layers if q.active_render), None)); me.uv_layers.active = u; o.select_set(True)
    bpy.context.view_layer.objects.active = O[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0, area_weight=0, correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=gap / size); bpy.ops.object.mode_set(mode='OBJECT')
    for o, k in zip(O, keep): r = o.data.uv_layers.get(k) if k and k != 'light' else o.data.uv_layers[0]; r.active_render = True
def _ray(samples): s = bpy.context.scene; old = (s.render.engine, s.cycles.samples if hasattr(s, 'cycles') else 0); s.render.engine = 'CYCLES'; c = s.cycles; c.samples = samples; c.diffuse_bounces = 6; c.max_bounces = 8; c.sample_clamp_indirect = 8; c.use_adaptive_sampling = False; return old
def _calm(L, on, times=2):
    """Takes the grain out inside each piece: a mean of neighbors that are about as bright. Edges of shadow stay."""
    for _ in range(times):
        s, w = L * on[..., None], on.astype('f4')[..., None].copy(); y = L.mean(2)
        for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)): q, m = np.roll(L, (dy, dx), (0, 1)), np.roll(on, (dy, dx), (0, 1)); k = (np.exp(-((q.mean(2) - y) / (.10 * y + .01)) ** 2) * m * on)[..., None]; s = s + q * k; w = w + k
        L = np.where(on[..., None], s / np.maximum(w, 1e-6), L)
    return L
def bake_light(O, path, size=1024, samples=96, sun=False, gap=4):
    """O: things that do not move. They share one picture. A copy of a mesh stands elsewhere and is lit differently: give it its own mesh first (o.data = o.data.copy())."""
    from bl_kit import chip
    O = [o for o in O if o.type == 'MESH' and len(o.data.polygons)]; shared = [o.name for o in O if o.data.users > 1]
    if shared: raise SystemExit(f'{", ".join(shared[:4])}: these share a mesh. Each needs its own before light is kept in it')
    _second_net(O, size, gap); s = bpy.context.scene; old = _ray(samples); chip(); im = bpy.data.images.new('light', size, size, alpha=True, float_buffer=True); im.pixels.foreach_set(np.zeros(size * size * 4, 'f4')); im.colorspace_settings.name = 'Non-Color'; new = []
    for m in {m for o in O for m in o.data.materials if m}: m.use_nodes = True; x = m.node_tree.nodes.new('ShaderNodeTexImage'); x.image = im; m.node_tree.nodes.active = x; new.append((m, x))
    off = [o for o in s.objects if o.type == 'LIGHT' and o.data.type == 'SUN' and not o.hide_render] if False else []
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in O]; bpy.context.view_layer.objects.active = O[0]; b = s.render.bake; b.use_clear = False; b.margin = 0; b.use_selected_to_active = False; b.target = 'IMAGE_TEXTURES'
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=0, uv_layer='light', use_clear=False); L = _get(im)
    if not sun:          # what the sun itself does is drawn alone, without any bounce, and taken away again
        world, s.world = s.world, None; dim = [(o, o.hide_render) for o in s.objects if o.type == 'LIGHT' and o.data.type != 'SUN']; [setattr(o, 'hide_render', True) for o, _ in dim]; im.pixels.foreach_set(np.zeros(size * size * 4, 'f4')); s.cycles.samples = max(32, samples // 2); bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT'}, margin=0, uv_layer='light', use_clear=False); D = _get(im); L[..., :3] = np.maximum(0, L[..., :3] - D[..., :3]); s.world = world; [setattr(o, 'hide_render', h) for o, h in dim]
    [m.node_tree.nodes.remove(x) for m, x in new]; s.render.engine = old[0]; s.cycles.samples = old[1] or s.cycles.samples; on = L[..., 3] > .5; Q = _calm(L[..., :3], on); times = float(max(.05, np.percentile(Q[on], 99.7))); Q = Q / times
    for _ in range(gap): e = ~on; w = np.zeros(on.shape); a = np.zeros_like(Q); [(w.__iadd__(np.roll(on, d, (0, 1))), a.__iadd__(np.roll(Q * on[..., None], d, (0, 1)))) for d in ((0, 1), (1, 0), (0, -1), (-1, 0))]; g = e & (w > 0); Q[g] = a[g] / w[g][:, None]; on = on | g          # the light runs on over the rim, or small copies of the picture draw dark seams
    Q[~on] = Q[on].mean(0); os.makedirs(os.path.dirname(path) or '.', exist_ok=True); out = bpy.data.images.new('light kept', size, size, alpha=False); c = np.clip(Q, 0, 1); c = np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055); out.pixels.foreach_set(np.dstack([c, np.ones(on.shape)]).astype('f4').ravel()); out.filepath_raw = os.path.abspath(path + '_light.png'); out.file_format = 'PNG'; out.save(); bpy.data.images.remove(im); bpy.data.images.remove(out); F = dict(file=os.path.abspath(path + '_light.png'), net='light', times=round(times, 4), sun=sun, size=size, things=[o.name for o in O]); json.dump(F, open(path + '_light.json', 'w'), indent=1); return F
def _get(im): a = np.empty(im.size[0] * im.size[1] * 4, 'f4'); im.pixels.foreach_get(a); return a.reshape(im.size[1], im.size[0], 4)
def wear(O, F):
    """Puts the kept light on: it is added as color x light. Switch the sky off for these things (or the scene is lit twice)."""
    for m in {m for o in O for m in o.data.materials if m}:
        n, l = m.node_tree.nodes, m.node_tree.links; b = next(q for q in n if q.type == 'BSDF_PRINCIPLED'); u = n.new('ShaderNodeUVMap'); u.uv_map = 'light'; x = n.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(F['file'], check_existing=True); l.new(u.outputs[0], x.inputs[0]); k = n.new('ShaderNodeMix'); k.data_type = 'RGBA'; k.blend_type = 'MULTIPLY'; k.inputs[0].default_value = 1; c = b.inputs['Base Color']; l.new(c.links[0].from_socket, k.inputs[6]) if c.links else setattr(k.inputs[6], 'default_value', c.default_value[:]); l.new(x.outputs[0], k.inputs[7]); l.new(k.outputs[2], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = F['times']
    return O
def into_corners(O, samples=128, sun=True, name='light'):
    """Light kept in the colors of the corners. A wall of one square has four corners and cannot hold a shadow: cut it into steps of half a meter first, or use bake_light."""
    from bl_kit import chip
    s = bpy.context.scene; old = _ray(samples); chip(); bpy.ops.object.select_all(action='DESELECT')
    for o in O: a = o.data.color_attributes.get(name) or o.data.color_attributes.new(name, 'FLOAT_COLOR', 'POINT'); keep = o.data.color_attributes.render_color_index; o.data.color_attributes.active_color = a; o.select_set(True)
    bpy.context.view_layer.objects.active = O[0]; s.render.bake.target = 'VERTEX_COLORS'; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'} if sun else {'INDIRECT'}, target='VERTEX_COLORS'); s.render.bake.target = 'IMAGE_TEXTURES'; s.render.engine = old[0]; s.cycles.samples = old[1] or s.cycles.samples; return O
