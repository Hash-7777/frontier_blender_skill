#!/usr/bin/env python3
# Made by Seif Hashish.
"""What a thing or a whole place costs the game, and whether a change made it heavier. Reads .glb files; needs no Blender and no engine.

  python3 game_cost.py place.glb [phone|web|desktop]            the price, held against a budget, and where to save first
  python3 game_cost.py before.glb after.glb                     every number before and after. Exit code 1 when something got heavier
  python3 game_cost.py models/before models/after               two folders work as well
  python3 game_cost.py frames before.txt after.txt              two recordings from the game, one frame a line in milliseconds, the same walk both times

Far copies (_LOD1 and up) and colliders (UCX_, COL_, ..._collider_) are not counted into the view. The budgets are working numbers for one whole view, not laws."""
import json, os, re, struct, sys
import numpy as np

BUDGET = dict(phone=dict(triangles=300e3, calls=150, pictures=150, corners=400e3), web=dict(triangles=800e3, calls=250, pictures=250, corners=1.0e6), desktop=dict(triangles=3e6, calls=1500, pictures=1500, corners=4e6))
SIZE = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}; MANY = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16); SKIP = re.compile(r'(_LOD[1-9]\d*(\.\d+)?$)|^(UCX|UBX|USP|UCP|COL)_|_collider(_|$)', re.I)

def side(b):
    """Width and height of a picture from its first bytes, and how many bytes a dot takes on the chip."""
    if b[:8] == b'\x89PNG\r\n\x1a\n': return (*struct.unpack('>II', b[16:24]), 4)
    if b[:4] == b'RIFF' and b[8:12] == b'WEBP':
        k = b[12:16]
        if k == b'VP8X': return 1 + int.from_bytes(b[24:27], 'little'), 1 + int.from_bytes(b[27:30], 'little'), 4
        if k == b'VP8L': n = int.from_bytes(b[21:25], 'little'); return (n & 0x3fff) + 1, (n >> 14 & 0x3fff) + 1, 4
        return int.from_bytes(b[26:28], 'little') & 0x3fff, int.from_bytes(b[28:30], 'little') & 0x3fff, 4
    if b[:7] == b'\xabKTX 20': return (*struct.unpack('<II', b[20:28]), 1)
    if b[:2] == b'\xff\xd8':
        i = 2
        while i < len(b) - 9:
            if b[i] != 255: i += 1; continue
            if b[i + 1] in (0xc0, 0xc1, 0xc2): h, w = struct.unpack('>HH', b[i + 5:i + 9]); return w, h, 4
            i += 2 + struct.unpack('>H', b[i + 2:i + 4])[0]
    return 0, 0, 4
def read(path):
    d = open(path, 'rb').read()
    if d[:4] != b'glTF': raise SystemExit(f'{path}: not a .glb file')
    n = struct.unpack('<I', d[12:16])[0]; return json.loads(d[20:20 + n]), d[28 + n:]
