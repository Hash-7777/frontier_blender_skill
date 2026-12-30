#!/usr/bin/env python3
# Made by Seif Hashish.
"""Two pictures an old house is made of, drawn by numbers, no photograph needed. blender/oldwood.py lays them on things.

  python3 scripts/old_pictures.py wood    cache/old        wood.png, wood-d.png    a wide board, .5 m by 1.5 m, 4 dots to the millimeter
  python3 scripts/old_pictures.py damask  cache/old        damask.png              one drop of printed wallpaper, .53 m by .66 m
     SEED=3 before it: another tree, another print

wood: rings cut at a slant make flames, every ring is soft first and hard last, pores stand in the soft part, rays cross them; over it a hundred years of varnish: crazed,
scratched, worn through. damask: leaves that grow in pairs out of a stem, printed with a block: crisp edges, thin ink where the block was dry.
The second file holds height, shine and cracks. Needs numpy, scipy and pillow."""
import os, sys, math, numpy as np; from PIL import Image, ImageDraw, ImageFilter; from scipy.ndimage import gaussian_filter as G, gaussian_filter1d as G1, zoom, map_coordinates; from scipy.spatial import cKDTree
OUT = 'cache/old'; R = np.random.default_rng(int(os.environ.get('SEED', 8))); nz = lambda x: (x - x.mean()) / (x.std() + 1e-9); st = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
def soft(h, w, cy, cx, oct_=4, seed=1):          # cloud noise with cx by cy lumps in the picture
    r = np.random.default_rng(seed); o = np.zeros((h, w), 'f4'); a = 1.0
    for k in range(oct_): g = r.standard_normal((int(cy * 2 ** k) + 4, int(cx * 2 ** k) + 4)).astype('f4'); yy = np.linspace(1, g.shape[0] - 3, h, dtype='f4'); xx = np.linspace(1, g.shape[1] - 3, w, dtype='f4'); t = map_coordinates(g, np.stack(np.meshgrid(np.arange(g.shape[0]), xx, indexing='ij')), order=3); o += a * map_coordinates(t, np.stack(np.meshgrid(yy, np.arange(w), indexing='ij')), order=1).astype('f4'); a *= .55
    return nz(o).astype('f4')
