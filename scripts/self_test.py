#!/usr/bin/env python3
# Made by Seif Hashish.
"""Does the kit still tell the truth? Small things with known answers, held against what the tools say.

  python3 scripts/self_test.py            everything, under a minute
  python3 scripts/self_test.py game       one part: words sound tiles game plants rigs film

game   a box with a known weight, a floor with one bad seam, far copies that must be farther than near ones, a file read back
tiles  surfaces without a seam, stripes that are found and stripes that are not there, a file that got heavier
plants cards cut close, a far tree as full as a near one, a file that keeps its leaves, foam around a hull
rigs   a walk of known speed, a cycle that closes and one that does not, five bones where four are allowed, wind, a card
film   the draft engine draws, clay becomes a closed skin, a person's camera stands where the person stands, an effect is the same twice
sound  left is left in every room, an engine is called an engine and a throat is not
words  every file a guide names is there, every call it names exists, nothing private is written down"""
import os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SKILL = os.path.dirname(HERE); KIT = os.path.join(SKILL, 'blender'); PARTS = ('words', 'sound', 'tiles', 'game', 'plants', 'rigs', 'film'); bad = []
def ok(what, good, say=''): print(('  ok     ' if good else '  WRONG  ') + what + (f'   {say}' if say != '' else ''), flush=True); good or bad.append(what); return good


def words():
    md = [os.path.join(r, f) for r, _, F in os.walk(SKILL) if '.git' not in r.split(os.sep) and 'node_modules' not in r for f in F if f.endswith('.md') and '.local.' not in f]; miss = []; names = {}
    for f in os.listdir(KIT):
        if f.endswith('.py'): names[f[:-3]] = set(re.findall(r'^\s*(?:def|class) (\w+)|^(\w+) *=', open(os.path.join(KIT, f), encoding='utf-8').read(), re.M))
    names = {k: {a or b for a, b in v} for k, v in names.items()}; every = set().union(*names.values())
    for p in md:
        s = open(p, encoding='utf-8').read(); near = os.path.dirname(p)
        for q in set(re.findall(r'(?:\$SKILL/)?((?:guides|scripts|blender|template|showcase|assets)/[\w./-]*\w)', s)):
            if not os.path.exists(os.path.join(SKILL, q)) and not os.path.exists(os.path.join(SKILL, q + '.py')): miss.append(f'{os.path.relpath(p, SKILL)}: {q}')
        for q in set(re.findall(r'[`(]((?:[\w-]+/)*[\w-]+\.md)[`)#]', s)):
            if not any(os.path.exists(os.path.join(d, q)) for d in (near, SKILL, os.path.join(SKILL, 'guides'))) and q not in ('truth.md', 'brand.md', 'script.md', 'notes.md', 'posts.md'): miss.append(f'{os.path.relpath(p, SKILL)}: {q}')
        for mod, fn in set(re.findall(r'\b(\w+)\.(\w+)\(', s)) | set(re.findall(r'`(\w+)\.(\w+)`', s)):
            if mod in names and fn not in names[mod] and fn not in ('py', 'json', 'md'): miss.append(f'{os.path.relpath(p, SKILL)}: {mod}.{fn}')
    ok(f'every file and call named in {len(md)} guides exists', not miss, '; '.join(sorted(miss)[:12])); barred = os.path.join(SKILL, '.barred.local.txt'); B = [l.strip() for l in open(barred, encoding='utf-8') if l.strip() and l[0] != '#'] if os.path.exists(barred) else []; hit = []; tracked = subprocess.run(['git', '-C', SKILL, 'ls-files', '-co', '--exclude-standard'], capture_output=True, text=True).stdout.split('\n')
    for p in tracked:
        if not re.search(r'\.(md|py|sh|json|swift|svg|txt)$', p) and '.' in os.path.basename(p): continue
        try: s = open(os.path.join(SKILL, p), encoding='utf-8').read()
        except (UnicodeDecodeError, IsADirectoryError, FileNotFoundError): continue
        hit += [f'{p}:{i} {m.group(0)}' for i, l in enumerate(s.split('\n'), 1) for b in B for m in [re.search(b, l, re.I)] if m]; hit += [f'{p}:{i} a sign outside plain text' for i, l in enumerate(s.split('\n'), 1) if re.search('[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u2014]', l)]
    ok(f'nothing barred in {len(tracked)} files', not hit, '; '.join(hit[:12])); r = subprocess.run([sys.executable, '-m', 'compileall', '-q', KIT, HERE, os.path.join(SKILL, 'template'), os.path.join(SKILL, 'showcase')], capture_output=True, text=True); ok('all code can be read', r.returncode == 0, r.stdout[:200])