def price(path):
    """All numbers of one file, or of every .glb in a folder."""
    files = sorted(os.path.join(r, f) for r, _, F in os.walk(path) for f in F if f.endswith('.glb')) if os.path.isdir(path) else [path]; t = dict(files=len(files), triangles=0, corners=0, calls=0, calls_apart=0, materials=0, clear=0, pictures=0.0, bytes_a_corner=0.0, bones=0, lamps=0, file_mb=0.0); top, waste, same, look = [], 0, {}, []; bytes_ = 0; seen_pic = {}
    if not files: raise SystemExit(f'{path}: no .glb in here')
    for f in files:
        j, blob = read(f); A = j.get('accessors', []); M = j.get('meshes', []); N = j.get('nodes', []); mats = j.get('materials', []); used = {}; t['file_mb'] += os.path.getsize(f) / 1e6; shapes = {}
        for q in N:
            if 'mesh' in q and not SKIP.search(q.get('name', '')) and not SKIP.search(M[q['mesh']].get('name', '')): used[q['mesh']] = used.get(q['mesh'], 0) + 1
        t['lamps'] += sum('KHR_lights_punctual' in q.get('extensions', {}) for q in N); t['bones'] = max([t['bones']] + [len(s['joints']) for s in j.get('skins', [])])
        for i, many in used.items():
            tri = cor = 0
            for p in M[i]['primitives']:
                a = A[p['attributes']['POSITION']]; tri += (A[p['indices']]['count'] if 'indices' in p else a['count']) // 3; cor += a['count']; bytes_ += sum(A[k]['count'] * SIZE[A[k]['componentType']] * MANY[A[k]['type']] for k in p['attributes'].values()); t['calls'] += 1; t['calls_apart'] += many
            t['triangles'] += tri * many; t['corners'] += cor; a = A[M[i]['primitives'][0]['attributes']['POSITION']]; key = (tri, cor, tuple(np.round(np.subtract(a.get('max', (0, 0, 0)), a.get('min', (0, 0, 0))), 3))); shapes[key] = shapes.get(key, 0) + 1; top.append((tri * many, M[i].get('name', '?'), tri, many, float(np.linalg.norm(key[2]))))
        waste += sum(v - 1 for k, v in shapes.items() if k[0] > 30)
        live = {p.get('material') for i in used for p in M[i]['primitives']} - {None}; t['materials'] += len(live); t['clear'] += sum(mats[i].get('alphaMode') == 'BLEND' for i in live)
        for i in live: k = json.dumps({a: b for a, b in mats[i].items() if a not in ('name', 'extras')}, sort_keys=True); same[(f, k)] = same.get((f, k), 0) + 1
        V = j.get('bufferViews', [])
        for im in j.get('images', []):
            if 'bufferView' in im: v = V[im['bufferView']]; b = blob[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
            else: p = os.path.join(os.path.dirname(f), im.get('uri', '')); b = open(p, 'rb').read() if os.path.isfile(p) else b''
            w, h, k = side(b); key = hash(b)
            if key not in seen_pic: seen_pic[key] = 1; t['pictures'] += w * h * k * 4 / 3 / 1e6; max(w, h) > 2048 and look.append(f'{im.get("name", "a picture")} is {w} x {h}: 2048 is enough for anything that does not fill the screen'); (w & (w - 1) or h & (h - 1)) and look.append(f'{im.get("name", "a picture")} is {w} x {h}: sides that are powers of two make small copies cheap')
    t['bytes_a_corner'] = round(bytes_ / max(1, t['corners']), 1); t['pictures'] = round(t['pictures'], 1); t['file_mb'] = round(t['file_mb'], 2); return t, sorted(top, reverse=True), waste, sum(v - 1 for v in same.values()), look
WORD = dict(triangles='triangles in the view', corners='corners on the chip', calls='draw calls, copies together', calls_apart='draw calls, each copy alone', materials='materials', clear='see-through materials', pictures='MB of pictures, a quarter once packed', bytes_a_corner='bytes a corner', bones='bones in the largest rig', lamps='lamps', file_mb='MB to load', files='files')
def frames(p): a = np.array([float(x) for x in re.findall(r'[\d.]+', open(p).read())]); m = float(np.median(a)); return dict(middle=round(m, 2), slow=round(float(np.percentile(a, 99)), 2), stutters=int((a > max(m * 2, m + 8)).sum()), frames=len(a))

def main(a):
    if not a: sys.exit(__doc__)
    if a[0] == 'frames':
        x, y = frames(a[1]), frames(a[2]); worse = y['middle'] > x['middle'] * 1.03 or y['slow'] > x['slow'] * 1.05 or y['stutters'] > x['stutters'] + 1
        for k, w in (('middle', 'ms, the usual frame'), ('slow', 'ms, the slowest in a hundred'), ('stutters', 'stutters one can feel')): print(f'  {w:32}{x[k]:>9} -> {y[k]}')
        print(f'  {1000 / x["middle"]:.0f} -> {1000 / y["middle"]:.0f} pictures a second.  ' + ('SLOWER: take the last change back, or pay for it somewhere else' if worse else 'not slower')); return int(worse)
    if len(a) > 1 and os.path.exists(a[1]):
        (x, *_), (y, top, *_) = price(a[0]), price(a[1]); bad = []
        for k, w in WORD.items():
            if not x[k] and not y[k]: continue
            c = (y[k] - x[k]) / x[k] if x[k] else 1.0; heavy = c > .05 and k not in ('files', 'calls_apart', 'corners') and y[k] - x[k] > (1 if k != 'file_mb' else .2); bad += [w] * heavy; print(f'  {"HEAVIER" if heavy else "lighter" if c < -.05 else "same   "}  {w:40}{x[k]:>12,} -> {y[k]:,}')
        print(f'\n  {len(bad)} got heavier: {", ".join(bad)}. Largest now: ' + ', '.join(f'{n} ({t:,})' for t, n, *_ in top[:3]) if bad else '\n  nothing got heavier'); return int(bool(bad))
    kind = a[1] if len(a) > 1 else 'web'; B = BUDGET[kind]; t, top, waste, same, look = price(a[0]); [print(f'  {t[k]:>12,}  {w}') for k, w in WORD.items() if t[k]]; print(f'\n  held against one whole view on {kind}:'); over = [k for k in B if t[k] > B[k]]; [print(f'  {"OVER" if k in over else "ok  "}  {WORD[k]}: {t[k] / B[k]:.0%} of {B[k]:,.0f}') for k in B]; print('\n  where the triangles are: ' + ', '.join(f'{n} {t_:,}' + (f' ({m} x {o:,})' if m > 1 else '') for t_, n, o, m, _ in top[:5]))
    waste and look.insert(0, f'{waste} meshes are the same shape as another: share one mesh, the chip then draws them together'); same and look.insert(0, f'{same} materials are the same as another: one is enough'); t['clear'] and look.append(f'{t["clear"]} materials are see-through: for leaves, fences and hair cut out instead, glass alone may stay'); t['bytes_a_corner'] > 48 and look.append(f'{t["bytes_a_corner"]} bytes a corner: colors as bytes, one net where two are not needed'); t['lamps'] > 4 and look.append(f'{t["lamps"]} lamps: one sun, bake the rest'); dense = [n for t_, n, o, m, r in top if o > 1500 and r > 0 and o / max(r, .3) > 25000]; dense and look.append(f'very dense for their size: {", ".join(dense[:4])}'); [print('  look   ' + s) for s in look]; return int(bool(over))
if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