def wood(w=2048, h=6144):
    X = (np.arange(w, dtype='f4') / w * .5)[None]; Y = (np.arange(h, dtype='f4') / h * 1.5)[:, None]
    wob = soft(h, w, 5, 2.2, 3, 2) * .0075 + soft(h, w, 22, 5, 3, 3) * .0016; deep = .012 + .055 * (Y - .55) ** 2 + .010 * np.sin(Y * 4.1 + .6); d = np.sqrt((X - .215 + wob) ** 2 + (deep + soft(h, w, 7, 1.6, 2, 4) * .003) ** 2)
    kn = [(.33, .41, .013), (.09, 1.13, .010), (.41, 1.27, .006)]          # knots: the rings go round them
    for x0, y0, r0 in kn: q = np.sqrt((X - x0) ** 2 + ((Y - y0) * .55) ** 2); d = d + .020 * np.exp(-(q / (r0 * 2.3)) ** 2)
    n1 = np.cumsum(np.clip(R.normal(1, .38, 260), .35, 2.2)) * .0031; ring = np.interp(d, n1, np.arange(260)).astype('f4'); f = ring % 1.0; late = np.clip(f, 0, 1) ** 2.6 * (1 - st(f, .955, 1.0)); yr = R.uniform(.45, 1.0, 262).astype('f4')[ring.astype(int)]; late = late * yr
    fib = nz(G1(G1(R.standard_normal((h, w)).astype('f4'), 55, 0), .7, 1)); fib2 = nz(G1(G1(R.standard_normal((h, w)).astype('f4'), 230, 0), 2.2, 1)); s_ = R.random((h, w)).astype('f4'); po = (s_ > .9962 - .0045 * (1 - st(f, .1, .55))).astype('f4'); po = np.clip(G1(G1(po, 15, 0), .75, 1) * 26, 0, 1); ray = np.clip(G1(G1((R.random((h, w)) > .9993).astype('f4'), 4, 0), 9, 1) * 60, 0, 1)
    knot = np.zeros((h, w), 'f4')
    for x0, y0, r0 in kn: q = np.sqrt((X - x0) ** 2 + ((Y - y0) * .8) ** 2) / r0; knot = np.maximum(knot, 1 - st(q + .12 * wob * 100, .55, 1.15))
    tone = soft(h, w, 4, 3, 4, 7); a, b, c, e = (np.array(q, 'f4') / 255 for q in ((124, 80, 46), (52, 29, 15), (22, 12, 7), (150, 104, 64)))
    C = a[None, None] * (1 + .16 * fib[..., None].clip(-2, 2) + .11 * fib2[..., None].clip(-2, 2) + .10 * tone[..., None]); mix = lambda C, k, q: C * (1 - k[..., None]) + q * k[..., None]
    C = mix(C, late * .80, b); C = mix(C, po * .78, c); C = mix(C, ray * .22, e); C = mix(C, knot * .85, c * 1.3)
    # ---- varnish: amber, thick in clouds, crazed into small scales; it has gone in places
    thick = st(soft(h, w, 9, 4, 5, 11), -1.2, 1.4); hw, hh = w // 2, h // 2; P = np.stack([R.uniform(0, hh, 15000), R.uniform(0, hw, 15000)], 1); gy, gx = np.mgrid[0:hh, 0:hw].astype('f4'); wx = G(R.standard_normal((hh, hw)), 5) * 26; t = cKDTree(P * [.55, 1]); dd, _ = t.query(np.stack([(gy + wx) * .55, gx + wx.T.reshape(-1)[:hh * hw].reshape(hh, hw) * .6], -1).reshape(-1, 2), k=2, workers=2); cr = 1 - st((dd[:, 1] - dd[:, 0]).reshape(hh, hw), .15, 1.5); craze = zoom(cr.astype('f4'), 2, order=1) * st(soft(h, w, 8, 4, 4, 13), -.25, .75)
    worn = st(soft(h, w, 7, 4, 6, 17) + .25 * fib + .2 * late, 1.55, 2.0); sc = Image.new('L', (w, h), 0); D = ImageDraw.Draw(sc)
    for _ in range(330): x, y = R.uniform(0, w), R.uniform(0, h); an = R.normal(math.pi / 2, .5); l = R.exponential(120) + 14; cv = R.normal(0, .15); D.line([(x + l * u * math.cos(an + cv * u), y + l * u * math.sin(an + cv * u)) for u in np.linspace(0, 1, 7)], fill=int(R.uniform(60, 230)), width=1 if R.random() < .8 else 2)
    for _ in range(46): x, y = R.uniform(0, w), R.uniform(0, h); r_ = R.uniform(1.6, 3.4); D.ellipse((x - r_, y - r_, x + r_, y + r_), fill=1)
    sc = np.asarray(sc.filter(ImageFilter.GaussianBlur(.6)), 'f4') / 255; hole = np.zeros((h, w), 'f4')
    for _ in range(60): x, y = int(R.uniform(8, w - 8)), int(R.uniform(8, h - 8)); r_ = R.uniform(2.2, 4.2); yy, xx = np.mgrid[-7:8, -7:8]; hole[y - 7:y + 8, x - 7:x + 8] = np.maximum(hole[y - 7:y + 8, x - 7:x + 8], (np.hypot(xx, yy) < r_)[:min(15, h - y + 7), :min(15, w - x + 7)])
    C = C * (1 - thick[..., None] * np.array([.38, .47, .58], 'f4')); C = mix(C, craze * .62, np.array([.035, .020, .012], 'f4')); raw = np.array([104, 80, 56], 'f4') / 255 * (1 + .20 * fib[..., None] - .45 * po[..., None] - .30 * late[..., None]); C = C * (1 - worn[..., None] * .78) + raw * worn[..., None] * .78; C = mix(C, sc * .42, np.array([.52, .40, .27], 'f4')); C = mix(C, hole, np.array([.01, .006, .004], 'f4'))
    H = .55 - .22 * po - .10 * (1 - late) * .5 + .045 * fib.clip(-2, 2) - .20 * craze - .30 * sc - .5 * hole - .10 * worn + .05 * late; Q = .40 + .16 * (1 - thick) + .10 * craze + .34 * worn + .10 * po + .22 * sc + .05 * fib.clip(-2, 2)
    Image.fromarray((np.clip(C, 0, 1) * 255).astype('u1')).save(OUT + '/wood.png', compress_level=3); Image.fromarray((np.clip(np.stack([H, Q, craze], -1), 0, 1) * 255).astype('u1')).save(OUT + '/wood-d.png', compress_level=3); print('wood', C.mean((0, 1)) * 255)