def sound():
    import numpy as np; sys.path.insert(0, HERE); import sound_place as P; from sound_kit import SR, band
    t = np.arange(int(.12 * SR)) / SR; k = np.r_[np.sin(2 * np.pi * 180 * t) * np.exp(-t / .02) + band(np.random.default_rng(1).standard_normal(len(t)), 600, 3000) * np.exp(-t / .006) * .5, np.zeros(SR // 2)]; lean = lambda p, a: 10 * np.log10(np.divide(*(P.there(k, a, 2.5, p) ** 2).sum(0)))
    for p in P.PLACE: a, m, b = lean(p, -90), lean(p, 0), lean(p, 90); ok(f'{p}: left is left, ahead is ahead', a > 1.5 and b < -1.5 and abs(m) < .6, f'{a:+.1f} {m:+.1f} {b:+.1f} dB')
    t = np.arange(SR * 2) / SR; g = np.random.default_rng(3); motor = np.sin(2 * np.pi * 70 * t) * (1 + np.sin(2 * np.pi * 23 * t)); w = np.interp(t, np.sort(g.uniform(0, 2, 60)), g.uniform(0, 1, 60)); throat = band(g.standard_normal(len(t)), 300, 1500) * (.2 + w); a, b = P.engine(motor)[0], P.engine(throat)[0]; ok('an engine is heard as one, torn air is not', a > .6 and b < .42, f'{a} and {b}')

def tiles():
    import numpy as np, tempfile, json, struct; sys.path.insert(0, HERE); import tiles as T, game_look as K, game_cost as C; from PIL import Image
    with tempfile.TemporaryDirectory() as d:
        for n in T.MAKE: c, H, R = T.MAKE[n](1024 if n == 'asphalt' else 512); T.write(f'{d}/{n}', c, H, R, T.SPAN[n]); f, b = T.check(f'{d}/{n}'); ok(f'{n} repeats without a trace', not b, b or f)
        a = np.asarray(Image.open(f'{d}/plaster_color.png')).copy(); a[:, :200] = a[:, :200] // 2; Image.fromarray(a).save(f'{d}/torn_color.png'); ok('a torn one is caught', any('seam' in q for q in T.check(f'{d}/torn')[1]))
        r = np.random.default_rng(1); y = np.arange(360)[:, None]; soft = T.cloud((360, 640), 1, 150, 1.0, 3) * .10; even = np.clip(.42 + soft + r.normal(0, .004, (360, 640)), 0, 1); striped = np.clip(even * (1 + .10 * np.sign(np.sin(y / 3.4))), 0, 1); [Image.fromarray((np.repeat(q[..., None], 3, 2) * (255, 240, 215)).astype('u1')).save(f'{d}/{n}.png') for q, n in ((even, 'even'), (striped, 'striped'))]; ok('stripes of a shadow map are found', K.look(f'{d}/striped.png')['share']['stripes'] > .3, K.look(f'{d}/striped.png')['share']['stripes']); ok('and not where there are none', K.look(f'{d}/even.png')['share']['stripes'] < .01)
        def glb(name, tri, mats):
            j = dict(asset=dict(version='2.0'), nodes=[dict(mesh=0, name='a'), dict(mesh=0, name='b'), dict(mesh=0, name='a_LOD1'), dict(mesh=0, name='x_collider_00')], materials=[dict(name=str(i), alphaMode='BLEND') for i in range(mats)], meshes=[dict(name='m', primitives=[dict(attributes=dict(POSITION=0), indices=1, material=i) for i in range(mats)])], accessors=[dict(count=100, componentType=5126, type='VEC3', min=[0, 0, 0], max=[1, 1, 1]), dict(count=tri * 3, componentType=5123, type='SCALAR')]); b = json.dumps(j).encode(); b += b' ' * (-len(b) % 4); open(f'{d}/{name}.glb', 'wb').write(b'glTF' + struct.pack('<II', 2, 28 + len(b)) + struct.pack('<I', len(b)) + b'JSON' + b + struct.pack('<I', 0) + b'BIN\0')
        glb('light', 100, 1); glb('heavy', 300, 3); t = C.price(f'{d}/light.glb')[0]; ok('copies counted, far copies and colliders not', (t['triangles'], t['calls'], t['calls_apart']) == (200, 1, 2), t['triangles'])
        import io, contextlib
        with contextlib.redirect_stdout(io.StringIO()): up, down = C.main([f'{d}/light.glb', f'{d}/heavy.glb']), C.main([f'{d}/heavy.glb', f'{d}/light.glb']); open(f'{d}/a.txt', 'w').write('\n'.join(['16.6'] * 99 + ['17'])); open(f'{d}/b.txt', 'w').write('\n'.join(['16.7'] * 90 + ['41'] * 10)); stutter = C.main(['frames', f'{d}/a.txt', f'{d}/b.txt'])
        ok('a heavier file stops, a lighter one passes', (up, down) == (1, 0)); ok('stutters count, even at the same usual frame', stutter == 1)
def inside(part):
    sys.path.insert(0, KIT); import bpy, math, numpy as np, tempfile; from mathutils import Vector; from bl_kit import start, box, mat, camera, sky; tmp = tempfile.mkdtemp(); os.environ['FILM'] = tmp
    if part == 'game':
        import game as g; start('t', 1); near = lambda a, b, e: abs(a - b) <= e
        b = box('crate', (.5, .5, 1), (0, 0, .5), mat('m', '#777777')); C = g.colliders(b, 'box'); f = g.body(C, 'wood', .5); ok('half a full box of wood weighs 77.5 kg and tips at 26.6 degrees', near(f['kg'], 77.5, .1) and near(f['tips_at'], 26.6, .6), f"{f['kg']} kg, {f['tips_at']}"); ok('and turns as a box should', near(f['inertia'][2], 77.5 * .5 / 12, .02), f['inertia'][2])
        A = box('a', (2, 2, .1), (1, 1, -.05), mat('m', '#777777')); B = box('b', (2, 2, .1), (3, 1, -.05), mat('m', '#777777')); c = box('c', (2, 2, .1), (3, 2, -.05), mat('m', '#777777')); d = box('d', (2, 2, .1), (3, 1, -.04), mat('m', '#777777')); bpy.context.view_layer.update(); ok('two even tiles do not trip anybody, a shifted and a raised one do', not g.trips([A, B]) and g.trips([A, c]) and any('step' in q[2] for q in g.trips([A, d])))
        m = g.solid(box('module', (2, .2, 3), (1, .1, 1.5), mat('m', '#777777')), 'mod'); ok('a module on the grid passes, a shifted one does not', not g.snap(m, 1.0) and bool(g.snap(g.solid(box('n', (1.97, .2, 3), (1, .1, 1.5), mat('m', '#777777')), 'n2'), 1.0)))
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=.5); s = bpy.context.object; s.name = 'ball'; s.data.materials.append(mat('p', '#a04020')); L = g.low_from(s, 'low', 1200); n = len(L.data.polygons); ok('a light ball keeps to its number and its shape', n <= 1200 and g.distance(s, L) < .01, f'{n} triangles, {g.distance(s, L) * 1000:.1f} mm'); use, over = g.unfold(L, 512); f = g.facts(L); ok('its net is even, not doubled, well used', over < .02 and f['density_spread'] < 2.2 and use > .4, f"{use:.0%} used, {over:.1%} doubled, spread {f['density_spread']}"); F = g.lods(L, (.5, .2)); ok('far copies come later and are lighter', len(F) == 2 and 0 < F[0]['from'] < F[1]['from'] and len(F[1].data.polygons) < len(F[0].data.polygons) < n, [q['from'] for q in F])
        import sculpt; c = sculpt.Clay((-.3, -.3, -.3), (.3, .3, .3), .012); c.egg((0, 0, 0), (.2, .2, .2)); c.press(sculpt.cloud(40, 5, 3), .006); k = c.skin('stone', mat('q', '#777777')); K = g.low_from(k, 'stone low', 500); ok('a rough clay stone keeps its skin whole and looks outward', g.facts(K)['open_edges'] == 0 and 300 < len(K.data.polygons) <= 500 and g.distance(k, K) < .016 and not g.outward(g.solid(k, 'k2')), f'{len(K.data.polygons)} triangles, {g.distance(k, K) * 1000:.1f} mm'); z = box('inside out', (1, 1, 1), (0, 0, 0), mat('m', '#777777')); z.data.flip_normals(); ok('a skin that looks inward is turned', g.outward(g.solid(z, 'z2')) == 1)
        In = g.join([g.solid(box('case', (1, 1, 1), (0, 0, 0), mat('m', '#777777')), 'case'), g.solid(box('core', (.4, .4, .4), (0, 0, 0), mat('m', '#777777')), 'core')], 'both'); ok('what is shut in goes, the case stays', g.drop_hidden(In) == 6 and len(In.data.polygons) == 6)
        p = g.export([L, *F], tmp + '/x', 'y-up'); q = g.export([L, *F], tmp + '/x', 'cm-z-up'); ok('both files are written', os.path.getsize(p) > 5000 and os.path.getsize(q) > 5000); W = g.check(g.solid(s, 'raw'), 'small'); ok('a heavy thing without a budget is refused', any('budget' in w for w in W[0]))
    if part == 'plants':
        import game as g, plants as P, places as L, struct, json
        with tempfile.TemporaryDirectory() as d:
            S = P.sheet(d, ['broad', 'small', 'petal', 'palm'], 1024); a = [P._area(c['cut']) for c in S['cells']]; ok('cards are cut close', max(a) < .80 and np.mean(a) < .65, f'{np.mean(a):.0%} of a square'); ok('each card holds all its leaves', all(c['full'] > .08 for c in S['cells']))
            T = P.tree(S, 'broad', 6, 5, 1, 2, goals=200); p = T.price(); ok('a tree stays in the budget of a plant', p['triangles'] < 6000 and p['layers'] < 9, p); O = T.lods('T', (1, .4)); f = P.fullness(O[1]) / P.fullness(O[0]); ok('its far copy is as full, and four times lighter', abs(f - 1) < .12 and P.tris(O[1]) < P.tris(O[0]) / 2.5, f'{f:.0%}, {P.tris(O[0])} to {P.tris(O[1])}')
            V = np.array([v.co for v in O[0].data.vertices]); ok('it stands in the ground', -.3 < V[:, 2].min() < 0); g.export([O[0]], d + '/t', 'y-up'); b = open(d + '/t.glb', 'rb').read(); j = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); ok('the file keeps leaves cut out, shade and wind', any(m.get('alphaMode') == 'MASK' for m in j['materials']) and not any(m.get('alphaMode') == 'BLEND' for m in j['materials']) and all('COLOR_1' in q['attributes'] for q in j['meshes'][0]['primitives']))
            h = box('hull', (4, 1.2, 1), (0, 0, .1), mat('m', '#888888')); w = L.waterline(h, 0)[0]; ok('foam goes round a hull', 4.2 < w.dimensions.x < 5.4 and len(w.data.polygons) == 48); q = L.gather([(0, 0, 0), (20, 0, 0)], 400); ok('leaves gather at the curb', (q[:, 1] < .5).mean() > .7, f'{(q[:, 1] < .5).mean():.0%}')
    if part == 'rigs':
        import game as g; s = start('t', 1); fps = s.render.fps; ar = bpy.data.armatures.new('a'); rig = bpy.data.objects.new('rig', ar); s.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT'); [(setattr(b, 'head', (x, 0, 1)), setattr(b, 'tail', (x, 0, .9))) for n, x in (('foot.L', .1), ('foot.R', -.1), ('c', 0), ('d', .05), ('e', .02)) for b in [ar.edit_bones.new(n)]]; bpy.ops.object.mode_set(mode='POSE'); T = fps; v = 1.2
        def clip(name, off):
            rig.animation_data_create(); rig.animation_data.action = bpy.data.actions.new(name)
            for n, k in (('foot.L', 0), ('foot.R', .5)):
                b = rig.pose.bones[n]; inv = b.bone.matrix_local.to_3x3().inverted()
                for f in range(T + 1): u = (f / T + k) % 1.0; down = u < .5; y = v * (.25 - u) if down else v * (-.25 + (u - .5)); z = -1 + (0 if down else .12 * math.sin((u - .5) * 2 * math.pi)); b.location = inv @ Vector((0, y + (off if f == T else 0), z)); b.keyframe_insert('location', frame=f)
            return rig.animation_data.action
        w = clip('walk', 0); r = g.ground_speed(rig, w, ['foot.L', 'foot.R']); ok('a walk of 1.2 m a second is measured as one', r and abs(r['meters_a_second'] - v) < .02 and r['slide'] < .05, r); a = g.loop_gap(rig, w); b_ = g.loop_gap(rig, clip('broken', .05)); ok('a closed cycle closes, a broken one does not', a['mm'] < 1 and b_['mm'] > 40, f"{a['mm']} and {b_['mm']} mm"); bpy.ops.object.mode_set(mode='OBJECT')
        o = box('body', (.4, .1, 1), (0, 0, .5), mat('m', '#777777')); [o.vertex_groups.new(name=n).add(range(len(o.data.vertices)), .1 + .1 * i, 'REPLACE') for i, n in enumerate(('foot.L', 'foot.R', 'c', 'd', 'e'))]; many, none = g.weights(o); S = [sum(q.weight for q in p.groups) for p in o.data.vertices]; ok('five bones become four, and add up to one', many == len(o.data.vertices) and none == 0 and all(len(p.groups) == 4 for p in o.data.vertices) and max(abs(x - 1) for x in S) < 1e-4)
        leaves = g.join([g.solid(box(f'l{i}', (.1, .01, .3), (i * .3, 0, .15), mat('g', '#335522')), f'l{i}') for i in range(3)], 'plant'); g.wind(leaves); c = np.empty(len(leaves.data.vertices) * 4, 'f4'); leaves.data.color_attributes['wind'].data.foreach_get('color', c); c = c.reshape(-1, 4); z = np.array([p.co.z for p in leaves.data.vertices]); ok('wind holds the foot and moves the tip, each leaf at its own time', c[z < .01, 0].max() < .02 and c[z > .29, 0].min() > .9 and len(np.unique(np.round(c[:, 1], 2))) == 3); k = g.far_card(leaves, tmp, 64); im = bpy.data.images.load(tmp + '/plant_card.png'); A = g._pixels(im)[..., 3]; ok('its card shows it on nothing', len(k.data.polygons) == 2 and .02 < (A > .5).mean() < .7, f'{(A > .5).mean():.0%} covered')
    if part == 'film':
        import sculpt, person, effect, lamps; s = start('t', 24, 24); c = sculpt.Clay((-.1, -.1, -.1), (.1, .1, .2), .004); c.egg((0, 0, 0), (.05, .05, .05)).rod((0, 0, .02), (0, 0, .14), .02, .015, .01); c.span(.008); o = c.skin('clay', mat('m', '#997755')); import bmesh; b = bmesh.new(); b.from_mesh(o.data); op = sum(not e.is_manifold for e in b.edges); vol = abs(b.calc_volume()); b.free(); ok('clay becomes one closed skin of the right size', op == 0 and 5.2e-4 < vol < 7.5e-4 and not c.room(), f'{op} open edges, {vol * 1e6:.0f} ml')
        c = sculpt.Clay((-.1, -.1, -.1), (.1, .1, .1), .003); c.egg((0, 0, 0), (.07, .07, .07)).cut_rod((-.09, -.07, 0), (.09, -.07, 0), .008, .008, .004); o = c.skin('groove', mat('m', '#997755')); V = np.array([p.co for p in o.data.vertices]); F = np.array([q.value for q in o.data.attributes['fold'].data]); deep = F[(np.abs(V[:, 0]) < .02) & (np.abs(V[:, 2]) < .003) & (V[:, 1] < -.05)].mean(); flat = F[V[:, 1] > .04].mean(); ok('a groove is known as a fold', deep > .6 and abs(flat - .5) < .12, f'{deep:.2f} in it, {flat:.2f} on the flat')
        w = person.Walk([(0, 0, -2, 1.62), (1, 0, -1, 1.62)], [(0, 0, 0, 0), (1, 0, 0, 0)]); person.through(w, 24); s.frame_set(13); bpy.context.view_layer.update(); d = (s.camera.matrix_world.translation - Vector(w.eye(12 / 24))).length; ok("the camera is where the person's eyes are", d < .01, f'{d * 1000:.1f} mm'); look = s.camera.matrix_world.to_quaternion() @ Vector((0, 0, -1)); ok('and looks where the person looks', look.y > .98)
        L = effect.blast(); x1 = effect.state(L[4], .3)[0]; effect._made.clear(); x2 = effect.state(L[4], .3)[0]; ok('an effect is the same twice', np.allclose(x1, x2) and len(x1) > 10); k = effect.cost(L, 1.8); ok('and has a price', k['alive'] > 50 and k['painted_over'] > 0 and k['draw_calls'] == len(L), k); s.render.engine = 'BLENDER_WORKBENCH'; r = s.render; r.resolution_x, r.resolution_y = 96, 54; r.filepath = tmp + '/d.png'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(r.filepath); q = np.array(im.pixels[:]); ok('the draft engine draws', q.std() > .01)

