#!/usr/bin/env python3
# Made by Seif Hashish.
"""Color as a decision: a look is a handful of numbers, and the same look works in a film, in an editor and in a game.

  python3 grade.py read shot.png                        what is wrong with the light of a picture, before any look: burnt, drowned, flat, a cast, too loud
  python3 grade.py show shot.png looks.jpg              the picture in every look, side by side
  python3 grade.py use evening shot.png out.png [.8]    one picture. The last number: how much of it
  python3 grade.py make evening out/evening             evening.cube (33 steps, for editors) and evening.png (32 slices beside each other, red to the right, green down: for a game's shader)
  python3 grade.py match shot.png still.png out/like    the shot takes on the light of the other picture, and the way there is written as a table too

A look comes last, after the light is right. It costs a game one read of a small picture, whatever is in it."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw

W = np.array((.2126, .7152, .0722)); lin = lambda c: np.where(c <= .04045, c / 12.92, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
# light: stops. warm, green: white. hard: contrast about the middle. toe: how far black is lifted. roof: where whites begin to bend. dark, bright: the colors of shadows and lights, and how much. rich: how colorful; deep: strong colors get darker, as on film. hues: (angle, width, turned by, richer by, lighter by): 25 skin, 100 leaves, 230 sky
LOOKS = dict(
 clean=dict(hard=.10, roof=.86, deep=.10),
 noon=dict(warm=.10, hard=.20, toe=.012, dark=((.42, .50, .60), .05), bright=((.56, .51, .42), .05), rich=1.04, deep=.22, hues=((100, 45, -9, .86, -.02), (230, 40, -5, 1.05, -.03))),
 evening=dict(warm=.26, hard=.22, toe=.018, dark=((.36, .46, .62), .12), bright=((.66, .50, .32), .13), rich=1.06, deep=.30, hues=((100, 45, -16, .80, -.03), (230, 45, -10, .85, 0))),
 overcast=dict(warm=-.10, hard=.12, toe=.025, dark=((.42, .51, .57), .10), bright=((.52, .52, .49), .05), rich=.82, deep=.18, hues=((100, 45, 4, .80, -.02),)),
 rain=dict(light=-.10, warm=-.18, green=.02, hard=.26, toe=.022, dark=((.34, .52, .60), .16), bright=((.58, .52, .42), .08), rich=.78, deep=.30, hues=((25, 25, 0, 1.22, 0), (100, 45, 10, .72, -.05))),
 night=dict(light=-.25, warm=-.30, hard=.30, toe=.010, dark=((.30, .44, .70), .20), bright=((.64, .52, .36), .12), rich=.80, deep=.30, hues=((40, 35, 0, 1.35, .02), (100, 45, 25, .60, -.05))),
 dread=dict(light=-.08, warm=-.05, green=.05, hard=.38, toe=.006, dark=((.36, .54, .50), .16), bright=((.60, .54, .38), .12), rich=.66, deep=.45, hues=((8, 20, 0, 1.45, -.04),)),
 film=dict(warm=.08, hard=.26, toe=.032, roof=.72, dark=((.38, .52, .56), .11), bright=((.60, .52, .40), .09), rich=.96, deep=.42, hues=((100, 45, -8, .78, -.03), (230, 45, -12, .90, -.02))))
def apply(a, look, much=1.0):
    """a: a picture from 0 to 1 as it is seen. look: a name, a dict, or a function."""
    a = np.asarray(a, 'f8')[..., :3]
    if callable(look): return a + (look(a) - a) * much
    q = dict(light=0, warm=0, green=0, hard=0, toe=0, roof=.80, dark=None, bright=None, rich=1, deep=0, hues=()); q.update(LOOKS[look] if isinstance(look, str) else look); t, g = q['warm'], q['green']; x = lin(a) * 2 ** q['light'] * np.array((1 + .16 * t, 1 + .10 * g, 1 - .20 * t)); x = x * ((x @ W + 1e-6) / ((lin(a) * 2 ** q['light'] * np.array((1 + .16 * t, 1 + .10 * g, 1 - .20 * t)) @ W) + 1e-6))[..., None]; v = srgb(x)
    p = .42; h = q['hard']; k = np.clip(v, 0, 1.5); v = np.where(k < p, p * (np.maximum(k, 1e-6) / p) ** (1 + h), 1 - (1 - p) * (np.maximum(1 - k, 0) / (1 - p)) ** (1 + h * .8)); r = q['roof']; v = np.where(v > r, r + (1 - r) * np.tanh((v - r) / (1 - r)) / np.tanh(1.0), v); v = q['toe'] + v * (1 - q['toe'])
    y = (v @ W)[..., None]; c = v - y; cb, cr = c[..., 2] * .539 / .9278, c[..., 0] * .635 / .7874; hue = np.degrees(np.arctan2(1.732 * (v[..., 1] - v[..., 2]), 2 * v[..., 0] - v[..., 1] - v[..., 2])) % 360; sat = np.abs(c).max(-1)
    for at, wide, turn, more, up in q['hues']: w = np.exp(-(((hue - at + 180) % 360 - 180) / wide) ** 2) * np.clip(sat / .05, 0, 1); th = np.radians(turn) * w; axis = np.ones(3) / 3 ** .5; m = c.mean(-1, keepdims=True); d = c - m; d = d * np.cos(th)[..., None] + np.cross(axis, d) * np.sin(th)[..., None]; c = (d + m) * (1 + (more - 1) * w)[..., None]; y = y + (up * w * np.clip(sat * 4, 0, 1))[..., None]
    sat = np.abs(c).max(-1, keepdims=True); c = c * (1 + (q['rich'] - 1) * (1 if q['rich'] < 1 else np.clip(1.3 - sat * 2, 0, 1))); y = y * (1 - q['deep'] * np.clip(sat - .06, 0, .6)); v = y + c
    for key, w in (('dark', (1 - np.clip(y, 0, 1)) ** 2.2), ('bright', np.clip(y, 0, 1) ** 1.6)):
        if q[key]: e = np.array(q[key][0]); v = v + (e - e @ W) * q[key][1] * w * 1.6 * np.clip(y * 6, 0, 1)
    return np.clip(a + (np.clip(v, 0, 1) - a) * much, 0, 1)
def table(look, n=33): s = np.linspace(0, 1, n); b, g, r = np.meshgrid(s, s, s, indexing='ij'); return apply(np.stack([r, g, b], -1), look)          # [blue][green][red]
def through(a, T): n = len(T) - 1; q = np.clip(np.asarray(a, 'f8')[..., :3], 0, 1) * n; i = np.minimum(q.astype(int), n - 1); f = q - i; return sum(T[i[..., 2] + z, i[..., 1] + y, i[..., 0] + x] * ((f[..., 0] if x else 1 - f[..., 0]) * (f[..., 1] if y else 1 - f[..., 1]) * (f[..., 2] if z else 1 - f[..., 2]))[..., None] for x in (0, 1) for y in (0, 1) for z in (0, 1))
def make(look, path, name=None):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True); T = table(look, 33); open(path + '.cube', 'w').write(f'TITLE "{name or (look if isinstance(look, str) else os.path.basename(path))}"\nLUT_3D_SIZE 33\nDOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n' + '\n'.join('%.6f %.6f %.6f' % tuple(c) for c in T.reshape(-1, 3)) + '\n'); Image.fromarray((np.concatenate(list(table(look, 32)), 1) * 255 + .5).astype('u1')).save(path + '.png'); return path + '.cube', path + '.png'
def read(a):
    """The light of a picture in numbers, and what a printer would say."""
    a = np.asarray(a, 'f8')[..., :3]; y = lin(a) @ W; v = srgb(y); lo, mid, hi = np.percentile(v, (2, 50, 98)); burnt, drowned = float((a.min(-1) > .985).mean()), float((v < .03).mean()); q = a - a.mean(-1, keepdims=True); gray = np.abs(q).max(-1) < .07; cast = q[gray & (v > .15) & (v < .9)].mean(0) if (gray & (v > .15) & (v < .9)).mean() > .02 else np.zeros(3); loud = float((np.ptp(a, axis=-1) > .72).mean()); f = dict(black=round(float(lo), 3), middle=round(float(mid), 3), white=round(float(hi), 3), burnt=round(burnt, 4), drowned=round(drowned, 3), cast=[round(float(c), 3) for c in cast], loud=round(loud, 3)); bad = []
    burnt > .004 and bad.append(f'{burnt:.1%} is burnt out: less light or a softer roof, a look cannot bring it back'); drowned > .22 and bad.append(f'{drowned:.0%} has drowned in black: give the dark a place in it'); hi - lo < .48 and bad.append(f'flat: from {lo:.2f} to {hi:.2f}. A stronger sun, or less haze'); mid > .66 and bad.append(f'pale: half of it is over {mid:.2f}. Less exposure first, then darker paint, then less haze'); mid < .13 and bad.append('too dark for a phone: lift the subject, not the room'); np.ptp(cast) > .045 and bad.append(f'the grays lean to {("red", "green", "blue")[int(np.argmax(cast))]}'); loud > .03 and bad.append(f'{loud:.0%} is as loud as a sign: real paint and flowers stay under it'); return f, bad
def match(a, b, much=.85):
    """The way from the light of a to the light of b: brightness by its spread, color in shadows, middle and lights apart. Never more than an eye believes."""
    P = np.array(((.2126, .7152, .0722), (.5, -.5, 0), (.25, .25, -.5))); I = np.linalg.inv(P); A, B = (np.asarray(x, 'f8')[..., :3].reshape(-1, 3)[::7] @ P.T for x in (a, b)); qa, qb = np.percentile(A[:, 0], (1, 10, 25, 50, 75, 90, 99)), np.percentile(B[:, 0], (1, 10, 25, 50, 75, 90, 99)); qa = np.maximum.accumulate(qa + np.arange(7) * 1e-4); qb = qa + np.clip(qb - qa, -.16, .16); C = np.array((.15, .45, .80)); wt = lambda y: (lambda w: w / w.sum(-1, keepdims=True))(np.exp(-((y[..., None] - C) / .20) ** 2) + 1e-6); wa, wb = wt(A[:, 0]), wt(B[:, 0]); ma, mb = (np.stack([(X[:, 1:] * w[:, k:k + 1]).sum(0) / w[:, k].sum() for k in range(3)]) for X, w in ((A, wa), (B, wb))); sh = np.clip(mb - ma, -.09, .09); k = float(np.clip(np.abs(B[:, 1:]).mean() / max(1e-4, np.abs(A[:, 1:]).mean()), .7, 1.35))
    def look(x): z = x @ P.T; y = np.interp(z[..., 0], np.r_[0, qa, 1], np.r_[0, qb, 1]); o = np.empty_like(z); o[..., 0] = y; fade = np.clip(np.minimum(y * 8, (1 - y) * 8), 0, 1)[..., None]; o[..., 1:] = z[..., 1:] * k + (wt(y) @ sh) * fade; return np.clip(x + (np.clip(o @ I.T, 0, 1) - x) * much, 0, 1)
    return look
pic = lambda p: np.asarray(Image.open(p).convert('RGB'), 'f8') / 255; keep = lambda a, p: (os.makedirs(os.path.dirname(p) or '.', exist_ok=True), Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(p, quality=92))
def main(a):
    if len(a) < 2: sys.exit(__doc__)
    if a[0] == 'read': f, bad = read(pic(a[1])); print(f'  {f}'); [print('  LOOK  ' + b) for b in bad] or print('  nothing to object to'); return int(bool(bad))
    if a[0] == 'show':
        im = Image.open(a[1]).convert('RGB'); w = 640; h = round(im.height * w / im.width); p = np.asarray(im.resize((w, h), Image.LANCZOS), 'f8') / 255; N = ['as it is', *LOOKS]; o = Image.new('RGB', (w * 3 + 16, (h + 30) * -(-len(N) // 3)), (16, 16, 17)); D = ImageDraw.Draw(o)
        for i, n in enumerate(N): x, y = i % 3 * (w + 8), i // 3 * (h + 30); o.paste(Image.fromarray(((p if i == 0 else apply(p, n)) * 255 + .5).astype('u1')), (x, y)); D.text((x + 8, y + h + 8), n, fill=(210, 206, 196), font_size=15)
        o.save(a[2], quality=90)
    elif a[0] == 'use': keep(apply(pic(a[2]), a[1], float(a[4]) if len(a) > 4 else 1), a[3])
    elif a[0] == 'make': print('  ' + ', '.join(make(a[1], a[2])))
    elif a[0] == 'match': x = pic(a[1]); L = match(x, pic(a[2])); keep(apply(x, L), a[3] + '-shot.png'); print('  ' + ', '.join(make(L, a[3], os.path.basename(a[3]))))
    return 0
if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