def leaf(D, x, y, an, L, Wd, curl, lobes, S, vein=True, fill=255):          # an acanthus leaf: a bent spine, lobes that lean forward, a cut vein
    n = 44; u = np.linspace(0, 1, n); a = an + curl * u ** 1.3; px = x + np.cumsum(np.cos(a)) * L / n; py = y + np.cumsum(np.sin(a)) * L / n; nx, ny = -np.sin(a), np.cos(a); e = np.sin(np.pi * np.clip(u * .97 + .03, 0, 1) ** .72) ** .9; lb = .68 + .32 * np.abs(np.sin(np.pi * lobes * u ** .9)) ** .6; w = Wd * e * lb; f = L * .05 * np.abs(np.sin(np.pi * lobes * u ** .9))
    A = [(px[i] + nx[i] * w[i] + np.cos(a[i]) * f[i], py[i] + ny[i] * w[i] + np.sin(a[i]) * f[i]) for i in range(n)]; B = [(px[i] - nx[i] * w[i] + np.cos(a[i]) * f[i], py[i] - ny[i] * w[i] + np.sin(a[i]) * f[i]) for i in range(n)][::-1]; D.polygon([(p * S, q * S) for p, q in A + B], fill=fill)
    if vein:
        k = int(n * .84); D.line([(px[i] * S, py[i] * S) for i in range(2, k)], fill=0, width=max(1, int(Wd * .13 * S)))
        for j in range(1, lobes): i = int(n * (j / lobes) ** 1.1 * .9); [D.line([(px[i] * S, py[i] * S), ((px[i] + sg * nx[i] * w[i] * .72 + np.cos(a[i]) * L * .085) * S, (py[i] + sg * ny[i] * w[i] * .72 + np.sin(a[i]) * L * .085) * S)], fill=0, width=max(1, int(Wd * .075 * S))) for sg in (-1, 1)]
