#!/usr/bin/env python3
# Made by Seif Hashish.
"""The next place, seen through the open door of this one.

  python3 through.py A B early OUT        A, B: folders with 0001.png on, one for each place; OUT gets A with B in its doorway

B was drawn `early` pictures sooner than he steps into it. The masks lie in A as door-0001.png (doors.masks). A picture without one stays as it is."""
import os, sys, glob; import numpy as np; from PIL import Image

def main(a):
    if len(a) != 4: print(__doc__); return 2
    A, B, early, out = a[0], a[1], int(a[2]), a[3]; F = sorted(glob.glob(A + '/[0-9]*.png')); n = len(F); os.makedirs(out, exist_ok=True); seen = 0; rd = lambda p, how='RGB': np.asarray(Image.open(p).convert(how), 'f4')
    if not F: print('no pictures in', A); return 1
    for i, p in enumerate(F):
        im = rd(p); k = os.path.join(A, 'door-' + os.path.basename(p)); q = os.path.join(B, f'{early - (n - 1 - i):04d}.png')
        if os.path.exists(k) and os.path.exists(q): m = rd(k, 'L')[..., None] / 255; im = im * (1 - m) + rd(q) * m; seen += 1
        Image.fromarray((im + .5).clip(0, 255).astype('u1')).save(os.path.join(out, os.path.basename(p)))
    print(f'{n} pictures, the next place shows in {seen}. Go on with picture {early + 1} of {B}'); return 0
if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
