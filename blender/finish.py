# Made by Seif Hashish.
"""What happens to a picture after it is drawn. Every picture is an array of height x width x 3, 0 to 1.
  film(a, n)        glow round the brightest places, a print's curve, darker corners, a breath of grain (n: number of the picture)
  turned(a, dyaw, dpitch, lens)      the head turned by so many degrees during this picture: it smears along the turn, and flying lights get a little darker
  change(a, b, q)   one matter runs over the other from the middle outward, q 0 to 1, with a thin bright edge
  lids(a, open)     seen through his own eyelids, 0 shut, 1 open;   daylight(a, seconds since he woke)     gray and too bright first, then color
  phone(a)          a rough lifted so that a phone can show it"""
import math, numpy as np
from PIL import Image, ImageFilter
sst = lambda t, a, b: (lambda x: x * x * (3 - 2 * x))(max(0.0, min(1.0, (t - a) / (b - a)))); _pic = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')); _g = {}
def grid(a):
    h, w = a.shape[:2]
    if (h, w) not in _g: Y, X = np.mgrid[0:h, 0:w].astype('f4'); _g[h, w] = (X / w - .5, Y / h - .5, np.asarray(Image.fromarray((np.random.default_rng(5).random((27, 48)) * 255).astype('u1')).resize((w, h), Image.BICUBIC), 'f4') / 255)
    return _g[h, w]
def film(a, n=0, glow=1.0, corners=.22, grain=.0085):
    x = np.clip(np.asarray(a, 'f4'), 0, 1); h, w = x.shape[:2]; l = x.max(2); hot = _pic(np.clip((l - .62) / .38, 0, 1)[..., None] * x); g1 = np.asarray(hot.filter(ImageFilter.GaussianBlur(w * .006)), 'f4') / 255; g2 = np.asarray(hot.resize((w // 4, h // 4)).filter(ImageFilter.GaussianBlur(w * .007)).resize((w, h), Image.BILINEAR), 'f4') / 255
    x = 1 - (1 - x) * (1 - .16 * glow * g1) * (1 - .20 * glow * g2 * np.array((1.0, .82, .66), 'f4')); x = np.clip(x, 0, 1); x = x * .84 + .16 * x * x * (3 - 2 * x); X, Y, _ = grid(x); x = x * (1 - corners * np.clip((X ** 2 * 1.5 + Y ** 2 * 1.2) * 1.9, 0, 1) ** 1.3)[..., None]
    return np.clip(x + (grain * np.random.default_rng(900 + n).standard_normal((h, w)).astype('f4') * (1 - .6 * l))[..., None], 0, 1)
def smear(q, dx, dy):
    """Copies one whole pixel apart along the turn: a coarse pass, then a fine one that fills its gaps. Copies farther apart show as ridges at full size, copies at parts of a pixel as double lines."""
    h, w = q.shape[:2]; flat = abs(dx) >= abs(dy); A, B = (dx, dy) if flat else (dy, dx); L = max(2, int(round(abs(A)))); m = max(1, int(round(math.sqrt(L)))); n = max(1, int(round(L / m))); X, Y = np.arange(w), np.arange(h)
    for count, step in ((n, m), (m, 1)):
        if count < 2: continue
        o = np.zeros_like(q)
        for k in range(count): u = k * step - (count * step) // 2; v = int(round(u * B / A)); i, j = (u, v) if flat else (v, u); o += q[np.clip(Y + j, 0, h - 1)][:, np.clip(X + i, 0, w - 1)]
        q = o / count
    return q
def turned(a, dyaw, dpitch=0.0, lens=20):
    h, w = a.shape[:2]; fx = lens / 36 * w; dx, dy = math.radians(dyaw) * fx * .62, math.radians(dpitch) * fx * .62; ln = math.hypot(dx, dy)
    if ln < w / 240: return a
    return np.sqrt(np.maximum(smear(np.asarray(a, 'f4') ** 2, dx, dy), 0)) * (1 - .34 * min(1, max(0, math.hypot(dyaw, dpitch) - 4) / 18))
def change(a, b, q, line=(1.0, .92, .80), out=False):
    if q <= 0: return a
    if q >= 1: return b
    X, Y, B = grid(a); r = np.sqrt((X * 1.25) ** 2 + (Y * .9) ** 2) / .82 + (B - .5) * .22; r = 1 - r if out else r; x = (q * 1.35 - .12 - r) / .02; m = np.clip(x, 0, 1)[..., None]; return a * (1 - m) + b * m + np.exp(-((x - .2) / 1.1) ** 2)[..., None] * np.array(line, 'f4') * .55
def lids(a, o, warm=1.0):
    if o >= .999: return a
    X, Y, _ = grid(a); top = -.62 + (1 - o) * .66 + .16 * (X * 2) ** 2 * (1 - o); bot = .62 - (1 - o) * .54 - .12 * (X * 2) ** 2 * (1 - o); sf = .035 + .05 * (1 - o); m = np.clip((Y - top) / sf, 0, 1) * np.clip((bot - Y) / sf, 0, 1); m = (m * m * (3 - 2 * m))[..., None]; return a * m + (1 - m) * np.array([.085, .030, .018], 'f4') * np.exp(-(X ** 2 * 3 + (Y - .05) ** 2 * 5))[..., None] * warm
def daylight(a, t):
    c, b = sst(t, .2, 1.9), 1 - sst(t, 0, 1.6); g = a @ np.array([.3, .59, .11], 'f4'); a = a * c + g[..., None] * (1 - c); a = 1 - (1 - np.clip(a, 0, 1)) ** (1 + 1.6 * b); s = 1 - sst(t, .05, 1.2); return a if s < .03 else np.asarray(_pic(a).filter(ImageFilter.GaussianBlur(s * a.shape[1] / 70)), 'f4') / 255
def phone(a): X, Y, _ = grid(a); a = np.clip(a, 0, 1) ** .86; g = (a @ np.array([.3, .59, .11], 'f4'))[..., None]; return (g + (a - g) * .92) * (1 - .22 * np.clip((X ** 2 + Y ** 2) * 2.2 - .25, 0, 1))[..., None]