def damask(w=2048, h=2560):
    S = 2; W2, H2 = w // 2, h; im = Image.new('L', (w * S, h * S), 0)
    def motif(cx, cy, k):          # one palmette in its pointed frame, drawn on one half and mirrored
        m = Image.new('L', (w * S, h * S), 0); D = ImageDraw.Draw(m); c = w / 2; b = h / 2; P = lambda *a, **q: leaf(D, *a, S, **q); up = -math.pi / 2
        T = np.linspace(0, 1, 90); fx = c + 418 * np.sin(np.pi * T) ** .82 * (1 + .06 * np.cos(4 * np.pi * T)); fy = b + 640 - 1280 * T; [D.line([(x * S, y * S) for x, y in zip(fx + o, fy)], fill=255, width=int(wd * S), joint='curve') for o, wd in ((0, 17), (-30, 5))]          # the frame: a ribbon and a thread
        for i in range(6, 86, 8): a_ = math.atan2(fy[i + 1] - fy[i - 1], fx[i + 1] - fx[i - 1]); P(fx[i], fy[i], a_ - .75, 118, 25, -.9, 4); P(fx[i], fy[i], a_ + .75, 92, 20, .9, 3); D.ellipse([(fx[i] - 9) * S, (fy[i] - 9) * S, (fx[i] + 9) * S, (fy[i] + 9) * S], fill=255)
        for j, (a_, l, wd, cu) in enumerate(((.16, 330, 46, .22), (.46, 318, 52, .42), (.80, 288, 54, .62), (1.18, 246, 50, .86), (1.60, 200, 44, 1.15), (2.05, 158, 36, 1.45))): P(c + 6 + 5 * j, b + 60 + 9 * j, up + a_, l, wd, cu, 6 - j // 2)          # the fan
        for a_, l, wd, cu, y0 in ((2.55, 210, 34, -1.2, 120), (2.85, 250, 30, -.8, 170), (.95, 170, 28, 1.7, 215), (2.2, 130, 24, -1.9, 330), (2.7, 150, 22, -1.2, 395)): P(c + 8, b + y0, up + a_, l, wd, cu, 4)          # what hangs under it
        for q0, rr, y0 in ((0, 70, 235), (.4, 44, 352)):          # volutes
            t = np.linspace(0, 4.1 * math.pi, 140); r_ = rr * (1 - t / (4.6 * math.pi)); D.line([((c + 122 - 30 * q0 + r_[i] * math.cos(t[i] + 2.6)) * S, (b + y0 + r_[i] * math.sin(t[i] + 2.6)) * S) for i in range(140)], fill=255, width=int(13 * S * (1 - .3 * q0)), joint='curve')
        P(c, b + 40, up, 300, 40, 0, 7); D.rounded_rectangle([(c - 5) * S, (b + 60) * S, (c + 5) * S, (b + 520) * S], 5 * S, fill=255); [D.ellipse([(c - r_) * S, (b + y_ - r_) * S, (c + r_) * S, (b + y_ + r_) * S], fill=255) for y_, r_ in ((66, 30), (120, 17), (-352, 15), (-398, 10), (-430, 6))]; D.ellipse([(c - 14) * S, (b + 52) * S, (c + 14) * S, (b + 80) * S], fill=0)
        a = np.asarray(m); a = np.where(np.arange(w * S)[None] >= w * S // 2, a, a[:, ::-1]); K_ = 1.72; cw, ch = int(w * S / K_ / 2), int(h * S / K_ / 2); a = np.asarray(Image.fromarray(a[h * S // 2 - ch:h * S // 2 + ch, w * S // 2 - cw:w * S // 2 + cw]).resize((w * S, h * S), Image.BICUBIC)); a = np.roll(a, (int(cy * S), int(cx * S)), (0, 1)); return a          # as large as an old block: a hand and a half wide
    A = motif(0, 0, 0); g_ = np.maximum(A, motif(w / 2, h / 2, 1))          # half drop: the next row stands in the gaps
    M = np.asarray(Image.fromarray(g_).resize((w, h), Image.LANCZOS), 'f4') / 255; r = R.standard_normal((h, w)).astype('f4'); fine = nz(G(r, .9, mode='wrap')); mid = nz(G(r, 7, mode='wrap')); bigg = nz(G(r, 60, mode='wrap'))
    ink = M * (1 - .75 * st(fine * .55 + mid * .55 + bigg * .5, 1.15, 1.9)); edge = np.clip(G(M, 1.2, mode='wrap') - G(M, 5, mode='wrap'), 0, 1); relief = np.clip(G(M, 2.0, mode='wrap') * .75 + .12 * fine.clip(-2, 2) * M + .10, 0, 1)
    strie = nz(G1(G1(R.standard_normal((h, w)).astype('f4'), 160, 0, mode='wrap'), .8, 1, mode='wrap')) * .5 + .28 * nz(G1(G1(R.standard_normal((h, w)).astype('f4'), .8, 0, mode='wrap'), 40, 1, mode='wrap')) + .35 * fine
    Image.fromarray((np.clip(np.stack([np.clip(ink + edge * .3 * M, 0, 1), relief, .5 + .16 * strie], -1), 0, 1) * 255).astype('u1')).save(OUT + '/damask.png', compress_level=3); print('damask covers', round(float(M.mean()), 2))
if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] not in ('wood', 'damask'): sys.exit(__doc__)
    OUT = sys.argv[2] if len(sys.argv) > 2 else OUT; os.makedirs(OUT, exist_ok=True); globals()[sys.argv[1]](); print('in', OUT)
