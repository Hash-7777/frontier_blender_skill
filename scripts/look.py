#!/usr/bin/env python3
# Made by Seif Hashish.
"""One look for the price of one small picture: draws the moments, lays them on one sheet, says in a few words what the light got wrong.

  python3 look.py scenes/open.py 1,45,90        these pictures of a scene, small, in one start of Blender, on one sheet
  python3 look.py scenes/open.py 45 was         beside it the same picture as it was before the last change
  python3 look.py a.png b.png film.mov@2,7.5    pictures that exist, seconds of a film
  python3 look.py a.png at=.6,.4                one piece at its true size, for surfaces and letters: .6 from the left, .4 from the top

Open out/look.jpg, nothing else. If the scene breaks, only the error and its line are printed; all of it is in out/look.log. RES, SPP and ENGINE as
everywhere, render.json counts too. Up to sixteen pictures on a sheet."""
import json, os, re, shutil, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
def broke(log):
    """The last error of a run in three lines: what, where in your own file, the line itself."""
    t = open(log, errors='replace').read(); e = [q for q in re.findall(r'^(?:\w+\.)*\w*(?:Error|Exception|Interrupt)\b.*$', t, re.M) if not q.startswith('Error: script failed')]; f = re.findall(r'File "([^"]+)", line (\d+)', t); own = [q for q in f if os.path.abspath(q[0]).startswith(os.getcwd() + os.sep)] or f; out = [e[-1][:300] if e else t.strip()[-300:]]
    if own:
        p, n = own[-1]; out.append(f'{os.path.relpath(p)}:{n}')
        try: out.append('  ' + open(p, encoding='utf-8').read().split('\n')[int(n) - 1].strip()[:220])
        except (OSError, IndexError): pass
    return '\n'.join(out)
def draw(scene, frames, wide):
    """[(name, file, the file from before or None)]"""
    from plan_render import find_blender; import render_film as F
    name = os.path.basename(scene)[:-3]; own = F.settings(name); rays = F.RAYS.get(own.get('rays'), {}); w, h = map(int, (F.cut() if os.path.exists('cut.json') else {}).get('size', '1920x1080').split('x')); k = wide / max(w, h); os.makedirs('stills/was', exist_ok=True); os.makedirs('out', exist_ok=True); P = [f'stills/{name}-{f:04d}.png' for f in frames]; was = []
    for p in P: q = p.replace('stills/', 'stills/was/'); os.path.exists(p) and shutil.move(p, q); was.append(q if os.path.exists(q) else None)
    env = dict(os.environ, KIT=os.path.join(HERE, '..', 'blender'), SKILL=os.path.join(HERE, '..'), ENGINE=os.environ.get('ENGINE', str(own.get('engine', 'eevee'))), RES=os.environ.get('RES', f'{round(w * k / 2) * 2}x{round(h * k / 2) * 2}'), POOL=str(own.get('pool', 512)), SPP=os.environ.get('SPP', rays.get('SPP', '8'))); env.update({a: os.environ.get(a, b) for a, b in rays.items()})
    b = find_blender() or sys.exit('Blender was not found: scripts/doctor.py'); log = 'out/look.log'
    with open(log, 'w') as o: subprocess.run([b, '-b', '--factory-startup', '--python-exit-code', '3', '--python', scene, '--', 'stills', ','.join(map(str, frames))], stdout=o, stderr=subprocess.STDOUT, env=env)
    if not all(map(os.path.exists, P)): print(broke(log)); sys.exit(1)
    return [(f'{name} {f}', p, q) for f, p, q in zip(frames, P, was)]
def moments(arg, d):
    p, _, s = arg.rpartition('@'); out = []
    if not os.path.exists(p): return [(p, p, None)]
    for t in s.split(','):
        q = f'{d}/{len(os.listdir(d))}.png'; subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', t, '-i', p, '-frames:v', '1', q], stderr=subprocess.DEVNULL); os.path.exists(q) and out.append((f'{t} s', q, None))
    return out
def sheet(L, to='out/look.jpg', at=None):
    """L: [(name, file)]. The whole sheet is never wider than 1200 dots."""
    from PIL import Image, ImageDraw
    L = L[:16]; n = len(L); c = 1 if n == 1 else 2 if n < 5 else 3 if n < 10 else 4; w = 800 if n == 1 else 1200 // c; T = []
    for name, p in L:
        m = Image.open(p).convert('RGB')
        if at: W, H = min(w, m.width), min(round(w * .5625), m.height); x, y = round(at[0] * m.width - W / 2), round(at[1] * m.height - H / 2); x, y = max(0, min(m.width - W, x)), max(0, min(m.height - H, y)); m = m.crop((x, y, x + W, y + H))
        else: k = min(w / m.width, w / m.height); m = m.resize((max(1, round(m.width * k)), max(1, round(m.height * k))), Image.LANCZOS)
        n > 1 and (ImageDraw.Draw(m).rectangle((0, 0, 7 * len(name) + 8, 15), fill=(0, 0, 0)), ImageDraw.Draw(m).text((4, 2), name, fill=(255, 220, 0))); T.append(m)
    w, h = max(m.width for m in T), max(m.height for m in T); o = Image.new('RGB', (c * w, -(-n // c) * h), (24, 24, 24)); [o.paste(m, (i % c * w, i // c * h)) for i, m in enumerate(T)]; os.makedirs(os.path.dirname(to) or '.', exist_ok=True); o.save(to, quality=90); return o.size
def main(a):
    if not a: sys.exit(__doc__)
    t0 = time.time(); at = next((tuple(map(float, q[3:].split(','))) for q in a if q.startswith('at=')), None); was = 'was' in a; a = [q for q in a if q != 'was' and not q.startswith('at=')]
    with tempfile.TemporaryDirectory() as d:
        if a[0].endswith('.py'): f = sorted({int(q) for q in a[1].split(',')}) if len(a) > 1 else [1]; L = draw(a[0], f, 1920 if at else 800 if len(f) == 1 and not was else 640)
        else: L = [r for q in a for r in (moments(q, d) if '@' in q else [(os.path.splitext(os.path.basename(q))[0][-24:], q, None)])]
        gone = [p for _, p, _ in L if not os.path.exists(p)]
        if gone or not L: sys.exit('not there: ' + ', '.join(gone or a))
        S = [r for n, p, q in L for r in ([(n + ' before', q)] if was and q else []) + [(n, p)]]; w, h = sheet(S, at=at); print(f"out/look.jpg  {w}x{h}, {min(16, len(S))} of {len(S)} pictures, {time.time() - t0:.0f} s"); import grade
        for n, p, _ in L[:16]:
            bad = grade.read(grade.pic(p))[1]; bad and print(f"  {n}: " + '; '.join(b.split(':')[0] for b in bad))
if __name__ == '__main__': main(sys.argv[1:])