def main(a):
    todo = [p for p in PARTS if not a or p in a]; print(f'self test: {", ".join(todo)}')
    for p in todo:
        if p in ('words', 'sound', 'tiles'):
            try: globals()[p]()
            except ImportError as e: ok(f'{p} can run', False, e)
            continue
        sys.path.insert(0, HERE); from plan_render import find_blender
        b = find_blender()
        if not ok(f'{p}: Blender is here', bool(b)): continue
        r = subprocess.run([b, '-b', '--factory-startup', '--python-exit-code', '3', '--python', os.path.abspath(__file__), '--', p], capture_output=True, text=True, errors='replace', env=dict(os.environ, KIT=KIT, ENGINE='eevee', RES='320x180')); [print(l) for l in r.stdout.split('\n') if l.startswith(('  ok', '  WRONG'))]; '  WRONG' in r.stdout and bad.append(p)
        if r.returncode: print((r.stdout + r.stderr)[-1800:]); bad.append(p)
    print('\nall true' if not bad else f'\n{len(bad)} wrong'); return 1 if bad else 0

if __name__ == '__main__':
    if '--' in sys.argv and 'blender' in sys.argv[0].lower(): inside(sys.argv[sys.argv.index('--') + 1])
    else: sys.exit(main(sys.argv[1:]))
