#!/usr/bin/env python3
# Made by Seif Hashish.
"""One folder in, one asset out that a game can use tonight, with a report that says what it costs.

  python3 scripts/game_asset.py new lantern            a folder that already works: asset.json and build.py, an old lantern to replace
  cd lantern && python3 <skill>/scripts/game_asset.py make          everything: light model, net, maps, LODs, colliders, files, report, picture
  python3 <skill>/scripts/game_asset.py make quick                  small maps, no picture: to see whether the numbers are right
  python3 <skill>/scripts/game_asset.py look                        only a picture of the full model, in seconds
  python3 <skill>/scripts/game_asset.py check thing.glb [kind]      any .glb .fbx .obj or .blend: what it costs and what is wrong with it

asset.json: name; kind (small prop hero module weapon vehicle character crowd plant rock: sets the budget); tris, texture (longest side)
if you want others than the budget's; lods [.5, .25, .1]; collider box, capsule, hull or pieces, pieces 4; made_of steel wood glass stone ... and fill (how much of it is material): its weight; stand foot, corner or center;
grid (meters, for a module of a kit); targets, any of y-up, web, y-up-left, cm-z-up; screen: height, view (degrees), for the LOD distances.

build.py: high() returns the full model as a list of objects, at true size, in meters. low(), if you write it, returns the light one built from
the same numbers with fewer sides: always better than one worked out by lighter(). Clear parts (glass, water) carry o['clear'] = True:
they are not baked and keep a material of their own.

Writes out/<name>-<target>.glb or .fbx, out/maps, out/report.json, out/sheet.png. Exit code 1 when a fault is left."""
import glob, json, os, re, shutil, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); SKILL = os.path.dirname(HERE); KIT = os.path.join(SKILL, 'blender'); sys.path[:0] = [HERE, KIT]


