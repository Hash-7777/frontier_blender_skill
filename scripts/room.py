#!/usr/bin/env python3
# Made by Seif Hashish.
"""Room on the disk during a long render. A night must never stop because one picture could not be saved.

  python3 room.py 5 frames/full/*          until 5 GB are free, the oldest finished pictures become JPEG, a third of the size and the same to the eye
  python3 room.py all frames/full/*        every finished picture
  python3 room.py whole frames/full/*      names every picture that was cut off half way, and changes nothing

Every new file is read back before the old one goes. A picture younger than two minutes is left alone, somebody may still be writing it. Pictures with
more than 8 bits, or with something to see through, are left as they are. scripts/render_film.py does this by itself when less than 3 GB are free, and
joins PNG and JPEG alike."""
import glob, os, shutil, sys, time
from concurrent.futures import ThreadPoolExecutor
free = lambda p='.': shutil.disk_usage(p).free / 1e9
def whole(p):
    from PIL import Image
    try: Image.open(p).load(); return True
    except (OSError, SyntaxError): return False
def shrink(p, quality=98):
    """One picture. True when it is smaller now; a picture that cannot be read, or would lose something, stays."""
    from PIL import Image
    q = os.path.splitext(p)[0] + '.jpg'; tmp = q + '.tmp'
    try:
        im = Image.open(p); im.load()
        if im.mode not in ('RGB', 'RGBA') or (im.mode == 'RGBA' and im.getextrema()[3][0] < 255) or open(p, 'rb').read(25)[24] > 8: return False
        im = im.convert('RGB'); t = os.path.getmtime(p); im.save(tmp, 'JPEG', quality=quality, subsampling=0); back = Image.open(tmp); back.load()
        if back.size != im.size or os.path.getsize(tmp) >= os.path.getsize(p): os.remove(tmp); return False
        os.utime(tmp, (t, t)); os.replace(tmp, q); os.remove(p); return True
    except (OSError, SyntaxError):
        os.path.exists(tmp) and os.remove(tmp); return False
def make(folders, want=None, rest=120, lanes=3):
    """want: how many GB shall be free, None for every picture. Returns how many became smaller."""
    def age(p):
        try: return os.path.getmtime(p)
        except OSError: return 0
    now = time.time(); L = sorted((t, p) for d in folders for p in glob.glob(os.path.join(d, '*.png')) if '.part' not in p for t in [age(p)] if t and now - t > rest); n = 0
    with ThreadPoolExecutor(lanes) as many:
        for i in range(0, len(L), 24):
            if want is not None and free(folders[0]) >= want: break
            n += sum(many.map(shrink, [p for _, p in L[i:i + 24]]))
    return n
if __name__ == '__main__':
    a = sys.argv[1:]; D = [d for d in a[1:] if os.path.isdir(d)]
    if len(a) < 2 or not D: sys.exit(__doc__)
    if a[0] == 'whole':
        L = sorted(p for d in D for e in ('png', 'jpg') for p in glob.glob(f'{d}/*.{e}'))
        with ThreadPoolExecutor(4) as many: bad = [p for p, g in zip(L, many.map(whole, L)) if not g]
        print('\n'.join(bad + [f'{len(L)} pictures, {len(bad)} cut off'])); sys.exit(1 if bad else 0)
    n = make(D, None if a[0] == 'all' else float(a[0])); print(f'{n} pictures made smaller, {free(D[0]):.1f} GB free')
