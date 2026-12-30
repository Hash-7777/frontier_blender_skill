#!/usr/bin/env python3
# Made by Seif Hashish.
"""An effect as a sheet of small pictures that any game engine can play, with its price.

  python3 scripts/flipbook.py blast                       one of the ready ones: blast embers step hit spell
  python3 scripts/flipbook.py my_effect.py                your own: a file with LAYERS (see blender/effect.py), and if you like SECONDS, LOOP, HEIGHT (meters the picture shows), AIM (its middle, height)
     grid=6x6   cells across and down        size=256   one cell, in dots        out=fx        folder

Writes <name>_sheet.png (straight alpha, color carried into the empty parts so no dark rim shows), <name>.json for the engine and <name>_look.png to judge it by.
It says when a cell is cut off at its border, when a loop jumps, when the picture is painted over too often, and how much of the sheet is empty."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.join(os.path.dirname(HERE), 'blender')
DEF = dict(blast=(1.85, 0, 4.6, .2), embers=(2.0, 1, 1.05, .43), step=(.9, 0, 1.0, .16), hit=(.5, 0, 1.5, .2), spell=(1.65, 0, 2.6, .35))          # seconds, loops, height it shows, middle

def outside(a):
    if not a or a[0] in ('-h', '--help'): sys.exit(__doc__)
    sys.path.insert(0, HERE); from plan_render import find_blender
    b = find_blender() or sys.exit('Blender was not found: see scripts/doctor.py'); cmd = [b, '-b', '--factory-startup', '--python-exit-code', '3', '--python', os.path.abspath(__file__), '--', *a]; p = subprocess.run(cmd if os.name == 'nt' else ['nice', '-n', '10'] + cmd, capture_output=True, text=True, errors='replace', env=dict(os.environ, KIT=KIT, ENGINE='eevee', FILM=os.getcwd())); L = p.stdout.split('\n'); [print(l[1:]) for l in L if l.startswith('@')]
    if p.returncode: print((p.stdout + p.stderr)[-3000:]); return 1
    q = json.loads(next(l for l in L if l.startswith('#{'))[1:]); return pack(q)
def pack(q):
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    X, Y, S, n = q['across'], q['down'], q['size'], q['name']; A = np.stack([np.dstack([np.asarray(Image.open(p).convert('RGB'), 'f4'), np.load(p[:-4] + '.npy').astype('f4')]) / 255 for p in q['files']]); a = A[..., 3:]; said = []
    rim = max(float((e > .12).mean()) for q_ in a for e in (q_[0], q_[-1], q_[:, 0], q_[:, -1])); rim > .03 and said.append(f'cut off at the border of a cell ({rim:.0%} of one side): raise HEIGHT or move AIM')
    if q['loop']: first, last, near = A[0], A[-1], A[1]; jump = float(np.abs(first - last).mean() / max(1e-6, np.abs(near - first).mean())); jump > 1.8 and said.append(f'the loop jumps: from last to first it changes {jump:.1f} times as much as between two cells')
    use = float((a > .02).mean()); use < .03 and said.append(f'only {use:.0%} of the sheet shows anything: lower HEIGHT, or fewer cells'); q['painted_over'] > 4 and said.append(f"painted over {q['painted_over']} times at {q['worst_at']} s: fewer and larger puffs, or play it as this one sheet"); C = A[..., :3].copy(); w = a.copy()
    for _ in range(6):          # the color walks outward into the empty parts, so a filtered edge finds its own color there
        k = sum(np.roll(C * w, (dy, dx), (1, 2)) for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0))); v = sum(np.roll(w, (dy, dx), (1, 2)) for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0))); hole = w < .004; C = np.where(hole, k / np.maximum(v, 1e-6), C); w = np.where(hole, np.minimum(v, .01), w)
    F = (np.concatenate([np.clip(C, 0, 1), a], -1) * 255 + .5).astype('u1'); sheet = np.zeros((Y * S, X * S, 4), 'u1'); [sheet.__setitem__((slice(i // X * S, i // X * S + S), slice(i % X * S, i % X * S + S)), F[i]) for i in range(len(F))]; o = q['out']; Image.fromarray(sheet).save(f'{o}/{n}_sheet.png'); info = dict(sheet=f'{n}_sheet.png', across=X, down=Y, cells=len(F), cell=S, seconds=q['seconds'], cells_a_second=round(len(F) / q['seconds'], 2), loop=bool(q['loop']), alpha='straight', meters_high=q['height'], as_particles=dict(alive=q['alive'], draw_calls=q['draw_calls'], painted_over=q['painted_over'])); json.dump(info, open(f'{o}/{n}.json', 'w'), indent=1)
    c = 210; g = Image.new('RGB', (X * c, Y * c), (38, 41, 46)); [g.paste(im, (i % X * c, i // X * c), im) for i in range(len(F)) for im in [Image.fromarray(F[i]).resize((c, c), Image.LANCZOS)]]; g.save(f'{o}/{n}_look.png'); mb = X * S * Y * S * 4 / 3 / 1e6
    print(f"{o}/{n}_sheet.png: {len(F)} cells, {X * S} x {Y * S}, {q['seconds']} s, about {mb:.1f} MB on the chip. As live particles: {q['alive']} alive, {q['draw_calls']} draw calls, painted over {q['painted_over']} times."); [print('  LOOK  ' + s) for s in said] or print('  nothing cut off, nothing jumps'); return 1 if said else 0

def develop(bpy, s, raw, to):
    """Light that only adds (fire, sparks) covers nothing, so a transparent picture forgets it. Here its strength becomes the cover: the sheet looks the same over any background."""
    import numpy as np
    im = bpy.data.images.load(raw); w, h = im.size; a = np.empty(w * h * 4, 'f4'); im.pixels.foreach_get(a); bpy.data.images.remove(im); a = a.reshape(h, w, 4); C = a[..., :3]; A = np.maximum(a[..., 3], 1 - np.exp(-1.6 * C.max(2))); P = np.ones_like(a); P[..., :3] = C / np.maximum(A, 1e-4)[..., None]; n = bpy.data.images.new('d', w, h, alpha=True, float_buffer=True); n.colorspace_settings.name = 'Linear Rec.709'; n.pixels.foreach_set(P.ravel()); q = s.render.image_settings; keep = q.file_format, q.color_mode, q.color_depth; q.file_format, q.color_mode, q.color_depth = 'PNG', 'RGB', '8'; n.save_render(to, scene=s); q.file_format, q.color_mode, q.color_depth = keep; bpy.data.images.remove(n); np.save(to[:-4] + '.npy', (np.clip(A, 0, 1)[::-1] * 255 + .5).astype('u1')); return to

def inside(a):
    sys.path[:0] = [KIT, os.getcwd()]; opt = dict(x.split('=') for x in a[1:] if '=' in x); X, Y = map(int, opt.get('grid', '6x6').split('x')); S = int(opt.get('size', 256)); out = opt.get('out', 'fx'); os.makedirs(out + '/cells', exist_ok=True); os.environ['RES'] = f'{S}x{S}'
    import bpy, effect, importlib.util
    from bl_kit import start
    s = start('flipbook', 1); s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '16'
    if a[0] in effect.READY: name = a[0]; T, loop, H, mid = DEF[name]; L = effect.READY[name]()
    else: name = os.path.splitext(os.path.basename(a[0]))[0]; sp = importlib.util.spec_from_file_location('fx', a[0]); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); L = m.LAYERS; T, loop, H, mid = getattr(m, 'SECONDS', 1.5), getattr(m, 'LOOP', 0), getattr(m, 'HEIGHT', 3.0), getattr(m, 'AIM', .3)
    d = bpy.data.cameras.new('c'); c = bpy.data.objects.new('c', d); s.collection.objects.link(c); s.camera = c; d.sensor_width = 36; d.lens = 70; c.location = (0, -H / 2 / (18 / 70), mid + H * .12); from mathutils import Vector; import math; c.rotation_euler = (Vector((0, 0, mid)) - c.location).to_track_quat('-Z', 'Y').to_euler(); bpy.context.view_layer.update(); r = s.render; r.film_transparent = True; r.image_settings.color_mode = 'RGBA'; r.use_motion_blur = False; s.eevee.taa_render_samples = 8; s.eevee.use_raytracing = False; s.view_settings.look = 'AgX - Medium High Contrast'; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .55, .62, 1); l = bpy.data.lights.new('sun', 'SUN'); l.energy = 3; q = bpy.data.objects.new('sun', l); q.rotation_euler = (.7, .4, 0); s.collection.objects.link(q)
    E = effect.Effect(L); n = X * Y; files = []; lead = T if loop else 0
    for i in range(n): t = lead + i * T / (n if loop else n - 1 + 1e-9) + (0 if loop else .012 * (i == 0)); E.at(t, c); r.filepath = os.path.abspath(f'{out}/cells/{name}.exr'); bpy.ops.render.render(write_still=True); files.append(develop(bpy, s, r.filepath, os.path.abspath(f'{out}/cells/{name}_{i:03d}.png')))
    print('\n#' + json.dumps(dict(name=name, across=X, down=Y, size=S, files=files, seconds=T, loop=loop, height=H, out=out, **effect.cost(L, T + lead, c))), flush=True); return 0

if __name__ == '__main__':
    if '--' in sys.argv and 'blender' in sys.argv[0].lower(): sys.exit(inside(sys.argv[sys.argv.index('--') + 1:]))
    sys.exit(outside(sys.argv[1:]))
