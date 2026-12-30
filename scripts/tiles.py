#!/usr/bin/env python3
# Made by Seif Hashish.
"""Surfaces for games, made of numbers: they repeat without a seam, and without anybody noticing. Nothing is photographed or downloaded.

  python3 tiles.py make out/tiles asphalt paving plaster soil bark [size=1024]      color, normal, orm (shade, roughness, metal) for each
                                                            and for streets of the world: ashlar striped mud boards setts flags slate clay sheet glazed lattice mosaic earth
  python3 tiles.py world cache/tiles                         all of them, and what years do to walls and roads: once, for streets.py
  python3 tiles.py road out/tiles/road 7.5 40 [seed=3]       what years do to a road, one picture for the whole length: tracks, patches, cracks, oil, dust at the curb
  python3 tiles.py front out/tiles/front 12 10 front.json    what years do to one wall: rain under each sill, splash at the foot, cracks from the corners of openings
  python3 tiles.py town out/tiles/town [size=1024]           four fronts with windows for houses far away, and which windows burn at night
  python3 tiles.py insides out/tiles/insides                eight rooms to stand behind window glass: curtains, blinds, a lamp far inside
  python3 tiles.py check out/tiles/asphalt                   seam, repeat, sizes, what is left of it far away

A repeating surface holds only what is the same everywhere. What happens once (a crack, a stain, a patch) belongs to the second, large picture:
multiply the color by it (gray .5 changes nothing, so times two), add its alpha to the roughness (.5 changes nothing).
front.json: {"holes": [[x, y, w, h], ...], "ledges": [[x, y, w], ...], "pipes": [x, ...], "age": 0.6}, meters, from the left foot of the wall."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.spatial import cKDTree

SPAN = dict(asphalt=2.0, paving=1.6, plaster=3.0, soil=3.0, bark=1.0, brick=1.92, concrete=3.0, ashlar=2.4, striped=2.8, mud=3.0, boards=2.4, setts=1.76, flags=2.4, slate=2.0, clay=1.6, sheet=1.824, glazed=1.12, lattice=.64, mosaic=1.6, earth=3.0)          # meters a side
def hexc(c): return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)])
def lin(c): return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
def step(a, lo, hi): t = np.clip((a - lo) / (hi - lo), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): t = np.asarray(t)[..., None]; return a * (1 - t) + b * t

def cloud(shape, lo, hi, slope=1.0, seed=0, stretch=(1, 1)):
    """Noise that closes on itself: waves between lo and hi to the shorter side, weaker the finer. About -1 to 1."""
    h, w = shape; k = min(h, w); r = np.random.default_rng(seed); f = np.hypot(np.fft.fftfreq(h)[:, None] * k * stretch[0], np.fft.rfftfreq(w)[None] * k * stretch[1]); a = np.where((f >= lo) & (f <= hi), np.maximum(f, 1e-6) ** -(slope + 1), 0); n = np.fft.irfft2(np.fft.rfft2(r.standard_normal((h, w))) * a, (h, w)); return n / (n.std() * 2 + 1e-12)
def scatter(n, count, seed, even=.85):
    """Points spread like gravel, not like dice; they close over the border."""
    r = np.random.default_rng(seed); k = max(1, round(count ** .5)); g = (np.stack(np.meshgrid(np.arange(k), np.arange(k)), -1).reshape(-1, 2) + .5 + (r.random((k * k, 2)) - .5) * even) / k * n; g[:, 0] += 0; return g % n
def cells(n, P):
    y, x = np.mgrid[0:n, 0:n]; d, i = cKDTree(P, boxsize=n).query(np.stack([x + .5, y + .5], -1).reshape(-1, 2) % n, k=2, workers=2); return d[:, 0].reshape(n, n), d[:, 1].reshape(n, n), i[:, 0].reshape(n, n)
def stones(n, mm, span, seed, share=1.0):
    """Pebbles of one size: how high each point stands (0 to 1), and whose it is."""
    r = np.random.default_rng(seed + 99); P = scatter(n, (span * 1000 / mm) ** 2, seed); a, b, i = cells(n, P); rim = np.clip((b - a) / (mm / 1000 / span * n) * 2.2, 0, 1); big = r.uniform(.55, 1, len(P)); on = r.random(len(P)) < share; return np.sqrt(np.clip(rim, 0, 1)) * big[i] * on[i], i, r
def normal(H, meters, span):
    """H in meters, to directions; green points up."""
    k = H.shape[1] / span; gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / 2 * k; gy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / 2 * k; v = np.stack([-gx * meters, gy * meters, np.ones_like(H)], -1); return v / np.linalg.norm(v, axis=-1, keepdims=True) * .5 + .5
def hollow(H, meters, span, reach=.012):
    """Shade in the hollows: how far each point lies under what is around it."""
    q = reach / span * H.shape[1]; d = (nd.gaussian_filter(H, q, mode='wrap') - H) * meters / reach; return np.clip(1 - np.maximum(0, d) * 1.6, .35, 1)

def asphalt(n):
    s = SPAN['asphalt']; tar = lin(hexc('#625c54')); H = np.zeros((n, n)); C = np.ones((n, n, 3)) * tar; top = np.zeros((n, n))
    for k, (mm, share, high) in enumerate(((21, .13, 1.1), (13, .40, 1.0), (8, .60, .82), (4.5, .80, .60))):          # four sizes of gravel, the largest on top
        h, i, r = stones(n, mm, s, 10 + k, share); h = h * high; m = h > H; tone = lin(np.stack([hexc(c) for c in ('#8a8377', '#9a9080', '#77726a', '#a59680', '#7f7d79')]))[r.integers(0, 5, i.max() + 1)] * r.uniform(.88, 1.12, i.max() + 1)[:, None]; H = np.where(m, h, H); worn = step(h, .30, .75) * m; C = mix(C, tone[i], worn * (.62, .62, .50, .34)[k]); top = np.maximum(top, worn)
    H = H + cloud((n, n), 60, n / 3, .2, 3) * .05; C = C * (1 + cloud((n, n), 7, 60, .3, 4) * .085)[..., None]; return C, H * .0040, .92 - .20 * top + cloud((n, n), 4, 60, .5, 5) * .03
def paving(n):
    """Herringbone of blocks 20 by 10 cm, joints filled with sand, no two blocks of one color."""
    s = SPAN['paving']; u = s / 16; y, x = (np.mgrid[0:n, 0:n] + .5) / n * 16; cx, cy = np.floor(x).astype(int), np.floor(y).astype(int); k = (cx - cy) % 4; flat = k < 2; x0 = np.where(flat, np.where(k == 0, cx, cx - 1), cx); y0 = np.where(flat, cy, np.where(k == 3, cy, cy - 1)); w, h = np.where(flat, 2, 1), np.where(flat, 1, 2); dx = np.minimum(x - x0, x0 + w - x); dy = np.minimum(y - y0, y0 + h - y); d = np.minimum(dx, dy) + cloud((n, n), 20, 90, .3, 6) * .012; i = ((x0 % 16) * 16 + (y0 % 16)) * 2 + flat; r = np.random.default_rng(5); top = step(d, .035, .13); tone = lin(np.stack([hexc(c) for c in ('#956858', '#8b6052', '#9d725e', '#845d51', '#976e5b')]))[r.integers(0, 5, 600)] * r.uniform(.93, 1.07, 600)[:, None]
    C = mix(lin(hexc('#8d7d69')) * np.ones((n, n, 3)), tone[i] * (1 + cloud((n, n), 10, n / 3, .35, 7) * .09)[..., None], step(d, .03, .06)); sunk = r.normal(0, .0007, 600)[i]; grit = cloud((n, n), 50, n / 3, .1, 8); return C, top * .0045 + sunk * top + grit * .00025, .93 - .10 * top + grit * .03
def plaster(n):
    s = SPAN['plaster']; sand = cloud((n, n), 90, n / 2.5, 0, 21); trowel = cloud((n, n), 5, 30, .8, 22, (.45, 1.0)); H = sand * .00022 + trowel * .0009; C = lin(hexc('#cdbfa8')) * (1 + trowel * .03 + sand * .022 + cloud((n, n), 8, 60, .6, 23) * .03)[..., None]; return C, H, .90 + sand * .03
def soil(n):
    s = SPAN['soil']; base = cloud((n, n), 5, 80, .8, 31); h1, i, r = stones(n, 26, s, 32, .16); h2, j, q = stones(n, 11, s, 33, .34); g = lin(np.stack([hexc(c) for c in ('#a2937b', '#8c806d', '#b3a48b')])); C = lin(hexc('#8f7a5c')) * (1 + base * .10 + cloud((n, n), 80, n / 3, .1, 34) * .10)[..., None]; C = mix(C, g[q.integers(0, 3, j.max() + 1)][j], step(h2, .3, .6) * .7); C = mix(C, g[r.integers(0, 3, i.max() + 1)][i], step(h1, .25, .55) * .85); return C, base * .006 + np.maximum(h2 * .004, h1 * .009), .94 - step(h1, .3, .6) * .12
def bark(n):
    y = cloud((n, n), 3, 40, .7, 41, (1, .22)); crack = 1 - np.abs(cloud((n, n), 4, 26, .5, 42, (1, .20))); deep = step(crack, .80, .99); H = (1 - deep) * .010 + y * .0035 + cloud((n, n), 40, n / 3, .2, 43) * .0006; C = mix(lin(hexc('#8a7a68')) * (1 + y * .16)[..., None], lin(hexc('#43382e')) * np.ones((n, n, 3)), deep * .85); return C, H, .92 + deep * .05
def brick(n):
    """Stretcher bond, 24 by 8 cm with its joint. Burnt unevenly: every brick its own tone, some with a dark end."""
    s = SPAN['brick']; y, x = (np.mgrid[0:n, 0:n] + .5) / n; row = np.floor(y * 24).astype(int); u = x * 8 + (row % 2) * .5; col = np.floor(u).astype(int) % 8; fx, fy = u % 1, (y * 24) % 1; wob = cloud((n, n), 20, 120, .3, 51) * .012; d = np.minimum(np.minimum(fx, 1 - fx) * .24, np.minimum(fy, 1 - fy) * .08) + wob * .10; i = row * 8 + col; r = np.random.default_rng(52); top = step(d, .0045, .0085); grit = cloud((n, n), 50, n / 3, .2, 53)
    tone = lin(np.stack([hexc(c) for c in ('#a35f45', '#96543d', '#ad6d50', '#8c4e3c', '#a8664a')]))[r.integers(0, 5, 200)] * r.uniform(.86, 1.12, 200)[:, None]; burnt = step(fx, .62, .95) * (r.random(200) < .16)[i]; C = mix(lin(hexc('#b0a48f')) * (1 + grit * .07)[..., None], tone[i] * (1 + grit * .10 + cloud((n, n), 10, 60, .4, 54) * .06)[..., None], top); C = mix(C, C * np.array((.62, .60, .62)), burnt * top * .8); return C, top * .0060 + r.normal(0, .0009, 200)[i] * top + grit * .00035, .93 - .06 * top + grit * .03
def concrete(n):
    """Cast against boards: faint board lines, blow holes, clouds."""
    s = SPAN['concrete']; y, x = (np.mgrid[0:n, 0:n] + .5) / n; y = (y + .025) % 1; b = np.floor(y * 20).astype(int); r = np.random.default_rng(61); joint = np.exp(-(np.minimum((y * 20) % 1, 1 - (y * 20) % 1) / .030) ** 2); grain = cloud((n, n), 30, n / 3, .3, 62, (1, .12)); soft = cloud((n, n), 6, 40, .7, 63); h, j, q = stones(n, 9, s, 64, .035); hole = step(h, .45, .75); C = lin(hexc('#a39d92')) * (1 + r.normal(0, .045, 20)[b] + soft * .05 + grain * .035 + cloud((n, n), 60, n / 3, .1, 65) * .035)[..., None]; C = C * (1 - .16 * joint - .42 * hole)[..., None]; return C, joint * .0016 + grain * .0004 - hole * .0030 + r.normal(0, .0005, 20)[b], .90 + grain * .03
def bond(n, span, rows, cols, joint, tones, mortar, seed, shift=.5, round_=.35, rough=.004, jitter=.10, high=.006, wobble=.10):
    """Any wall or floor laid in courses: cut stone, slabs, setts, slates. joint in meters. Gives also whose stone each point is."""
    y, x = (np.mgrid[0:n, 0:n] + .5) / n; r = np.random.default_rng(seed); row = np.floor(y * rows).astype(int); u = x * cols + (row * shift) % 1; col = np.floor(u).astype(int) % cols; fx, fy = u % 1, (y * rows) % 1; w, h = span / cols, span / rows; i = row * cols + col; q = rows * cols; wob = cloud((n, n), 12, 90, .5, seed + 1) * joint * wobble * 10; d = np.minimum(np.minimum(fx, 1 - fx) * w, np.minimum(fy, 1 - fy) * h) + wob; top = step(d, joint * .5, joint * .5 + max(.002, min(w, h) * round_ * .5)); on = step(d, joint * .45, joint * .75); grit = cloud((n, n), 40, n / 3, .2, seed + 2); soft = cloud((n, n), 8, 60, .7, seed + 3)
    T = lin(np.stack([hexc(c) for c in tones])); T = T[r.integers(0, len(T), q)] * r.uniform(1 - jitter, 1 + jitter, q)[:, None]; C = mix(lin(hexc(mortar)) * (1 + grit * .08)[..., None], T[i] * (1 + grit * .09 + soft * .07)[..., None], on); return C, top * high + r.normal(0, high * .10, q)[i] * on + (grit * .3 + soft) * rough * .25 * on, .90 - .05 * on + grit * .03, i, on, (fx, fy, r)
def ashlar(n): return bond(n, SPAN['ashlar'], 8, 4, .006, ('#c8b591', '#c3af89', '#cdbb97', '#bfaa85', '#c6b28c'), '#a8977a', 81, rough=.010, jitter=.05)[:3]
def striped(n):
    """Courses of pale and of red brown stone, one over the other."""
    s = SPAN['striped']; C, H, R, i, on, _ = bond(n, s, 8, 4, .006, ('#d0bf9c', '#c7b48f', '#d8c8a8'), '#a8977a', 82, rough=.008); dark = (i // 4) % 2 == 1; return np.where((dark & (on > .5))[..., None], C * np.array((.56, .37, .31)), C), H, R
def mud(n):
    """Earth and straw, smoothed by hand: palms, flecks of straw, dry cracks."""
    s = SPAN['mud']; hand = cloud((n, n), 4, 18, .9, 83, (1, .55)); grit = cloud((n, n), 70, n / 3, .1, 84); im = Image.new('L', (n * 2, n * 2), 0); D = ImageDraw.Draw(im); r = np.random.default_rng(85)
    for _ in range(2600): x, y, a, l = r.uniform(0, 2 * n), r.uniform(0, 2 * n), r.uniform(0, 3.2), r.uniform(.008, .030) / s * 2 * n; [D.line([(x + ox, y + oy), (x + ox + np.cos(a) * l, y + oy + np.sin(a) * l)], fill=255, width=2) for ox in (0, -2 * n) for oy in (0, -2 * n)]
    straw = np.asarray(im.resize((n, n), Image.LANCZOS), 'f4') / 255; P = scatter(n, 60, 86, 1.0); a, b, _ = cells(n, P); split = np.exp(-((b - a + cloud((n, n), 6, 60, .6, 87) * n * .02) / (n * .0022)) ** 2) * step(cloud((n, n), 1, 6, .8, 88), .05, .6); C = lin(hexc('#a88763')) * (1 + hand * .07 + grit * .07)[..., None]; C = mix(C, lin(hexc('#cfb585')) * np.ones((n, n, 3)), straw * .75) * (1 - .45 * split)[..., None]; return C, hand * .005 + grit * .0006 + straw * .0010 - split * .004, .95 + grit * .02
def boards(n):
    """Painted boards lying over each other, 15 cm each, their ends never in one line."""
    s = SPAN['boards']; y, x = (np.mgrid[0:n, 0:n] + .5) / n; k = 16; b = np.floor(y * k).astype(int); f = (y * k) % 1; r = np.random.default_rng(89); off = r.random(k); e = (x + off[b]) % 1; end = np.exp(-(np.minimum(np.abs(e - .5), 1) * s / .003) ** 2); grain = cloud((n, n), 12, n / 3, .5, 90, (1, .06)); lap = np.exp(-((1 - f) * s / k / .006) ** 2); C = lin(hexc('#cfcabd')) * (1 + r.normal(0, .025, k)[b] + grain * .05)[..., None] * (1 - .55 * lap - .4 * end)[..., None]; return C, f * .011 + grain * .0005 - end * .003, .72 + grain * .05
def setts(n):
    """Small granite blocks in rows, each worn to its own dome."""
    C, H, R, i, on, _ = bond(n, SPAN['setts'], 16, 14, .012, ('#8b867d', '#7d7972', '#97918a', '#88807a', '#a09788'), '#6d6252', 91, round_=1.1, high=.013, rough=.0015, jitter=.12, wobble=.045); return C, H, R - on * .12
def flags(n): return bond(n, SPAN['flags'], 5, 4, .006, ('#a7a094', '#9d968a', '#aea799', '#a39a8c'), '#7b7264', 92, high=.0025, rough=.003, jitter=.07)[:3]
def slate(n):
    s = SPAN['slate']; C, H, R, i, on, (fx, fy, r) = bond(n, s, 10, 10, .004, ('#5d6166', '#54585e', '#666a6e', '#595a60', '#625f63'), '#2f3134', 93, high=.001, jitter=.12); return C * (1 - .35 * np.exp(-(fy / .10) ** 2))[..., None], H + fy * .010, R - .18 * on
def clay(n):
    """Half round roof tiles: rows of 32 cm, 20 cm from ridge to ridge, burnt unevenly."""
    y, x = (np.mgrid[0:n, 0:n] + .5) / n; row, col = np.floor(y * 5).astype(int), np.floor(x * 8).astype(int); r = np.random.default_rng(94); T = lin(np.stack([hexc(c) for c in ('#a2664e', '#9b5f49', '#aa7058', '#94594a', '#ab7a60')]))[r.integers(0, 5, 40)] * r.uniform(.90, 1.08, 40)[:, None]; i = row * 8 + col; fx = (x * 8) % 1; fy = (y * 5) % 1; arch = np.sqrt(np.clip(1 - ((fx - .5) / .36) ** 2, 0, 1)); pan = np.abs(fx - .5) > .36; soft = cloud((n, n), 6, 90, .6, 95); lip = np.exp(-(fy / .07) ** 2); C = T[i] * (1 + soft * .13)[..., None] * (1 - .55 * pan - .35 * lip)[..., None]; moss = step(soft + pan * .5, .55, 1.1); C = mix(C, lin(hexc('#6d6a48')) * np.ones((n, n, 3)), moss * .5); return C, arch * .055 + fy * .016 + soft * .001, .92 + soft * .03
def sheet(n):
    """Corrugated iron: waves of 7.6 cm, sheets that lie over each other, rust that starts at nails and ends."""
    s = SPAN['sheet']; y, x = (np.mgrid[0:n, 0:n] + .5) / n; wave = np.sin(x * 24 * 2 * np.pi); soft, run = cloud((n, n), 2, 30, .8, 96), cloud((n, n), 6, 120, .4, 97, (1, .10)); lap = np.exp(-(y * s / .02) ** 2) + np.exp(-(np.abs(x - .5) * s / .004) ** 2) * .6; nail = np.exp(-(((x * 6) % 1 - .5) / .05) ** 2 - ((((y * 2) % 1) - .5) / .012) ** 2); rust = step(soft * .7 + run * .5 + lap * .5 + nail * .8, .35, .95); C = mix(lin(hexc('#9c9f9f')) * (1 + soft * .06 + run * .05)[..., None], lin(hexc('#7c4a2e')) * (1 + run * .22 + soft * .12)[..., None], rust * .9) * (1 - .3 * lap)[..., None]; return C, wave * .0085 + lap * .002 + nail * .003, .48 + rust * .42
def glazed(n):
    """Wall tiles of 14 cm in blue on white, every four make one figure."""
    s = SPAN['glazed']; y, x = (np.mgrid[0:n, 0:n] + .5) / n; a, b = (x * 4) % 1 - .5, (y * 4) % 1 - .5; d, t = np.hypot(a, b), np.arctan2(b, a); q = 2 / n * 4; ink = lambda v: step(v, -q, q); rose = ink(.17 + .06 * np.cos(8 * t) - d) - ink(.08 + .02 * np.cos(8 * t) - d); ring = ink(.018 - np.abs(d - .335)); c, e = np.abs(a), np.abs(b); far = np.hypot(c - .5, e - .5); corner = ink(.16 + .05 * np.cos(4 * np.arctan2(e - .5, c - .5)) - far) - ink(.07 - far); leaf = ink(.045 - np.abs(np.abs(a) - np.abs(b))) * ink(d - .20) * ink(.31 - d); m = np.clip(rose + ring + corner + leaf, 0, 1); i = np.floor(x * 8).astype(int) + 8 * np.floor(y * 8).astype(int); r = np.random.default_rng(98); w = np.minimum(np.minimum((x * 8) % 1, 1 - (x * 8) % 1), np.minimum((y * 8) % 1, 1 - (y * 8) % 1)) * s / 8; on = step(w, .0008, .0022); soft = cloud((n, n), 4, 60, .6, 99); C = mix(lin(hexc('#d9d8cf')) * np.ones((n, n, 3)), lin(hexc('#2d4f86')) * (1 + soft * .25)[..., None], m * .92) * r.uniform(.90, 1.05, 64)[i][..., None]; C = mix(lin(hexc('#a39b8b')) * np.ones((n, n, 3)), C, on); return C, on * .0016 + r.normal(0, .0003, 64)[i] * on, .85 - on * .62
def lattice(n):
    """Turned wood, bead by bead, dark behind it."""
    y, x = (np.mgrid[0:n, 0:n] + .5) / n; a, b = (x * 16) % 1 - .5, (y * 16) % 1 - .5; ball = np.sqrt(np.clip(1 - (a * a + b * b) / .30 ** 2, 0, 1)); bar = np.maximum(np.sqrt(np.clip(1 - (b / .13) ** 2, 0, 1)), np.sqrt(np.clip(1 - (a / .13) ** 2, 0, 1))) * .45; h = np.maximum(ball, bar); grain = cloud((n, n), 8, 120, .5, 100, (1, .2)); C = lin(hexc('#8a6242')) * (1 + grain * .14)[..., None] * step(h, .02, .30)[..., None] + lin(hexc('#1c1510')) * .8 * (1 - step(h, .02, .30))[..., None]; return C, h * .012, .82 - h * .12
def mosaic(n):
    """Pale and dark stones of 5 cm in waves: a walk laid by hand."""
    s = SPAN['mosaic']; P = scatter(n, 32 * 32, 101, .45); a, b, i = cells(n, P); r = np.random.default_rng(102); on = step((b - a) * s / n, .003, .009); px, py = P[i, 0] / n, P[i, 1] / n; dark = np.abs(((py + .11 * np.sin(px * 2 * np.pi)) * 2) % 1 - .5) < .17; C = np.where(dark[..., None], lin(hexc('#46474a')), lin(hexc('#c9c3b4'))) * r.uniform(.84, 1.10, len(P))[i][..., None]; C = mix(lin(hexc('#8d8370')) * np.ones((n, n, 3)), C, on); return C, on * .004 + r.normal(0, .0008, len(P))[i] * on, .88 - on * .22
def earth(n):
    """A trodden road: hard and smooth, small stones pressed in, a little loose dust."""
    s = SPAN['earth']; base, fine = cloud((n, n), 6, 90, .5, 103), cloud((n, n), 60, n / 3, .1, 104); h1, i, r = stones(n, 18, s, 105, .10); h2, j, q = stones(n, 7, s, 106, .30); C = lin(hexc('#a98a64')) * (1 + base * .13 + fine * .055)[..., None]; g = lin(np.stack([hexc(c) for c in ('#a3937a', '#8f7f69', '#b5a185')])); C = mix(C, g[q.integers(0, 3, j.max() + 1)][j], step(h2, .35, .6) * .55); C = mix(C, g[r.integers(0, 3, i.max() + 1)][i], step(h1, .3, .55) * .8); return C, base * .004 + np.maximum(h2 * .0018, h1 * .005), .95 - step(h1, .3, .6) * .10
MAKE = dict(asphalt=asphalt, paving=paving, plaster=plaster, soil=soil, bark=bark, brick=brick, concrete=concrete, ashlar=ashlar, striped=striped, mud=mud, boards=boards, setts=setts, flags=flags, slate=slate, clay=clay, sheet=sheet, glazed=glazed, lattice=lattice, mosaic=mosaic, earth=earth)

def write(path, C, H, R, span):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True); put = lambda tag, a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(f'{path}_{tag}.png'); put('color', srgb(C)); put('normal', normal(H, 1, span)); put('orm', np.stack([hollow(H, 1, span), np.clip(R, .04, 1), np.zeros_like(R)], -1))
def check(path):
    """What gives a repeating surface away, in numbers."""
    A = np.asarray(Image.open(path + '_color.png').convert('RGB'), 'f4') / 255; Y = lin(A) @ np.array([.2126, .7152, .0722]); L = np.log(Y + .01); n = len(L); J = [(np.abs(q[0] - q[-1]).mean(), np.abs(np.diff(q, axis=0)).mean(1)) for q in (L, L.T)]; edge = max(a / b.mean() for a, b in J); real = any(a > 1.6 * b.mean() and a > 1.15 * b.max() for a, b in J); far = nd.gaussian_filter(L, n / 14, mode='wrap').std(); G = [L] + [nd.gaussian_filter(L, q, mode='wrap') for q in (1, 2, 4, 8, 16, 32)]; v = np.array([(a - b).var() for a, b in zip(G, G[1:])]); one = v.max() / v.sum(); bad = []
    real and bad.append(f'a seam: the border jumps {edge:.1f} times more than the rest'); far > .045 and bad.append(f'large spots ({far:.0%}) will show the repeat: move them to the large picture'); one > .72 and bad.append(f'one size of grain holds {one:.0%} of it: add smaller and larger ones'); L.std() > .45 and bad.append(f'contrast {L.std():.2f}: it will flicker in the distance'); return dict(seam=round(float(edge), 2), repeat=round(float(far), 3), one_size=round(float(one), 2), contrast=round(float(L.std()), 2)), bad

def line(D, P, width, fill): D.line([tuple(map(float, p)) for p in P], fill=fill, width=max(1, round(width)), joint='curve')
def crack(r, x, y, a, length, k, wander=.35):
    """A crack: it goes one way in small sharp turns, and seldom splits."""
    out, P, n, way = [], [(x, y)], max(3, int(length * k / 4)), a
    for i in range(n):
        way += r.normal(0, wander * .22); a = way + r.normal(0, wander * 1.5) * (r.random() < .55); x += np.cos(a) * 4; y += np.sin(a) * 4; P.append((x, y))
        if r.random() < .8 / n and length > .5: out += crack(r, x, y, way + r.choice((-1, 1)) * r.uniform(.5, 1.0), length * r.uniform(.2, .4), k, wander)
    return [(P, length)] + out
def big(M, rough, path): os.makedirs(os.path.dirname(path) or '.', exist_ok=True); im = Image.fromarray((np.dstack([srgb(np.clip(M * .2140, 0, 1)), np.clip(.5 + rough, 0, 1)]) * 255 + .5).astype('u1'), 'RGBA'); im.resize([min(2048, 2 ** round(np.log2(q))) for q in im.size], Image.LANCZOS).save(path + '_years.png')
def road(path, wide, long, seed=3, k=64):
    """Years on a road, seen from above, long side up. Wheels polish and darken two bands a lane, oil drips between them, dust stays at the curb."""
    r = np.random.default_rng(seed); w, h = round(wide * k), round(long * k); y, x = np.mgrid[0:h, 0:w] / k; M = np.ones((h, w, 3)); R = np.zeros((h, w)); soft = cloud((h, w), 1, 30, .8, seed); fine = cloud((h, w), 8, 160, .3, seed + 1); lane = wide / 2; wob = nd.gaussian_filter1d(r.normal(0, 1, h), k * 3, mode='wrap') * 2.2; u = (x + wob[:, None] * .5) % lane
    track = sum(np.exp(-((u - c * lane) / .30) ** 2) for c in (.26, .74)); M *= (1 - .12 * track * (1 + soft * 1.2))[..., None]; R -= .10 * track; oil = np.exp(-((u - lane / 2) / .28) ** 2) * step(soft + fine * .5, -.1, .9); M = M * mix(np.ones(3), np.array((.80, .79, .80)), oil * .8); R -= .06 * oil; M *= (1 + soft * .13 + fine * .10)[..., None]
    im = Image.new('L', (w, h), 0); D = ImageDraw.Draw(im); rim = Image.new('L', (w, h), 0); E = ImageDraw.Draw(rim)
    for _ in range(max(1, round(long / 14))): a, b = r.uniform(1.0, 2.6), r.uniform(.8, 3.2); px, py = r.uniform(.2, max(.3, wide - a - .2)), r.uniform(0, long - b); q = [((px + dx * a + r.normal(0, .03)) * k, (py + dy * b + r.normal(0, .03)) * k) for dx, dy in ((0, 0), (1, 0), (1, 1), (0, 1))]; D.polygon(q, fill=255); line(E, q + q[:1], .045 * k, 255)          # where somebody dug, and closed it again
    P = np.asarray(im, 'f4') / 255; S = nd.gaussian_filter(np.asarray(rim, 'f4') / 255, .8); M = mix(M, M * np.array((.74, .75, .78)), P); R += .04 * P; c = Image.new('L', (w, h), 0); D = ImageDraw.Draw(c)
    for _ in range(max(2, round(long / 5))): side = r.random() < .5; [line(D, p, max(1, .010 * k), 255) for p, l in crack(r, (0 if side else wide) * k, r.uniform(0, long) * k, 0 if side else np.pi, r.uniform(1, wide * .8), k, .28)]
    for _ in range(max(1, round(long / 16))): [line(D, p, max(1, .010 * k), 255) for p, l in crack(r, wide / 2 * k + r.normal(0, 6), r.uniform(0, long * .8) * k, np.pi / 2, r.uniform(3, 9), k, .10)]
    c = nd.gaussian_filter(np.asarray(c, 'f4') / 255, .6); seal = nd.binary_dilation(c > .3, iterations=2) & (cloud((h, w), .5, 3, 1, seed + 5) > .15); M = mix(M, np.ones(3) * .42, np.maximum(c * .8, S * .7)); M = mix(M, np.ones(3) * .46, nd.gaussian_filter(seal.astype("f4"), .8) * .62); R -= seal * .22
    edge = np.minimum(x, wide - x); dust = np.exp(-np.maximum(0, edge + soft * .10) / .24) * (1 + fine * .5); M = mix(M, np.array((1.75, 1.52, 1.20)), np.clip(dust * .75, 0, .85)); R += dust * .06; big(M, R, path); low = .30 * np.exp(-edge / .38) + .15 * nd.gaussian_filter(P, .22 * k) + .15 * track + .34 * nd.gaussian_filter(soft, k * .10, mode='wrap') + .12 * cloud((h, w), 1, 6, 1.2, seed + 8) - .22 * np.exp(-((x - lane) / .9) ** 2) + .30; im = Image.fromarray((np.clip(nd.gaussian_filter(low, 1.2), 0, 1) * 255 + .5).astype('u1')); im.resize([min(2048, 2 ** round(np.log2(q))) for q in im.size], Image.LANCZOS).save(path + '_low.png'); return M, R          # _low: how deep each place lies; rain fills it from the deepest
def front(path, wide, high, plan, seed=4, k=64):
    """Years on one wall. Nothing is by chance alone: water runs from ledges and sills, the foot is splashed and salty, paint lets go where it is wet, cracks start at corners."""
    r = np.random.default_rng(seed); w, h = round(wide * k), round(high * k); up, x = np.mgrid[0:h, 0:w] / k; up = high - up - 1 / k; age = plan.get('age', .6); soft = cloud((h, w), 1, 24, .9, seed); fine = cloud((h, w), 10, 120, .3, seed + 1); run = cloud((h, w), 6, 120, .3, seed + 2, (1, .05)); M = np.ones((h, w, 3)) * (1 + soft * .075 + fine * .030 + cloud((h, w), 2, 9, 1.0, seed + 7) * .05)[..., None]; R = np.zeros((h, w)); wet = np.zeros((h, w))
    for X, Y, W in [(a - .06, b, c + .12) for a, b, c, d in plan.get('holes', [])] + [tuple(q) for q in plan.get('ledges', [])]:
        below = Y - up; one = nd.gaussian_filter1d(r.normal(0, 1, w), k * .035, mode='wrap'); one = one / one.std(); long_ = (.25 + .75 * np.clip(one, 0, 2.2) ** 1.5 + .25 * r.random())[None]; few = (.10 + .55 * step(one, .1, 1.7))[None]; inside = step(x, X - .03, X + .04) * (1 - step(x, X + W - .04, X + W + .03)); ends = np.exp(-((x - X) / .07) ** 2) + np.exp(-((x - X - W) / .07) ** 2); wet += np.where(below > 0, np.exp(-np.maximum(below, 0) / long_) * (inside * few * (1 + .5 * run) + ends * .62) * step(below, 0, .03), 0)
    for X in plan.get('pipes', []): wet += np.exp(-((x - X) / .10) ** 2) * (.35 + .4 * np.clip(run + soft, 0, 1))
    climb = .50 + .42 * nd.gaussian_filter1d(soft[-1], k * .25, mode='wrap')[None]; foot = np.exp(-(np.maximum(0, up) / climb) ** 1.6) * age; top = np.exp(-np.maximum(0, high - up) / .30) * .5; wet = np.clip(wet, 0, 1.2) * age + top * age * np.clip(.5 + run, 0, 1); M = mix(M, M * np.array((.60, .565, .50)), np.clip(wet * .85, 0, .9)); M = mix(M, M * np.array((.58, .52, .44)), np.clip(foot * 1.25, 0, .9)); salt = np.exp(-((up - .62 - soft * .10) / .07) ** 2) * step(fine + soft, -.2, .8) * age; M = mix(M, np.ones(3) * 1.18, salt * .35); R += wet * -.08 + salt * .05
    loose = np.clip(wet * .60 + foot * 1.15, 0, 1) + soft * .16 + fine * .05 + cloud((h, w), 3, 40, .5, seed + 3) * .20; bare = step(loose, .96 - .42 * age, .98 - .42 * age); inner = nd.gaussian_filter(bare, .02 * k); lip = np.clip(bare - inner, 0, 1); shade = np.clip(np.roll(bare, (2, 1), (0, 1)) * 0 + (bare - np.roll(bare, 2, 0)), 0, 1); M = mix(M, np.array((.74, .66, .56)) * (1 + fine * .10 + soft * .08)[..., None], bare * .92); M = mix(M, np.ones(3) * .40, shade * .55); M = mix(M, np.ones(3) * 1.12, np.clip(np.roll(shade, -3, 0), 0, 1) * .35); R += bare * .04
    c = Image.new('L', (w, h), 0); D = ImageDraw.Draw(c)
    for a, b, W, H_ in plan.get('holes', []):
        for cx, cy, an in ((a, b + H_, -2.3), (a + W, b + H_, -.85), (a, b, 2.3), (a + W, b, .85)):
            if r.random() < .34 * age + .06: [line(D, p, max(1, .007 * k), 255) for p, l in crack(r, cx * k, (high - cy) * k, an, r.uniform(.4, 1.3), k, .30)]
    c = nd.gaussian_filter(np.asarray(c, 'f4') / 255, .5); M = mix(M, np.ones(3) * .38, np.clip(c * 1.1, 0, .75)); big(M, R, path); return M, bare
def town(path, n=2048):
    """Four fronts side by side, 10 m wide, eight floors of 3 m, for houses one passes or sees far off. Everything is first a relief in meters: from it come the directions, the shade under every edge,
    and the places the rain runs down. town.json says where the balconies are, so that near houses get real ones. The walls are light and plain on purpose: each house brings its own paint."""
    r = np.random.default_rng(8); k = n // 4; m = k / 10; row = n // 8; keep = dict(color=[], glow=[], orm=[], normal=[]); info = []
    for i in range(4):
        H = np.zeros((n, k)); C = np.ones((n, k, 3)) * lin(hexc(('#d9d0c0', '#c9c4ba', '#d0bfae', '#d6d0c4')[i])); R = np.full((n, k), .90); G = np.zeros((n, k, 3)); drip = np.zeros((n, k)); wall = np.ones((n, k)); bal = []; soft = cloud((n, k), 1, 24, .9, 80 + i); fine = cloud((n, k), 20, k / 3, .2, 90 + i)
        def box(x0, x1, z0, z1, floor, h=None, c=None, ro=None, plain=False):          # meters, from the left and from the floor of this story
            a, b = max(0, round(x0 * m)), min(k, round(x1 * m)); t, u = n - round(floor * row + z1 * m * row / (3 * m)), n - round(floor * row + z0 * m * row / (3 * m)); q = (slice(max(0, t), max(0, u)), slice(a, b))
            if h is not None: H[q] = h
            if c is not None: C[q] = lin(hexc(c)) if isinstance(c, str) else c
            if ro is not None: R[q] = ro
            if c is not None and not plain: wall[q] = 0
            return q
        def runs(x0, x1, z, floor): q = box(x0, x1, z - .02, z, floor); drip[q] = 1
        def window(x, w, z0, z1, f, deep=.18, sur=.10, frame='#e4ddcf', split=2):
            if sur: box(x - w / 2 - sur, x + w / 2 + sur, z0 - .02, z1 + sur, f, .035, C[0, 0] * 1.12, .8)
            box(x - w / 2, x + w / 2, z0, z1, f, -deep + .05, frame, .5); a, b, c, d = x - w / 2 + .06, x + w / 2 - .06, z0 + .06, z1 - .06; q = box(a, b, c, d, f, -deep, None, .12); h_ = q[0].stop - q[0].start; wall[q] = 0; what = r.random(); C[q] = (lin(hexc(r.choice(['#1d262c', '#232a2c', '#2b3030']))) * r.uniform(.6, 1.3) * np.linspace(1.9, .55, h_)[:, None])[:, None]
            if what < .42:          # a curtain stands behind the glass, at the sides or closed
                cloth = lin(hexc(r.choice(['#b7a98e', '#8c8576', '#a78f7b', '#6f7f7c']))); xx = np.linspace(0, 1, q[1].stop - q[1].start); side = (xx < r.uniform(.12, .5)) | (xx > 1 - r.uniform(.1, .45)); C[q] = np.where(side[None, :, None], cloth * (.55 + .30 * np.sin(xx * 34))[None, :, None] * np.linspace(.45, .85, h_)[:, None, None], C[q])
            elif what < .62: e = box(a, b, d - (d - c) * r.uniform(.25, .95), d, f, -deep + .03, None, .7); C[e] = lin(hexc(r.choice(['#a99b80', '#8d9490', '#b7b0a2']))) * (.62 + .38 * ((np.arange(e[0].stop - e[0].start) % 5) / 4))[:, None, None]
            for j in range(1, split): box(a + (b - a) * j / split - .025, a + (b - a) * j / split + .025, c, d, f, -deep + .05, frame, .5)
            if r.random() < .30: g = lin(hexc(r.choice(['#ffcf8a', '#ffe2b0', '#dfe8ff', '#ffb866']))) * r.uniform(.35, 1); G[q] = g * np.linspace(1, .5, h_)[:, None, None]
            box(x - w / 2 - .12, x + w / 2 + .12, z0 - .09, z0, f, .10, C[0, 0] * 1.05, .8); runs(x - w / 2 - .12, x + w / 2 + .12, z0 - .09, f)
        def balcony(a, b, f, solid): bal.append((f, round(a, 2), round(b, 2), solid)); box(a, b, -.16, .0, f, .30, '#b9b3a8', .85); solid and box(a, b, 0, .92, f, .30, C[0, 0] * .96, .85); runs(a, b, -.16, f)
        for f in range(1, 8):
            if i == 0:          # an old house: tall windows, frames of stone, shutters, a band at every second floor
                paint = ('#5e6f5c', '#6d5a48', '#5c6a72')[r.integers(3)] if f == 1 else paint
                for x in (1.45, 3.85, 6.15, 8.55): window(x, 1.05, .55, 2.45, f, .22, .13); [box(x + s * .80 - .26, x + s * .80 + .26, .55, 2.45, f, .055, lin(hexc(paint)) * r.uniform(.8, 1.1), .7) for s in (-1, 1) if r.random() < .8]
                if f % 2: box(0, 10, -.10, .05, f, .09, C[0, 0] * 1.10, .85); runs(0, 10, -.10, f)
            elif i == 1:          # 1970: long windows between bands of concrete, machines on the wall
                box(0, 10, -.05, .75, f, .07, '#aaa59b', .9); runs(0, 10, -.05, f); [window(x, 3.7, .85, 2.35, f, .20, 0, '#6f7577', 4) for x in (2.45, 7.55)]
                for x in (4.75, 5.25): r.random() < .45 and (box(x - .38, x + .38, .12, .68, f, .34, '#cfccc4', .6), box(x - .20, x + .20, .22, .58, f, .30, '#5e6062', .6), runs(x - .3, x + .3, .12, f))
            elif i == 2:          # brick, windows in pairs, light lintels
                [window(x, .95, .75, 2.3, f, .16, 0) for x in (1.3, 2.6, 7.4, 8.7)]; [box(x - .62, x + .62, 2.3, 2.48, f, .02, '#d8cfbe', .8) for x in (1.3, 2.6, 7.4, 8.7)]; window(5.0, 1.5, .1, 2.35, f, .16, 0, split=3); f % 2 and balcony(3.9, 6.1, f, False)
            else:          # flats: deep balconies cut into the front, washing, small windows between
                for x in (2.2, 7.8):
                    q = box(x - 1.6, x + 1.6, .0, 2.55, f, -1.1, C[0, 0] * .50, .9); window(x + .5, 1.5, .05, 2.2, f, 1.2, 0); balcony(x - 1.7, x + 1.7, f, r.random() < .6)
                    if r.random() < .5: [box(x - 1.4 + j * .42, x - 1.08 + j * .42, .95, 1.9 - r.uniform(0, .4), f, -.15, r.choice(['#c9c2b4', '#7f8fa6', '#a4574b', '#d8c08a', '#5e7f74']), .9) for j in range(int(r.integers(2, 6)))]
                window(5.0, .8, 1.0, 2.2, f, .18, .08)
        for x in {0: (.12, 9.88), 1: (.10,), 2: (.35, 5.0 - 1.35), 3: (4.05,)}[i]: q = (slice(0, n), slice(round((x - .05) * m), round((x + .05) * m))); H[q] = np.maximum(H[q], .10); C[q] = lin(hexc('#8f8b82')); wall[q] = 0
        sh = ('#3d4a45', '#59402f', '#4a4f55', '#6a3b31')[i]; box(0, 10, 0, 3.0, 0, .0, C[0, 0] * .86, .85); box(0, 10, 0, .55, 0, .06, lin(hexc('#8d877d')), .9)          # the ground floor: shops, a door, a sign over them
        for x, w, kind in ((1.75, 2.7, 'shop'), (5.0, 1.3, 'door'), (8.2, 2.8, 'shop' if i % 2 == 0 else 'down')):
            if kind == 'shop': q = box(x - w / 2, x + w / 2, .35, 2.35, 0, -.25, None, .10); wall[q] = 0; C[q] = lin(hexc('#2a2c2b')) * np.linspace(.6, 1.5, q[0].stop - q[0].start)[:, None, None]; G[q] = lin(hexc('#ffe0ae')) * np.linspace(1, .6, q[0].stop - q[0].start)[:, None, None]; [box(x - w / 2 + w * j / 3 - .03, x - w / 2 + w * j / 3 + .03, .35, 2.35, 0, -.18, sh, .5) for j in range(4)]; box(x - w / 2 - .1, x + w / 2 + .1, 2.38, 2.85, 0, .10, sh, .5); runs(x - w / 2 - .1, x + w / 2 + .1, 2.38, 0)
            elif kind == 'down': q = box(x - w / 2, x + w / 2, .0, 2.5, 0, -.12, '#7f8480', .5); H[q] += .02 * np.sin(np.arange(q[0].stop - q[0].start) * .8)[:, None]
            else: box(x - w / 2 - .12, x + w / 2 + .12, 0, 2.62, 0, .06, C[0, 0] * 1.05, .8); box(x - w / 2, x + w / 2, 0, 2.5, 0, -.30, sh, .55); [box(x + s * .32 - .22, x + s * .32 + .22, a, b, 0, -.33, lin(hexc(sh)) * .8, .55) for s in (-1, 1) for a, b in ((.2, .95), (1.1, 1.95))]
        box(0, 10, 2.92, 3.0, 0, .14, C[0, 0] * 1.08, .8); runs(0, 10, 2.92, 0)
        if i == 2: y, x = np.mgrid[0:n, 0:k] / m; a = np.floor(y / .08); jo = (np.minimum((y / .08) % 1, 1 - (y / .08) % 1) < .10) | (np.minimum((x / .24 + (a % 2) * .5) % 1, 1 - (x / .24 + (a % 2) * .5) % 1) < .035); ton = r.uniform(.78, 1.18, 9000)[((a * 97 + np.floor(x / .24 + (a % 2) * .5)) % 9000).astype(int)]; on = (wall > 0) & (y < (n - row) / m); C = np.where((on & ~jo)[..., None], C * np.array((.92, .70, .60)) * ton[..., None], C); H = np.where(on & jo, H - .008, H)
        # shade: how much sky each point sees past what sticks out above it and beside it; then the rain
        sky = np.ones((n, k)); 
        for d in (2, 4, 7, 11, 16, 24, 34, 48): up = np.vstack([np.repeat(H[:1] * 0, d, 0), H[:-d]]); sky = np.minimum(sky, 1 - .80 * np.clip((up - H) / (d / m) * .55, 0, 1) ** .8 * (1 - d / 70))
        for d in (2, 5, 9): sky = np.minimum(sky, 1 - .42 * np.clip((np.maximum(np.roll(H, d, 1), np.roll(H, -d, 1)) - H) / (d / m) * .5, 0, 1))
        wet = np.zeros((n, k)); line_ = np.zeros(k); one = np.clip(nd.gaussian_filter1d(r.normal(0, 1, k), 1.3) * 2.0 + .4, 0, 2)
        for y in range(n): line_ = np.maximum(line_ * .978, drip[y] * one); wet[y] = line_
        wet = np.clip(wet * (.7 + .4 * soft), 0, 1) * wall; z = (n - np.arange(n)) / n * 24; foot = np.exp(-(z / .9) ** 1.4)[:, None] * wall; C = C * (1 + (soft * .055 + fine * .045) * wall)[..., None]; C = mix(C, C * np.array((.60, .56, .49)), np.clip(wet * .62 + foot * .7, 0, .85))
        keep['color'].append(srgb(C * (.35 + .65 * sky)[..., None])); keep['glow'].append(srgb(G)); keep['orm'].append(np.stack([sky, np.clip(R + wet * -.05, .05, 1), np.zeros((n, k))], -1)); keep['normal'].append(normal(np.clip(nd.gaussian_filter(H, .6), -.30, .30) * .55 + fine * .0010, 1, k / m)); info.append(dict(balconies=bal, wall=[(i + .5 + (.0 if i != 2 else -.13)) / 4, 1 - (n - row * 7.985) / n]))
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    for t, a in keep.items(): Image.fromarray((np.clip(np.concatenate(a, 1), 0, 1) * 255 + .5).astype('u1')).save(f'{path}_{t}.png')
    json.dump(info, open(path + '.json', 'w'))

def edges(path, n=1024):
    """The sheet for edge decals (blender/edges.py): eight rows, each 2 m long and 25 cm high, the edge itself in the middle of the row. They close from left to right. Alpha is a height, not a mask:
    multiplied by the hurt in the corners and cut at one half, the same row gives a scratch or a ruin."""
    k = n // 8; keep = []; m = n / 2.0; x = np.arange(n) / m; v = (np.arange(k) - k / 2 + .5) / m
    def row(tall, wide, seed, under, dark, rough, metal=0.0, deep=.010, bites=(3, 26), grain=.10, even=0.0):
        """Bites along the edge: how wide each is wanders in three sizes; the rim is torn by fine noise."""
        r = np.random.default_rng(seed); one = lambda lo, hi, sl, q: cloud((n, n), lo, hi, sl, seed + q)[n // 2][None]; w = np.clip(.42 + .50 * one(*bites, .5, 1) + .34 * one(18, 90, .4, 2) + even, .02, 1.6) * tall; tear = cloud((n, n), 12, n / 3, .45, seed + 3)[:k] * .26 + cloud((n, n), 6, 30, .6, seed + 4)[:k] * .20; own = np.where(v[:, None] > 0, one(*bites, .5, 5), one(*bites, .5, 6)); w = np.maximum(.02 * tall, w + .55 * tall * own * step(w / tall, .10, .5)); side = 1.0; q = 1 - np.abs(v)[:, None] / np.maximum(w * side, .0012) + tear * step(w / tall, .05, .5); A = np.clip(.5 + q * 1.15, 0, 1); inside = step(q, .0, .55); H = -deep * inside * (1 + .35 * cloud((n, n), 8, 70, .5, seed + 6)[:k]) + cloud((n, n), 40, n / 3, .2, seed + 7)[:k] * .0009 * inside
        g = cloud((n, n), 20, n / 3, .3, seed + 8)[:k]; C = mix(lin(hexc(dark)) * np.ones((k, n, 3)), lin(hexc(under)) * (1 + g * grain * 1.6 + cloud((n, n), 4, 24, .7, seed + 9)[:k] * .12)[..., None], step(q, .02, .30)); fade = step(k / 2 / m - np.abs(v), .004, .022)[:, None]; return A * fade, C, H, np.clip(rough + g * .05, .05, 1), np.full((k, n), metal) * step(q, .05, .3)
    def lie(tall, seed, color, second, rough, power=1.6, thick=.004, clumps=0.0):
        """Dirt that lies in a corner: thickest there, grain by grain thinner outward, in drifts."""
        one = lambda lo, hi, q: cloud((n, n), lo, hi, .6, seed + q)[n // 2][None]; w = tall * np.clip(.62 + .42 * one(2, 9, 1) + .20 * one(9, 40, 2), .12, 1.5); g = cloud((n, n), 50, n / 2.2, .05, seed + 3)[:k]; c = cloud((n, n), 10, 60, .5, seed + 4)[:k]; q = np.clip(1 - np.abs(v)[:, None] / w, 0, 1) ** (1 / power); A = np.clip(q * 1.05 + g * .20 * (1 - q) * (q > 0) + c * .26 * (.3 + clumps), 0, 1) * step(q, 0, .10); C = mix(lin(hexc(color)) * np.ones((k, n, 3)), lin(hexc(second)) * np.ones((k, n, 3)), step(c + g * .6, -.5, .8)) * (1 + g * .12)[..., None]; return A * step(k / 2 / m - np.abs(v), .002, .012)[:, None], C, thick * step(A, .4, .9) * (1 + .4 * c + .25 * g), np.clip(rough + g * .03, .05, 1), np.zeros((k, n))
    R = [row(.034, 0, 200, '#c0b49e', '#5f564a', .92), row(.050, 0, 220, '#a89f90', '#6e675c', .90, deep=.016, bites=(2, 18), grain=.16), row(.011, 0, 240, '#8d8a86', '#4a3023', .42, .85, .0012, (4, 40), .10, .10), row(.016, 0, 260, '#b08a5c', '#4a3320', .80, deep=.004, bites=(6, 50), grain=.22),
         lie(.070, 280, '#3b342b', '#5a5042', .95, 1.8, .0012), lie(.085, 300, '#46552a', '#67743c', .97, 1.5, .008, .9), lie(.100, 320, '#a18c68', '#7d6a4c', .96, 1.5, .007, .5)]
    b = np.abs(v)[:, None] / .011; bead = np.sqrt(np.clip(1 - b ** 2, 0, 1)) * (1 + .10 * np.sin(x * 2 * np.pi * 60)[None] + .06 * cloud((n, n), 6, 40, .5, 340)[:k]); R.append((np.clip((1.2 - b) * 2, 0, 1) * np.ones((k, n)), lin(hexc('#6b6862')) * (1 + .1 * cloud((n, n), 10, 90, .4, 341)[:k])[..., None], bead * .007, np.full((k, n), .6), np.zeros((k, n))))
    A, C, H, Ro, M = (np.concatenate([r[i] for r in R][::-1]) for i in range(5))          # row 0 lies at the bottom, as a net counts
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True); q = A[..., None]; near = np.maximum(nd.gaussian_filter(q, (0, 6, 0), mode='wrap'), 1e-4); C = np.where(q > .02, C, nd.gaussian_filter(C * q, (0, 6, 0), mode='wrap') / near); Image.fromarray((np.dstack([srgb(np.clip(C, 0, 1)), A]) * 255 + .5).astype('u1'), 'RGBA').save(path + '_color.png'); Image.fromarray((np.clip(normal(H, 1, 2.0), 0, 1) * 255 + .5).astype('u1')).save(path + '_normal.png'); Image.fromarray((np.stack([hollow(H, 1, 2.0, .008), Ro, M], -1) * 255 + .5).astype('u1')).save(path + '_orm.png'); return A

def ripples(path, n=1024, span=2.0, wind=(1, .35), seed=71):
    """Small water waves on a tile that closes: two copies of it, one larger, sliding across each other, are the skin of any water. And the net of light such water throws on the ground below."""
    r = np.random.default_rng(seed); fy, fx = np.fft.fftfreq(n)[:, None] * n, np.fft.fftfreq(n)[None] * n; k = np.hypot(fx, fy) + 1e-9; w = np.array(wind) / np.hypot(*wind); along = np.abs(fx * w[0] - fy * w[1]) / k; a = np.where((k > 3) & (k < 90), k ** -2.6 * (.25 + along ** 2), 0); H = np.fft.ifft2(np.fft.fft2(r.standard_normal((n, n))) * a).real; H = H / H.std() * .0036
    Image.fromarray((np.clip(normal(H, 1, span), 0, 1) * 255 + .5).astype('u1')).save(path + '_normal.png'); q = n // 2; S = nd.zoom(H, .5, order=1, mode='grid-wrap', grid_mode=True); S = nd.gaussian_filter(S, 2, mode='wrap'); m = q / span; gx, gy = (np.roll(S, -1, 1) - np.roll(S, 1, 1)) / 2 * m, (np.roll(S, -1, 0) - np.roll(S, 1, 0)) / 2 * m; L = np.zeros((q, q))
    for _ in range(12): x, y = np.meshgrid(np.arange(q), np.arange(q)); x, y = x + r.random((q, q)), y + r.random((q, q)); X, Y = ((c - g * .95 * m) % q for c, g in ((x, gx), (y, gy))); np.add.at(L, (Y.astype(int) % q, X.astype(int) % q), 1 / 12)          # light bent once at the surface, .95 m of water below it
    L = nd.gaussian_filter(L, .9, mode='wrap'); Image.fromarray((np.clip((L - .55) / 3.2, 0, 1) ** .8 * 255 + .5).astype('u1')).save(path + '_light.png')

def insides(path, k=256):
    """Four by two rooms, each square: what one sees through a window by day. The second picture says what burns at night."""
    r = np.random.default_rng(12); W, G = [], []
    for i in range(8):
        y, x = np.mgrid[0:k, 0:k] / k; d = np.maximum(np.abs(x - .5), np.abs(y - .45)) * 2; back = lin(hexc(('#6b5f50', '#5a6266', '#7a6a55', '#565049')[i % 4])); c = back * (.10 + .30 * np.exp(-((x - .3) ** 2 + (y - .8) ** 2) * 5))[..., None] * np.where(d > .62, 1.6, 1.0)[..., None]; g = np.zeros((k, k, 3)); lamp = np.exp(-((x - .62) ** 2 + (y - .35) ** 2) * 14)
        if i % 3 == 0: g = lin(hexc('#ffc98a')) * (.25 + lamp)[..., None] * (.4 + .6 * (d < .62))[..., None]
        cloth = lin(hexc(('#c9bda6', '#8d9a94', '#b59a86', '#cfcac0')[r.integers(4)])); a = (.10, .34, .5, .22, .0, .28, .42, .16)[i]; fold = .72 + .28 * np.sin(x * 2 * np.pi * 15 + np.sin(y * 5) * .4); m = (x < a) | (x > 1 - a * .8); c = np.where(m[..., None], cloth * fold[..., None] * (.55 + .45 * y)[..., None], c); g = np.where(m[..., None], g.max((0, 1)) * cloth * fold[..., None] * .5, g)
        if i in (4, 7): e = (.55, .30)[i == 7]; q = (y * 26 % 1); m = y < e; c = np.where(m[..., None], lin(hexc('#b9b2a2')) * (.55 + .5 * q)[..., None], c); g = np.where(m[..., None], g * .15, g)
        W.append(c); G.append(g)
    lay = lambda Q: np.vstack([np.hstack(Q[:4]), np.hstack(Q[4:])]); os.makedirs(os.path.dirname(path) or '.', exist_ok=True); [Image.fromarray((srgb(lay(Q)) * 255 + .5).astype('u1')).save(f'{path}_{t}.png') for t, Q in (('color', W), ('glow', G))]

if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if '=' not in x]; o = dict(x.split('=') for x in sys.argv[1:] if '=' in x)
    if len(a) < 2: sys.exit(__doc__)
    if a[0] == 'make':
        for name in a[2:] or MAKE:
            n = int(o.get('size', 512 if name == 'bark' else 1024)); C, H, R = MAKE[name](n); p = os.path.join(a[1], name); write(p, C, H, R, SPAN[name]); f, bad = check(p); print(f'{name}: {SPAN[name]:g} m a side, {n / SPAN[name]:.0f} dots a meter  {f}'); [print('  LOOK  ' + b) for b in bad]
    elif a[0] == 'world':
        import subprocess
        d = a[1]; me = [sys.executable, os.path.abspath(__file__)]; os.makedirs(d, exist_ok=True); plan = d + '/weather.json'; json.dump(dict(holes=[], ledges=[[0, 3, 24], [0, 6, 24], [0, 9, 24]], pipes=[3.1, 9.7, 17.2], age=.6), open(plan, 'w')); jobs = [['make', d, k] for k in MAKE] + [['road', d + '/road', '7.5', '40'], ['front', d + '/weather', '24', '12', plan], ['insides', d + '/insides'], ['ripples', d + '/ripples'], ['edges', d + '/edges']]; run = []; many = max(1, min(4, (os.cpu_count() or 2) // 2))
        for j in jobs:
            if len(run) == many: run.pop(0).wait()
            run.append(subprocess.Popen(me + j, stdout=subprocess.DEVNULL))
        [q.wait() for q in run]; print(f'{len(jobs)} surfaces for streets of any country in {d}')
    elif a[0] == 'road': road(a[1], float(a[2]), float(a[3]), int(o.get('seed', 3))); print(a[1] + '_years.png')
    elif a[0] == 'front': front(a[1], float(a[2]), float(a[3]), json.load(open(a[4])), int(o.get('seed', 4))); print(a[1] + '_years.png')
    elif a[0] == 'town': town(a[1], int(o.get('size', 1024))); print(a[1] + '_color.png, _glow.png, _orm.png')
    elif a[0] == 'edges': edges(a[1]); print(a[1] + '_color.png, _normal.png, _orm.png')
    elif a[0] == 'ripples': ripples(a[1]); print(a[1] + '_normal.png, _light.png')
    elif a[0] == 'insides': insides(a[1]); print(a[1] + '_color.png, _glow.png')
    elif a[0] == 'check': f, bad = check(a[1]); print(f); [print('  LOOK  ' + b) for b in bad]; sys.exit(bool(bad))
    else: sys.exit(__doc__)
