#!/usr/bin/env python3
# Made by Seif Hashish.
"""Big water, made from its causes. No recording is needed. Every call gives two channels; set its loudness with at_dB of sound_place.py.

    from water_sound import leaves, comes, lands
    a = leaves(3.6)                              it is pulled away: the weight, the suck, stones that roll after it, gulps at the posts, foam that dies, drips. Keep almost nothing for half a second behind it
    b = comes(4.8, far=lambda t: 55 - 9.5 * t)   it comes back. far: meters at every second. Loudness and brightness follow from it: far away only the low half is heard
    c = lands(4.4, shut=True)                    it hits; shut: from behind a door, so only the low half comes through

    python3 water_sound.py test.wav              the three in a row, and how loud each part is

Needs numpy and scipy. Take the music down by a third to a half while it is over somebody, and check with sound_place.heard(): 6 dB and more over the rest."""
import os, sys
import numpy as np
from scipy.signal import fftconvolve
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sound_kit import SR, band, low, secs, sweep, write
from sound_place import around
r = np.random.default_rng(5)
n_ = lambda d: int(d * SR); full = lambda x: x / (np.percentile(np.abs(x), 99.8) + 1e-9); noise = lambda d, a, b: np.stack([band(r.standard_normal(n_(d)), a, b) for _ in (0, 1)], 1); over = lambda d, *K: np.interp(np.linspace(0, 1, n_(d)), *zip(*K))[:, None]
def uneven(d, hz, deep):
    """1 to 1 - deep, about hz times a second, never twice the same: no two surges are alike."""
    y = np.interp(np.arange(n_(d)) / SR * hz, np.arange(int(d * hz) + 6), r.random(int(d * hz) + 6)); m = max(3, n_(.6 / hz)); w = np.hanning(m); y = np.convolve(np.pad(y, m // 2, 'edge'), w / w.sum(), 'same')[m // 2:m // 2 + n_(d)]; y = (y - y.min()) / (np.ptp(y) + 1e-9); return (1 - deep + deep * y)[:, None]
def knocks(d, when, hz, rings, many):
    """Many small hard things that hit each other: stones, spray on planks. when: how dense, over the length; hz and rings: the notes they have and how long each rings."""
    y = np.zeros((n_(d), 2)); c = np.cumsum(over(d, *when)[:, 0]); at = np.minimum(np.searchsorted(c / c[-1], r.random(many)), n_(d) - 1); g, pan, kind = np.exp(r.normal(-1.2, .8, many)), r.uniform(-.9, .9, many), r.integers(0, len(hz), many)
    for i, (f, q) in enumerate(zip(hz, rings)):
        t = secs(q * 7); m = kind == i; tr = np.zeros((n_(d), 2)); np.add.at(tr, (at[m], 0), g[m] * (1 - np.maximum(0, pan[m]))); np.add.at(tr, (at[m], 1), g[m] * (1 + np.minimum(0, pan[m]))); y += np.stack([fftconvolve(x, np.sin(2 * np.pi * f * t) * np.exp(-t / q))[:n_(d)] for x in tr.T], 1)
    return full(y)
def _put(y, t, x, g): i = int(t * SR); m = min(len(x), len(y) - i); m > 0 and y.__setitem__(slice(i, i + m), y[i:i + m] + x[:m] * g)
def leaves(d=3.6):
    k = d / 3.6; slide = lambda f, w: np.stack([sweep(r.standard_normal(n_(d)), f, w)[:n_(d)] for _ in (0, 1)], 1); y = .46 * full(slide(lambda v: 230 - 150 * v, .8) * uneven(d, 2.2, .5) * over(d, (0, 0), (.17, .55), (.44, 1), (.70, .75), (.86, .15), (1, 0)))
    y += .52 * full(slide(lambda v: 2300 * (1 - v) ** 1.3 + 260, .75) * uneven(d, 3.6, .72) * over(d, (0, 0), (.14, .75), (.33, 1), (.58, .8), (.78, .22), (.95, 0)))          # the suck, falling as it runs off
    y += .40 * knocks(d, ((0, 0), (.05, .05), (.17, .5), (.36, 1), (.58, .8), (.75, .25), (.89, 0), (1, 0)), (640, 910, 1240, 1690, 2270, 3050, 3900), (.010, .008, .007, .006, .004, .003, .0025), int(1500 * k)) + .26 * knocks(d, ((0, 0), (.11, 0), (.3, 1), (.64, .7), (.8, 0), (1, 0)), (190, 260, 350, 470), (.030, .024, .018, .014), int(46 * k))
    y += .20 * full(noise(d, 4200, 12000) * (.35 + knocks(d, ((0, 1), (1, .6)), (5200, 7400), (.0012, .0009), int(5200 * k))) * over(d, (0, 0), (.2, .7), (.53, 1), (.75, .55), (.97, 0)))
    for _ in range(int(17 * k)):          # gulps: a pocket of air that is let in, and its note runs up
        q = r.uniform(.07, .17); t = secs(q * 2); x = np.sin(2 * np.pi * np.cumsum(r.uniform(95, 210) * (1 + 1.5 * (t / q) ** 1.6)) / SR) * np.sin(np.pi * np.clip(t / (q * 1.4), 0, 1)) ** 1.3 + .30 * band(r.standard_normal(len(t)), 300, 1500) * np.exp(-((t - q) / (.4 * q)) ** 2); _put(y, d * (.14 + .60 * r.random()), around(x / np.abs(x).max(), r.uniform(-75, 75)), r.uniform(.10, .27))
    for _ in range(int(26 * k)): t = secs(.16); f = r.uniform(420, 1300); x = np.sin(2 * np.pi * np.cumsum(f * (1 + .8 * t / .16)) / SR) * np.exp(-t * 42); _put(y, d * (.5 + .48 * r.random()), around(x, r.uniform(-80, 80)), r.uniform(.03, .10))
    return y
def comes(d=4.8, far=lambda t: 55 - 9.5 * t, full_at=11.0):
    t = np.linspace(0, d, n_(d)); D = np.maximum(3.0, np.array([far(q) for q in np.linspace(0, d, 200)], 'f8')); near = (full_at / np.interp(t, np.linspace(0, d, 200), D))[:, None]; y = np.zeros((n_(d), 2)); on = np.clip(np.minimum(t / .9, (d - t) / .05), 0, 1)[:, None]
    for a, b, g, p, hz, deep in ((22, 62, .34, .55, 1.4, .35), (62, 240, .85, .75, 2.4, .42), (240, 900, 1.45, .95, 3.4, .50), (900, 3200, 1.55, 1.25, 4.6, .55), (3200, 11000, 1.15, 1.65, 6.0, .60)):
        x = full(noise(d, a, b)) * uneven(d, hz, deep) * np.minimum(1.35, near ** p)
        if 200 < a < 1000: q = low(np.abs(r.standard_normal(n_(d))), 55); x = x * (.62 + .38 * q / q.mean())[:, None]          # it tears
        y += g * x * on
    at = .9
    while at < d - .1:          # its lip comes down in pieces, oftener as it is nearer
        g = float(np.interp(at, t, near[:, 0])); q = secs(.95); x = sum(a * np.sin(2 * np.pi * r.uniform(*f) * q) * np.exp(-q / s) for f, a, s in (((34, 52), 1, .20), ((70, 110), .6, .11))); z = band(r.standard_normal(len(q)), 140, min(9000, 1500 + 6500 * g)) * (1 - np.exp(-q * 60)) * np.exp(-q * 5.2); x = x / np.abs(x).max() * .9 + z / np.abs(z).max() * .75; _put(y, at, around(x / np.abs(x).max(), r.uniform(-75, 75)), .85 * min(1.1, g)); at += r.uniform(.22, .42) / max(.35, min(1.6, g))
    w = np.stack([sweep(r.standard_normal(n_(d)), lambda v: 240 + 520 * v ** 1.5, .28)[:n_(d)] for _ in (0, 1)], 1); y += .30 * full(w * uneven(d, 3, .6) * np.minimum(1, near)) * on          # the air it pushes ahead
    return y / max(1.0, np.abs(y).max())
def lands(d=4.4, shut=True):
    t = secs(d); y = np.zeros((n_(d), 2)); x = np.sin(2 * np.pi * 28 * t) * np.exp(-t * 1.9) + .6 * np.sin(2 * np.pi * 58 * t) * np.exp(-t * 7) + .4 * np.sin(2 * np.pi * 131 * t) * np.exp(-t * 12); _put(y, 0, np.stack([x, x], 1), .8); body = full(noise(d, 30, 210)) * uneven(d, 2.0, .5) + .42 * full(noise(d, 210, 760)) * uneven(d, 3.0, .6); y += .45 * body * over(d, (0, 0), (.014, 1.25), (.13, .85), (.35, .5), (.67, .22), (1, 0))
    top = full(noise(d, 900, 9000)) * uneven(d, 9, .5) * over(d, (0, 0), (.014, 1), (.10, .5), (.36, .08), (1, 0)); y += top * (.16 if shut else .75); y += (0 if shut else .5) * full(noise(d, 300, 2400)) * uneven(d, 5, .5) * over(d, (0, 0), (.014, 1), (.2, .6), (1, 0)); return y / max(1.0, np.abs(y).max())
if __name__ == '__main__':
    P = [('it leaves', leaves()), ('nothing', np.zeros((n_(.6), 2))), ('it comes', comes()), ('it lands', lands())]
    for name, x in P:
        if x.any(): m = x.mean(1); print(f'{name:10s} {len(x) / SR:.1f} s   low {10 * np.log10((band(m, 25, 200) ** 2).mean() + 1e-12):6.1f}   middle {10 * np.log10((band(m, 200, 1500) ** 2).mean() + 1e-12):6.1f}   high {10 * np.log10((band(m, 1500, 9000) ** 2).mean() + 1e-12):6.1f} dB')
    if len(sys.argv) > 1: write(sys.argv[1], np.concatenate([x for _, x in P]) * .8); print(sys.argv[1])