def outside(a):
    if a[:1] == ['new'] and len(a) == 2:
        if not re.fullmatch(r'[\w-]+', a[1]): sys.exit('name it with letters, digits and dashes')
        if os.path.exists(a[1]): sys.exit(f'{a[1]} is there already')
        shutil.copytree(os.path.join(SKILL, 'template', 'asset'), a[1], ignore=shutil.ignore_patterns('__pycache__', 'out')); p = os.path.join(a[1], 'asset.json'); s = open(p, encoding='utf-8').read().replace('{{NAME}}', a[1]); open(p, 'w', encoding='utf-8').write(s)
        print(f'{a[1]} is ready.\n  cd {a[1]} && python3 "{os.path.abspath(__file__)}" make\nThen replace build.py piece by piece. Budgets and reasons: {SKILL}/guides/game/'); return 0
    if a[:1] not in (['make'], ['check'], ['look']) or (a[0] == 'check' and len(a) < 2): sys.exit(__doc__)
    if a[0] != 'check' and not os.path.exists('asset.json'): sys.exit('no asset.json here: start with "new"')
    from plan_render import find_blender
    b = find_blender() or sys.exit('Blender was not found: see scripts/doctor.py'); cmd = [b, '-b', '--factory-startup', '--python-exit-code', '3', '--python', os.path.abspath(__file__), '--', *a]; p = subprocess.Popen(cmd if os.name == 'nt' else ['nice', '-n', '10'] + cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace', env=dict(os.environ, KIT=KIT, FILM=os.getcwd(), RES='900x900')); told = False
    for l in p.stdout:
        if l.startswith('@'): print(l[1:], end='', flush=True)
        elif told or 'Traceback' in l or re.match(r'\w*Error', l): told = True; print(l, end='')
    p.wait(); r = 'out/report.json'
    if a[0] == 'make' and 'quick' not in a and p.returncode in (0, 1) and os.path.exists(r): page(json.load(open(r)))
    return p.returncode


def page(r):
    """One picture that proves it: the full model beside the light one, its net of triangles, the far copies, what it is bumped by, its maps."""
    from PIL import Image, ImageDraw, ImageFont
    S, G = 520, 14; I = lambda p, w=S: Image.open(p).convert('RGB').resize((w, w), Image.LANCZOS); font = lambda z: ImageFont.load_default(z)
    o = Image.new('RGB', (4 * S + 5 * G, 2 * S + 4 * G + 150), (17, 18, 20)); d = ImageDraw.Draw(o); m = r['main']; d.text((G + 4, 22), r['name'], font=font(44), fill=(240, 240, 238)); d.text((G + 4, 82), f"{r['full_triangles']:,} triangles in the full model.  {m['triangles']:,} in the game.  {m['chip_vertices']:,} vertices on the chip.  {m['materials']} material{'s' * (m['materials'] > 1)}.  {r['texture']} x {r['texture']} maps, {r['texture_mb']} MB on the chip.", font=font(24), fill=(170, 172, 176))
    top = [('full', 'The full model'), ('game', 'In the game'), ('wire', f"{m['triangles']:,} triangles"), ('collider', f"{r['colliders']} collider{'s' * (r['colliders'] > 1)}")]
    for i, (n, t) in enumerate(top): x = G + i * (S + G); o.paste(I(f'out/look/{n}.png'), (x, 134)); d.text((x + 16, 134 + S - 40), t, font=font(23), fill=(235, 235, 232))
    y = 134 + S + G; L = r['lods']; w = S
    if L:
        o.paste(I('out/look/lods.png').resize((2 * S + G, 2 * S + G)).crop((0, S // 2, 2 * S + G, S // 2 + S)), (G, y)); step = (2 * S + G) / (len(L) + 1); [d.text((G + 16 + i * step, y + S - 62), t, font=font(21), fill=(235, 235, 232), spacing=6) for i, t in enumerate([f"near\n{m['triangles']:,}"] + [f"from {l['from']:.1f} m\n{l['triangles']:,}" for l in L])]
    q = (S - G) // 2; M = [p for p in (f"out/maps/{r['mesh']}_{k}.png" for k in ('color', 'normal', 'orm', 'glow')) if os.path.exists(p)]; x0 = G + 2 * (S + G) if L else G
    for i, p in enumerate(M[:4]): x = x0 + (i % 2) * (q + G); yy = y + (i // 2) * (q + G); o.paste(I(p, q), (x, yy)); d.text((x + 10, yy + q - 28), {'color': 'color', 'normal': 'normal', 'orm': 'shade, shine, metal', 'glow': 'glow'}[p.rsplit('_', 1)[1][:-4]], font=font(17), fill=(240, 240, 238), stroke_width=2, stroke_fill=(20, 20, 20))
    x = G + 3 * (S + G); d.rounded_rectangle((x, y, x + S, y + S), 6, fill=(26, 28, 31)); lines = [('Size', ' x '.join(f'{v:.2f}' for v in m['size']) + ' m'), ('Texture', f"{m.get('texels_per_meter', 0)} dots a meter"), ('Net used', f"{m.get('net_used', 0):.0%}"), ('Closest to the full one', f"{r['off_mm']} mm")] + [(f"File for {t}", f'{v} MB') for t, v in r['files'].items()] + [('Weight', f"{r['body']['kg']:g} kg"), ('Tips at', f"{r['body']['tips_at']:.0f} degrees" if r['body']['tips_at'] > 0 else 'does not stand'), ('Read back', r['read_back']), ('Faults', str(len(r['faults'])) if r['faults'] else 'none')]
    for i, (a, b) in enumerate(lines): d.text((x + 24, y + 26 + i * 46), a, font=font(20), fill=(140, 143, 148)); d.text((x + S - 24, y + 26 + i * 46), b, font=font(20), fill=(236, 236, 232), anchor='ra')
    o.save('out/sheet.png'); print('out/sheet.png')


# ================================================================ inside Blender
def tell(*a): print('@' + ' '.join(map(str, a)), flush=True)
def inside(a):
    import bpy, math, numpy as np
    from mathutils import Vector
    import builtins; old = builtins.print; import game as g; g.print = lambda *q, **k: old('@' + ' '.join(map(str, q)), flush=True)
    if a[0] == 'check': return look_over(g, bpy, a[1], a[2] if len(a) > 2 else 'prop')
    from bl_kit import start, area, sky, probe, mat
    c = json.load(open('asset.json', encoding='utf-8')); kind = c.get('kind', 'prop'); most, tex, mats = g.BUDGET[kind]; tris, size = c.get('tris', most), c.get('texture', tex); quick = 'quick' in a; size = 256 if quick else size; name = 'SM_' + re.sub(r'\W+', '_', c['name']); scr = c.get('screen', {}); H_, view = scr.get('height', 1080), scr.get('view', 60); t0 = time.time()
    start('asset', 1); sys.path.insert(0, os.getcwd()); import build
    high = build.high(); bpy.context.view_layer.update(); solid_ = [o for o in high if not o.get('clear')]; clear = [o for o in high if o.get('clear')]; full = sum(len(g.arrays(q)[2]) for q in [g.solid(o, 'count') for o in high]); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('count')]; tell(f'{c["name"]}: the full model has {full:,} triangles in {len(high)} parts')
    os.makedirs('out/look', exist_ok=True)
    if a[0] == 'look': studio(g, bpy, high); shot(bpy, high, 'full'); tell('out/look/full.png'); return 0
    if hasattr(build, 'low'):
        parts = build.low(); bpy.context.view_layer.update(); lowclear = [o for o in parts if o.get('clear')]; low = g.weld(g.join([o for o in parts if not o.get('clear')], name)); g.outward(low); gone = g.drop_hidden(low); m = low.modifiers.new('t', 'TRIANGULATE'); g._only(low); bpy.ops.object.modifier_apply(modifier='t'); n = len(low.data.polygons); n > tris and g.lighter(low, tris); g.smooth(low); tell(f'light model: {len(low.data.polygons):,} triangles, {gone} hidden faces left out'); [bpy.data.objects.remove(o) for o in parts if o not in lowclear]
    else: low = g.low_from(solid_, name, tris); lowclear = [g.solid(o) for o in clear]
    off = g.distance(low, (F := g.join(solid_, 'measure'))); bpy.data.objects.remove(F); use, _ = g.unfold(low, size); tell(f'net: {use:.0%} of the texture used'); tg = c.get('targets', ['y-up']); maps = g.bake(solid_, low, 'out/maps', size, samples=8 if quick else 48); g.dress(low, maps, 'M_' + name[3:])
    if lowclear:          # clear parts join with a material of their own
        gl = lowclear[0].data.materials[0]; C = g.join(lowclear, 'clear'); [bpy.data.objects.remove(o) for o in lowclear]; g.unfold(C, size); C.data.materials.clear(); m = bpy.data.materials.new('M_clear'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; src = next((n for n in gl.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None); b.inputs['Base Color'].default_value = src.inputs['Base Color'].default_value if src else (1, 1, 1, 1); b.inputs['Roughness'].default_value = .06; b.inputs['Alpha'].default_value = c.get('clear', .13); m.surface_render_method = 'BLENDED'; C.data.materials.append(m)
        for q in bpy.context.selected_objects: q.select_set(False)
        C.select_set(True); low.select_set(True); bpy.context.view_layer.objects.active = low; bpy.ops.object.join(); low = bpy.context.view_layer.objects.active; m = low.modifiers.new('t', 'TRIANGULATE'); g._only(low); bpy.ops.object.modifier_apply(modifier='t'); mats += 1
    p = g.stand(low, c.get('stand', 'foot')); [setattr(o, 'location', o.location - p) for o in high if not o.parent]; low.name = low.data.name = name; bpy.context.view_layer.update()
    L = g.lods(low, tuple(c.get('lods', (.5, .25, .1))), H_, view); files = {}; back = 'not tried'; cols = {}
    for t in tg:
        if 'cm-z-up' in t and t != tg[0] and g.TARGET[t]['green'] != 'POS_Y': tell('  this target reads the green of the normal map the other way round: maps turned for it')
        C = g.colliders(low, c.get('collider', 'hull'), c.get('pieces', 4), t); swap = green(g, bpy, low, L) if g.TARGET[t]['green'] == 'NEG_Y' else None; files[t] = g.export([low, *L, *C], 'out/' + re.sub(r'\W+', '-', c['name']) + '-' + t, t); swap and swap(); cols[t] = len(C); keep = C if t == tg[-1] else [bpy.data.objects.remove(o) for o in C] and None
    phys = g.body(keep, c.get('made_of', 'wood'), c.get('fill', 1.0)); tell(f"  weighs {phys['kg']} kg, tips at {phys['tips_at']} degrees, needs the swept test above {phys['swept_above']} m a second"); bad, note = g.check(low, kind, size, (tris, size, mats)); phys['tips_at'] < 8 and note.append(f"it falls over at {phys['tips_at']} degrees: a broad foot or a lower balance point" if phys['tips_at'] > 0 else 'it does not stand by itself: fine for a stone half in the ground, else give it a foot'); off > .04 * max(f_ for f_ in low.dimensions) and bad.append(f'the light model stands {off * 1000:.0f} mm away from the full one: something is missing'); len(low.data.polygons) < .4 * tris and note.append(f'only {len(low.data.polygons)} of {tris} triangles used: rounder where it stands against the light?'); phys['small'] and note.append('smaller than 10 cm: many physics engines tremble with things this small, make its collider a little larger'); c.get('grid') and bad.extend(g.snap(low, c['grid'])); f = g.facts(low, size); f['triangles'] > tris * .98 or None
    r = dict(name=c['name'], mesh=name, kind=kind, full_triangles=full, main=f, texture=size, texture_mb=round(size * size * (4 if 'glow' in maps else 3) * 4 / 3 / 1e6, 1), off_mm=round(off * 1000, 2), lods=[{'triangles': len(l.data.polygons), 'from': l['from'], 'share': l['share'], 'error_mm': l['error_mm']} for l in L], colliders=len(keep), files={t: round(os.path.getsize(p) / 1e6, 2) for t, p in files.items()}, body=phys, faults=bad, notes=note)
    if not quick:
        studio(g, bpy, [low]); shot(bpy, high, 'full'); shot(bpy, [low], 'game'); w = wires(bpy, low); shot(bpy, w, 'wire'); [bpy.data.objects.remove(o) for o in w]; ghost = mat('ghost', '#e08a3a', .6); [o.data.materials.append(ghost) for o in keep]; w = [q for o in keep for q in wires(bpy, o, '#e08a3a', '#2a2018')]; shot(bpy, w, 'collider'); [bpy.data.objects.remove(o) for o in w]
        if L: row = [low, *L]; wd = max(low.dimensions.x, low.dimensions.y) * 1.25; W = [q for i, o in enumerate(row) for q in wires(bpy, o, at=((i - (len(row) - 1) / 2) * wd, 0, 0))]; shot(bpy, W, 'lods', front=True); [bpy.data.objects.remove(o) for o in W]
    size0 = sorted(round(x, 3) for x in low.dimensions); n0 = len(low.data.polygons); r['read_back'] = back = reread(g, bpy, next(iter(files.values())), name, size0, n0); json.dump(r, open('out/report.json', 'w'), indent=1)
    [tell('  WRONG  ' + b) for b in bad]; [tell('  look   ' + n) for n in note]; tell(f'read back from the file: {back}. {time.time() - t0:.0f} s. out/report.json'); return 1 if bad or back != 'the same' else 0

def green(g, bpy, low, L):
    """Turns the green of the normal map over for engines that read it so, and gives back what turns it again."""
    import numpy as np
    for n in low.data.materials[0].node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image.name.split('.')[0].endswith('_normal'):
            im = n.image; a = g._pixels(im); a[..., 1] = 1 - a[..., 1]; p = bpy.path.abspath(im.filepath).replace('_normal.png', '_normal_down.png'); new = g._save(os.path.basename(p)[:-4], a[..., :3], p, False); n.image = bpy.data.images.load(p); n.image.colorspace_settings.name = 'Non-Color'; return lambda n=n, im=im: setattr(n, 'image', im)
def reread(g, bpy, p, name, size, n):
    bpy.ops.wm.read_factory_settings(use_empty=True); (bpy.ops.import_scene.gltf if p.endswith('glb') else bpy.ops.import_scene.fbx)(filepath=os.path.abspath(p)); bpy.context.view_layer.update(); o = next((o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(name) and not re.search(r'_LOD[1-9]|collider|UCX', o.name)), None)
    if not o: return 'the mesh was not found'
    c = g.solid(o, 'again'); s = sorted(round(x, 3) for x in c.dimensions); return 'the same' if all(abs(a - b) < .002 + .002 * b for a, b in zip(s, size)) and len(g.arrays(c)[2]) == n else f'{len(g.arrays(c)[2])} triangles, {s}'
def studio(g, bpy, objs):
    from bl_kit import sky, area, box, mat, probe
    from mathutils import Vector
    import numpy as np
    P = np.array([o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]); r = float(np.linalg.norm(np.ptp(P, axis=0))) / 2; sky(hdri='studio', strength=.75); s = bpy.context.scene; f = box('floor of the studio', (r * 60, r * 60, .001), (0, 0, float(P[:, 2].min()) - .0006), mat('studio floor', '#24262a', .5)); c = Vector((0, 0, r * .9)); area((-2.2 * r, -2.4 * r, 3.4 * r), c, 1.1 * r, 330 * r * r, (1, .92, .82)); area((2.8 * r, 1.6 * r, 2.2 * r), c, .8 * r, 260 * r * r, (.70, .83, 1)); probe((0, 0, r), r * 5); s['studio'] = r; return r
def shot(bpy, objs, name, front=False):
    from mathutils import Vector
    import numpy as np, math
    s = bpy.context.scene; bpy.context.view_layer.update(); keep = {o: o.hide_render for o in bpy.data.objects}; want = set(objs) | {q for o in objs for q in o.children_recursive}
    for o in bpy.data.objects:
        if o.type in ('MESH', 'CURVE', 'FONT') and o.name != 'floor of the studio': o.hide_render = o not in want
    P = np.array([o.matrix_world @ Vector(c) for o in want if o.type != 'EMPTY' for c in o.bound_box]); lo, hi = P.min(0), P.max(0); c = Vector((lo + hi) / 2); r = float(np.linalg.norm(hi - lo)) / 2; A = [(q, q.location.copy(), q.data.energy, q.data.size) for q in bpy.data.objects if q.type == 'LIGHT']; k = r / s['studio'] if front else 1; [(setattr(q, 'location', l * k), setattr(q.data, 'energy', e * k * k), setattr(q.data, 'size', z * k)) for q, l, e, z in A]; d = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', d); s.collection.objects.link(o); d.lens = 70; d.clip_start = r * .02; d.clip_end = r * 90; v = Vector((0, -1, .16) if front else (.62, -1, .42)).normalized(); k = max(hi[0] - lo[0], hi[2] - lo[2]) / 2 * 1.18 if front else r * 1.02; o.location = c + v * k / math.tan(math.atan(18 / 70)); o.rotation_euler = (c - o.location).to_track_quat('-Z', 'Y').to_euler(); s.camera = o; s.eevee.taa_render_samples = 24; s.render.use_motion_blur = False; s.render.filepath = os.path.abspath(f'out/look/{name}.png'); bpy.ops.render.render(write_still=True); bpy.data.objects.remove(o); [(setattr(q, 'location', l), setattr(q.data, 'energy', e), setattr(q.data, 'size', z)) for q, l, e, z in A]
    for o, h in keep.items(): o.hide_render = h
def wires(bpy, o, clay='#8f9296', line='#101114', at=(0, 0, 0)):
    from bl_kit import mat
    from mathutils import Matrix
    out = []
    for kind, col in (('clay', clay), ('line', line)):
        c = bpy.data.objects.new(kind, o.data.copy()); bpy.context.scene.collection.objects.link(c); c.data.transform(Matrix.Translation(at)); c.data.materials.clear(); m = bpy.data.materials.get(f'{kind}{col}') or mat(f'{kind}{col}', col, .75); c.data.materials.append(m); [setattr(p, 'material_index', 0) for p in c.data.polygons]; [setattr(p, 'use_smooth', False) for p in c.data.polygons]
        if kind == 'line': w = c.modifiers.new('w', 'WIREFRAME'); w.thickness = max(o.dimensions) * .0028; w.use_even_offset = False
        out.append(c)
    return out
def look_over(g, bpy, p, kind):
    e = os.path.splitext(p)[1].lower(); bpy.ops.wm.read_factory_settings(use_empty=True)
    if e == '.blend': bpy.ops.wm.open_mainfile(filepath=os.path.abspath(p))
    elif e in ('.glb', '.gltf'): bpy.ops.import_scene.gltf(filepath=os.path.abspath(p))
    elif e == '.fbx': bpy.ops.import_scene.fbx(filepath=os.path.abspath(p))
    elif e == '.obj': bpy.ops.wm.obj_import(filepath=os.path.abspath(p))
    else: tell('a .glb, .gltf, .fbx, .obj or .blend, please'); return 1
    bpy.context.view_layer.update(); O = [o for o in bpy.data.objects if o.type == 'MESH' and not re.match(r'UCX_|UBX_|USP_|UCP_', o.name) and '_collider' not in o.name and not re.search(r'_LOD[1-9]', o.name)]; bad = 0; total = 0; tell(f'{os.path.basename(p)}: {len(O)} mesh{"es" * (len(O) != 1)} to look at, held against the budget of a {kind}')
    for o in O:          # this kind of file always splits its points at every border: joined again before they are judged
        c = g.solid(o, 'x'); s = o.matrix_world.to_scale(); chip = g.chip_vertices(c); e in ('.glb', '.gltf') and g.weld(c); f = g.facts(c); f['chip_vertices'] = chip; T, P, M = g.BUDGET[kind]; b, n = g.check(c, kind, budget=(T, P, M + any(m and m.surface_render_method == 'BLENDED' for m in c.data.materials))); (max(s) - min(s) > 1e-3 or min(s) < 0) and b.append(f'uneven or mirrored scale {tuple(round(x, 3) for x in s)}'); total += f['triangles']; bad += len(b); tell(f"\n{o.name}: {f['triangles']:,} triangles, {f['chip_vertices']:,} vertices on the chip, {f['materials']} materials, {' x '.join(f'{x:.2f}' for x in f['size'])} m" + (f", {f['texels_per_meter']} dots a meter at 1024" if 'texels_per_meter' in f else '')); [tell('  WRONG  ' + x) for x in b]; [tell('  look   ' + x) for x in n]; b or n or tell('  fine'); bpy.data.objects.remove(c)
    lod = [o for o in bpy.data.objects if re.search(r'_LOD[1-9]', o.name)]; col = [o for o in bpy.data.objects if re.match(r'U[CBS]\w_', o.name) or '_collider' in o.name]; tell(f'\nall together {total:,} triangles. {len(lod)} far copies, {len(col)} colliders' + ('' if lod or total < 1500 else ': no far copies, needed for anything seen from more than one distance') + ('' if col else '; nothing to bump into')); return 1 if bad else 0


if __name__ == '__main__':
    if '--' in sys.argv and any('blender' in x.lower() for x in sys.argv[:1]): sys.exit(inside(sys.argv[sys.argv.index('--') + 1:]))
    sys.exit(outside(sys.argv[1:]))
