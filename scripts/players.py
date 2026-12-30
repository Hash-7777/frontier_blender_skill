#!/usr/bin/env python3
# Made by Seif Hashish.
"""An orchestra that can be afraid. Every player is a person with a bow and not a tone: his own pitch, his own vibrato, his own stroke,
his own instrument. Soft is dark, loud is bright. sound_kit.py has the clean instruments; these are the ones for dread, chase and relief.

    from players import *
    m = Score(30, seed=4)                                            thirty seconds, its own room
    m.chord(0, 6, ['D2', 'A2'], -32, .2, rise=2)                     two notes, held, hardly there
    m.sign(5.5, -26)                                                 a half tone down, low: the sign of the thing that is near
    m.rise(8, 4, 'D3', 'Ab3', 15, -17)                               four seconds, fifteen half tones up, nearer and nearer
    m.nothing(12, 12.6)                                              before the blow: nothing at all, the room is cut too
    m.stab(12.6, -13); m.run(13.4, 20, ((0, 0), (17, 2)), .145, -21, -17)      the blow; then a run that stumbles
    m.tune([(22, 'A4'), (22.8, 'D5')], lambda n: piano_(n, wow=0), -26)
    print(m.feel(8, 12)); m.into(s)                                  measured, and laid under the film (s = Sound of sound_kit.py)

  section(note, d, dyn)   bowed strings, k players on one line      melody([(note, seconds)])   one bow, the finger slides
  swarm(low, high, d)     k players who each go their own way       brass(note, d, dyn)         heavy horns, they tear when loud
  metal(hz, d)            a bowed bowl with water in it             thin(note, d, beat)         the top of a string, almost air
  piano_(note, wow)       an old upright, wow: how far out of tune  box(note)                   a music box
  pizz(note)  skin(hz)  sub(hz, d)                                  a plucked string, a drum, a floor

dyn and slide are numbers or curves [(0..1, value), ...]. Loudness is in dB by the loudest tenth of a second (at_dB of sound_place.py).
This file holds the players, not the piece. `python3 players.py out.wav` lets every one of them play once. Needs numpy and scipy."""
import math, os, sys
import numpy as np
from scipy.signal import fftconvolve
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sound_kit import SR, band, high, low, norm, note, secs, sweep
from sound_place import at_dB, loud
TAU = 2 * np.pi; G = np.random.default_rng(1)
def seed(k):
    """The same number, the same players on the same evening."""
    global G; G = np.random.default_rng(k)
up = lambda n, k: 69 + 12 * math.log2(note(n) / 440) + k          # k half tones over a note
def curve(c, n, p=1): return np.full(n, float(c)) if np.isscalar(c) else np.interp(np.linspace(0, 1, n), [a for a, _ in c], [b for _, b in c]) ** p
def sway(n, hz):          # a slow hand that never repeats, about -1 to 1
    k = max(4, int(n / SR * hz) + 5); y = G.standard_normal(k); u = np.linspace(0, k - 3.001, n); i = u.astype(int); w = u - i; w = w * w * (3 - 2 * w); return y[i] * (1 - w) + y[i + 1] * w
def saw(f):
    dt = f / SR; ph = (np.cumsum(dt) + G.random()) % 1.0; y = 2 * ph - 1; a = ph < dt; t = ph[a] / dt[a]; y[a] -= t + t - t * t - 1; b = ph > 1 - dt; t = (ph[b] - 1) / dt[b]; y[b] -= t * t + t + t + 1; return y, ph
#            where the wood answers (Hz, dB, width in octaves), where it stops
WOOD = dict(violin=([(285, 5, .18), (460, 6, .16), (560, 5, .14), (1150, -4, .4), (2500, 6, .45)], 5200, 190), viola=([(225, 5, .18), (360, 6, .16), (610, 4, .2), (1100, 2, .3), (1900, 5, .45)], 4300, 125), cello=([(98, 4, .2), (178, 6, .16), (225, 4, .14), (380, 4, .2), (640, 3, .3), (1700, 5, .5)], 3500, 62), bass=([(62, 5, .25), (105, 6, .2), (210, 4, .25), (430, 3, .3), (1100, 4, .5)], 2600, 38))
_w = {}
def wood_(x, kind, k):          # every player owns another instrument
    m = 1 << int(np.ceil(np.log2(len(x) + 2400))); key = (kind, k % 7, m)
    if key not in _w:
        pk, top, bot = WOOD[kind]; f = np.maximum(np.fft.rfftfreq(m, 1 / SR), 1); q = np.random.default_rng(k % 7 + 40); db = sum((g + q.normal(0, 1.2)) * np.exp(-(np.log2(f / (c * (1 + q.normal(0, .03)))) / w) ** 2) for c, g, w in pk); fine = np.interp(np.log2(f), np.linspace(5, 14, 60), q.normal(0, 2.4, 60)); _w.clear() if len(_w) > 60 else 0
        _w[key] = 10 ** ((db + fine * (f > bot)) / 20) / (1 + (f / top) ** 3.2) * (f / bot) ** 2 / (1 + (f / bot) ** 2)
    return np.fft.irfft(np.fft.rfft(x, m) * _w[key])[:len(x)]
def strokes(n, rate):          # tremolo: a short bow back and forth, never two the same, nobody together
    y = np.zeros(n); t = G.random() / rate
    while int(t * SR) < n: d = 1 / rate * float(np.clip(G.normal(1, .13), .6, 1.5)); i = int(t * SR); m = min(int(d * SR), n - i); u = np.arange(m) / max(1, int(d * SR)); y[i:i + m] = (.30 + .70 * np.clip(u / .16, 0, 1) * np.clip((1 - u) / .35, 0, 1)) * G.uniform(.62, 1); t += d
    return low(y, 90)
def player(f, dyn, kind, k, vib=.5, trem=0.0, pont=0.0, air=.05):
    n = len(f); c = G.normal(0, 6) + 4 * sway(n, .5) + vib * 15 * (1 + .35 * sway(n, .8)) * np.sin(TAU * np.cumsum(5.3 + G.normal(0, .25) + .35 * sway(n, .7)) / SR + G.uniform(0, 6)) * np.clip(np.arange(n) / SR / .45, 0, 1) - 22 * np.exp(-np.arange(n) / (.035 * SR))
    s_, ph = saw(f * 2 ** (c / 1200)); e = np.clip(dyn * (1 + .10 * sway(n, 1.3)), 0, 1.2); nz_ = G.standard_normal(n) * (.35 + 1.3 * (ph < .22))
    a, b = low(s_, 750), low(s_, 2300); w1 = np.clip(1.25 - 1.9 * e, 0, 1); w3 = np.clip(1.5 * e - .55, 0, 1); y = a * w1 * 1.25 + b * (1 - w1) * (1 - w3) + s_ * w3 * .95          # soft is dark, loud is bright
    if pont: d_ = int(SR / float(np.mean(f)) * .11) + 2; z = np.concatenate([np.zeros(d_), s_[:-d_]]); y = y * (1 - .75 * pont) + pont * (high(s_ - z, 1100) * 1.5 + .10 * high(nz_, 1600))          # at the bridge: glass and scratch
    y = y + nz_ * air * (.5 + e) * (1 + 1.5 * pont); y = wood_(y, kind, k); return y * e * (strokes(n, G.uniform(11, 13.5)) if trem >= 1 else (1 - trem + trem * strokes(n, G.uniform(11, 13.5))) if trem else 1)
def spread(L, wide=.9, at=0.0):          # where they sit
    n = max(map(len, L)); o = np.zeros((n, 2)); K = len(L)
    for i, y in enumerate(L): p = float(np.clip(at + wide * ((i + .5) / K * 2 - 1), -1, 1)); a = (p + 1) * np.pi / 4; dl = int(abs(p) * 14); L_ = y * np.cos(a); R_ = y * np.sin(a); o[:len(y), 0] += L_ if p <= 0 else np.concatenate([np.zeros(dl), L_[:len(y) - dl]]); o[:len(y), 1] += R_ if p >= 0 else np.concatenate([np.zeros(dl), R_[:len(y) - dl]])
    return o
def kind_(hz): return 'bass' if hz < 70 else 'cello' if hz < 190 else 'viola' if hz < 330 else 'violin'
def ends(n, rise, fall): t = np.arange(n) / SR; return np.clip(t / max(.004, rise), 0, 1) ** 1.3 * np.clip((n / SR - t) / max(.004, fall), 0, 1) ** 1.5
def section(n_, d, dyn=.4, k=4, kind=None, slide=0.0, rise=.4, fall=.5, at=None, wide=.35, **q):          # one line, k players. slide: half tones over the length
    f0 = note(n_); kd = kind or kind_(f0); n = int(d * SR); f = f0 * 2 ** (curve(slide, n) / 12); at = dict(violin=-.55, viola=.10, cello=.45, bass=.60)[kd] if at is None else at; L = []
    for i in range(k): m = int(G.uniform(0, .045) * SR * min(1, rise * 3)); y = player(f, curve(dyn, n), kd, i + int(f0) % 5, **q); L.append(np.concatenate([np.zeros(m), y])[:n] * ends(n, rise, fall))
    return spread(L, wide, at)
def melody(ns, k=1, dyn=.45, kind=None, at=0.0, wide=.2, **q):          # [(note, seconds)]: one bow, the finger slides a little from note to note
    d = sum(b for _, b in ns); n = int(d * SR); f = np.zeros(n); e = np.ones(n); i = 0
    for nm, b in ns: m = int(b * SR); f[i:i + m] = note(nm); j = np.arange(n) - i; e *= 1 - .30 * np.exp(-(j / (.035 * SR)) ** 2) * (i > 0); i += m
    f[i:] = note(ns[-1][0]); w = int(.055 * SR); f = np.exp(np.convolve(np.pad(np.log(f), w // 2, 'edge'), np.hanning(w) / np.hanning(w).sum(), 'same')[w // 2:w // 2 + n]); kd = kind or kind_(float(np.median(f))); L = [player(f, curve(dyn, n) * e, kd, i + 3, vib=q.get('vib', .8), air=q.get('air', .06), pont=q.get('pont', 0.0)) * ends(n, q.get('rise', .18), q.get('fall', .5)) for i in range(k)]; return spread(L, wide, at)
def swarm(lo, hi, d, k=14, dyn=.5, move=0.0, wander_=1.6, trem=1, pont=.5, rise=.3, fall=.2, speed=.9, wide=1.0):          # nobody plays the same note, and nobody keeps his
    n = int(d * SR); a, b = 12 * np.log2(note(lo) / 440), 12 * np.log2(note(hi) / 440); L = []; o = G.permutation(k); mv = curve(move, n)
    for i in range(k): f = 440 * 2 ** ((a + (b - a) * (o[i] + G.uniform(.2, .8)) / k + mv * G.uniform(.75, 1.25) + wander_ * sway(n, speed)) / 12); y = player(f, curve(dyn, n) * G.uniform(.75, 1.1), kind_(float(np.median(f))), i, vib=.25, trem=trem, pont=pont * G.uniform(.5, 1.3), air=.07); L.append(y * ends(n, rise * G.uniform(.6, 1.4), fall))
    return spread(L, wide)
def brass(n_, d, dyn=.5, k=3, slide=0.0, rise=.3, fall=.4, growl_=0.0, at=-.2, wide=.4):
    f0 = note(n_); n = int(d * SR); e = curve(dyn, n) * ends(n, rise, fall); c = 200; m = n // c + 2; ec = np.interp(np.arange(m) * c, np.arange(n), e); L = []; H = [h for h in range(1, 27) if f0 * h < 5200]
    for i in range(k):
        f = f0 * 2 ** ((curve(slide, n) + (G.normal(0, 5) + 5 * sway(n, .9) + 6 * sway(n, 5) * .4 - 40 * np.exp(-np.arange(n) / (.05 * SR))) / 100) / 12); ph = TAU * np.cumsum(f) / SR; y = np.zeros(n)
        for h in H: g = np.exp(-np.log(h) * (2.9 - 2.35 * np.clip(ec, 0, 1.1))) * (1 / (1 + (f0 * h / (500 + 3400 * np.clip(ec, 0, 1.1))) ** 2)); g = g * (.55 + .9 * np.exp(-(np.log2(f0 * h / 480) / .7) ** 2)) ; y += np.sin(h * ph + h * .2) * np.interp(np.arange(n), np.arange(m) * c, g)
        fl_ = 1 + growl_ * np.sin(TAU * np.cumsum(25 + 3 * sway(n, 3)) / SR); L.append((y + .012 * band(G.standard_normal(n), 300, 2500)) * e * fl_ * (1 + .06 * sway(n, 6)))
    return spread(L, wide, at)
def metal(f, d, bend_=60, hard=.3):          # it is bowed at the rim, and the water in it moves
    n = int(d * SR); b = bend_ * (.6 * np.sin(TAU * np.arange(n) / SR * G.uniform(.25, .45) + G.uniform(0, 6)) + .6 * sway(n, .8)); o = np.zeros((n, 2)); e = ends(n, .45 * d, .5 * d)
    for i, r in enumerate((1, 1.37, 1.83, 2.41, 3.09, 3.92, 4.71, 5.83)):
        if f * r > 9000: break
        for ch in (0, 1): ph = TAU * np.cumsum(f * r * (1 + G.normal(0, .002)) * 2 ** (b * G.uniform(.7, 1.3) / 1200)) / SR; o[:, ch] += np.sin(ph) * np.clip(.5 + .55 * sway(n, 1.6), 0, 1.5) * (.9 if i else .5) / (1 + i * .42)
    o += hard * .12 * np.stack([sweep(G.standard_normal(n), lambda v: f * 2.4 * (1 + .1 * math.sin(9 * v)), .10) for _ in (0, 1)], 1); return o * e[:, None]
def thin(n_, d, beat=0.0, rise=.6, fall=.6, at=-.3): n = int(d * SR); f = note(n_); L = [(np.sin(TAU * np.cumsum(f * 2 ** ((q + 3 * sway(n, .7) + 5 * np.sin(TAU * 5.6 * np.arange(n) / SR + G.uniform(0, 6))) / 1200)) / SR) + .10 * np.sin(TAU * 2 * f * np.arange(n) / SR) + .10 * norm(band(G.standard_normal(n), f * .93, f * 1.07))) * (1 + .12 * sway(n, 2)) * ends(n, rise, fall) for q in (0, beat, beat * -.6)]; return spread(L, .3, at)
_h = np.random.default_rng(8).normal(0, 1, 128)          # how far each key has gone: the same key is always wrong in the same way
def piano_(n_, wow=1.0, soft=.6, d=2.2):
    f0 = note(n_); t = secs(d * 1.9); n = len(t); key_ = int(round(69 + 12 * math.log2(f0 / 440))); w = wow * (6 * np.sin(TAU * .62 * t + G.uniform(0, 6)) + 5 * sway(n, 1.1)) + wow * 9 * _h[key_ % 128]; o = np.zeros((n, 2))
    for c, (l, r) in zip((-8 * wow - .8, 0, 7 * wow + .9), ((.8, .5), (.7, .7), (.5, .8))):
        for h in range(1, 13):
            f = f0 * h * math.sqrt(1 + .0005 * h * h)
            if f > 8500: break
            y = np.sin(TAU * np.cumsum(f * 2 ** ((c + w) / 1200)) / SR + G.uniform(0, 6)) / h ** (1.0 + soft) * (.75 * np.exp(-t * (1.7 / d + h * .9)) + .25 * np.exp(-t * (.55 / d + h * .22))); o[:, 0] += y * l; o[:, 1] += y * r
    o = o * (1 - np.exp(-t * (330 - 190 * soft)))[:, None]; o = o / np.abs(o).max(); kn = low(G.standard_normal(n), 700) * np.exp(-t * 55); kn = kn / np.abs(kn).max(); o += (.16 * kn + .05 * np.sin(TAU * 96 * t) * np.exp(-t * 22))[:, None]; return o * np.minimum(1, np.arange(n)[::-1] / 4000)[:, None]
def box(n_, wow=1.0):          # a steel tine, a small wooden case
    f = note(n_) * 2 ** (wow * 11 * _h[int(note(n_)) % 128] / 1200); t = secs(1.9); y = np.sin(TAU * f * t * (1 + 0)) * np.exp(-t * 3.0) + .45 * np.sin(TAU * f * 1.003 * t + 1) * np.exp(-t * 3.6) + .22 * np.sin(TAU * f * 2.01 * t) * np.exp(-t * 7) + .20 * np.sin(TAU * min(f * 6.27, 15000) * t) * np.exp(-t * 28); c = band(G.standard_normal(len(t)), 700, 3800) * np.exp(-t * 190); y = y * (1 - np.exp(-t * 3000)) + .22 * c / np.abs(c).max() + .10 * np.sin(TAU * 410 * t) * np.exp(-t * 50); p = G.uniform(.35, .65); return np.stack([y * math.cos(p * np.pi / 2), y * math.sin(p * np.pi / 2)], 1)
def pizz(n_, d=.5, snap=.2): f = note(n_); t = secs(d * 3); y = sum(np.sin(TAU * f * h * math.sqrt(1 + .0003 * h * h) * t + G.uniform(0, 1)) / h ** .9 * np.exp(-t * (1 / d * 1.4 + h * 2.6)) for h in range(1, 18) if f * h < 6000) * (1 - np.exp(-t * 700)); y = wood_(y, kind_(f), int(G.integers(7))); y = y / np.abs(y).max() + snap * norm(band(G.standard_normal(len(t)), 700, 4200) * np.exp(-t * 130)); return spread([y], 0, G.uniform(.1, .6))
def skin(f=54, d=.55, stick=.5): t = secs(d * 3); y = sum(a * np.sin(TAU * (f * r * t + .55 * r * (1 - np.exp(-t * 24))) + G.uniform(0, 1)) * np.exp(-t / (d * q)) for r, a, q in ((1, 1, .8), (1.59, .55, .45), (2.14, .38, .32), (2.65, .25, .25), (3.5, .16, .15))); c = band(G.standard_normal(len(t)), 180, 2600) * np.exp(-t * 48); return spread([np.tanh(1.3 * y) + stick * c / np.abs(c).max()], 0, G.uniform(-.25, .25))
def sub(f, d, dyn=1.0, rise=1.0, fall=1.0): n = int(d * SR); q = f * (1 + .004 * sway(n, .3)); ph = TAU * np.cumsum(q) / SR; y = (np.sin(ph) + .42 * np.sin(2 * ph + 1) + .20 * np.sin(3 * ph) + .10 * np.sin(5 * ph)) * (1 + .22 * sway(n, .45)) * curve(dyn, n) * ends(n, rise, fall); return np.stack([y, y], 1)
def hall(ring=2.6, dark=1.0, d=None, sd=5):          # the room the players sit in
    q = np.random.default_rng(sd); n = int(ring * 1.25 * SR); t = np.arange(n) / SR; o = []
    for ch in (0, 1):
        x = q.standard_normal(n); y = low(x, 420) * 1.6 * np.exp(-6.9 * t / (ring * 1.15)) + band(x, 420, 2600) * np.exp(-6.9 * t / ring) + band(x, 2600, 7500) * .6 / dark * np.exp(-6.9 * t / (ring * .45)); y = high(y * np.clip((t - .018) / .05, 0, 1), 70)
        for k in range(7): i = int((.012 + .011 * k + q.uniform(0, .006)) * SR); y[i:i + 40] += q.uniform(-1, 1) * 2.2 * np.exp(-np.arange(40) / 9)
        o.append(y / np.sqrt((y ** 2).sum()))
    return np.stack(o, 1)

class Score:
    """A page of music with its own room. Everything is put at a second and at a loudness."""
    def __init__(s, seconds, seed_=1, ring=2.4, seed=None): s.n = int(seconds * SR) + 1; s.dry = np.zeros((s.n, 2)); s.wet = np.zeros((s.n, 2)); s.cuts = []; s.ring = ring; s.made = None; globals()['seed'](seed_ if seed is None else seed)
    def put(s, t, y, dB, room=.5):
        y = at_dB(y, dB); i = int(t * SR); y = y[-i:] if i < 0 else y; i = max(0, i); y = y[:max(0, s.n - i)]; s.dry[i:i + len(y)] += y; s.wet[i:i + len(y)] += y * room; s.made = None
    def chord(s, t, d, notes, dB, dyn=.35, room=.6, k=3, **q):
        Y = [at_dB(section(n, d, dyn, k, **q), -20) for n in notes]; o = np.zeros((max(map(len, Y)), 2))
        for y in Y: o[:len(y)] += y
        s.put(t, o, dB, room)
    def tune(s, notes, player, dB, room=.6):
        """[(second, note)] or [(second, note, louder by)]; player: what makes one note, piano_ or box or your own."""
        for t, n, *g in notes: s.put(t, player(n), dB + (g[0] if g else 0), room)
    def sign(s, t, dB, gap=.42, high_='Eb2', dyn=.6):
        """Half a tone down in the low strings. Play it only when the thing is near: soon it tells what the picture does not show."""
        o = np.zeros((int((gap + 1.6) * SR), 2))
        for n, x, d in ((high_, 0, gap + .12), (up(high_, -1), gap, 1.1)):
            y = section(n, d, [(0, dyn), (.25, dyn * .8), (1, .1)], 5, 'cello', rise=.03, fall=.35 if x else .08, air=.10); z = section(up(n, -12), d, [(0, dyn), (1, .1)], 3, 'bass', rise=.03, fall=.35 if x else .08); m = min(len(y), len(z)); i = int(x * SR); o[i:i + m] += y[:m] * .8 + z[:m]
        s.put(t, o, dB, .5)
    def stab(s, t, dB, d=.9, low_='A5', high_='A6', deep=True, drum=True):
        """All of them at once, as high and as hard as they can."""
        s.put(t, swarm(low_, high_, d, 16, [(0, 1.1), (.12, .95), (1, .35)], [(0, 0), (.1, 1.5), (1, -2)], .8, 1, .7, .004, d * .5, 2.5), dB); s.put(t, swarm('A4', 'Eb5', d, 8, [(0, 1.1), (1, .4)], 0, .5, 1, .6, .004, d * .5), dB - 3)
        if deep: s.put(t, brass('D1', d * 1.6, [(0, 1.05), (.2, .8), (1, .2)], 3, 0, .01, d, .25), dB - 1); s.put(t, brass('Ab2', d * 1.3, [(0, 1.0), (1, .2)], 2, 0, .01, d * .8), dB - 5)
        if drum: s.put(t, skin(46, .9, .7), dB + 1, .4); s.put(t + .012, skin(61, .6, .6), dB - 2, .4)
    def rise(s, t, d, low_, high_, by, dB1, k=14, d0=.15, d1=1.0, steep=2.0, pont=.5):
        """It comes nearer: louder, higher, harsher, and it never arrives. End it with nothing(), not with a blow."""
        U = np.linspace(0, 1, 9); s.put(t, swarm(low_, high_, d, k, [(u, d0 + (d1 - d0) * u ** steep) for u in U], [(u, by * u ** 1.3) for u in U], 1.0, 1, pont, d * .25, .02), dB1)
    def run(s, t0, t1, keys, grid, dB0, dB1, hush=(), pat=(0, 0, 1, 0, 0, 6, 0, 1, 0, 0, 1, 0, 8, 6)):
        """Low strings and drums that run: seven quick notes counted 3, 2, 2, so the foot never finds the ground. keys: ((second, half tones over D), ...)."""
        k, t, end = 0, t0, t1 - .03
        while t < end:
            u = (t - t0) / (t1 - t0); root = ([r for a, r in keys if t >= a - 1e-6] or [keys[0][1]])[-1]; q = pat[k % len(pat)]; hard = k % 7 in (0, 3, 5); g = dB0 + (dB1 - dB0) * u + (0 if hard else -5) - (6 if any(a < t < b for a, b in hush) else 0); d = min(grid * (1.15 if hard else .85), end - t + .02)
            s.put(t, section(up('D2', root + q), d, .95 if hard else .7, 3, 'cello', rise=.006, fall=.04, vib=0, air=.14, wide=.5), g, .22); s.put(t, section(up('D1', root + (q if q < 7 else 0)), d, .9, 2, 'bass', rise=.006, fall=.04, vib=0, air=.12), g - 2, .2); hard and s.put(t, skin(52 if k % 7 == 0 else 63, .32, .7), g + (1 if k % 7 == 0 else -3), .25); k += 1; t += grid
    def nothing(s, a, b): s.cuts.append((a, b)); s.made = None
    def sound(s):
        """The whole page in stereo, with its room, and with its silences cut out of the room as well."""
        if s.made is None:
            ir = hall(s.ring, 1.2); o = s.dry + np.stack([fftconvolve(s.wet[:, c], ir[:, c])[:s.n] for c in (0, 1)], 1) * .55; o = high(o, 30); o = o - .42 * low(o, 85); a = np.arange(s.n) / SR
            for x, y in s.cuts: o *= (1 - np.clip((a - x) / .018, 0, 1) * np.clip((y - a) / .010, 0, 1))[:, None]
            s.made = o
        return s.made
    def into(s, film, dB=0.0): m = s.sound(); n = min(s.n, film.n); film.bus['music'][:n] += m[:n] * 10 ** (dB / 20); return film
    def feel(s, a, b): return feel(s.sound()[int(a * SR):int(b * SR)])
def feel(x):
    """(middle in hertz, how rough 0..1, blows a second): dread is dark and slow, terror bright, rough and dense."""
    x = x.mean(1) if x.ndim == 2 else x; C, Q, W = [], [], [];
    for i in range(0, max(1, len(x) - SR // 2), SR // 2):
        s = x[i:i + SR // 2]; F = np.abs(np.fft.rfft(s * np.hanning(len(s)))); f = np.fft.rfftfreq(len(s), 1 / SR); e = np.sqrt(np.maximum(low(band(s, 300, 6000) ** 2, 400), 0)); E = np.abs(np.fft.rfft((e - e.mean()) * np.hanning(len(e)))); W.append((s ** 2).mean() + 1e-12); C.append((F * f).sum() / (F.sum() + 1e-12)); Q.append(np.sqrt((E[(f > 30) & (f < 150)] ** 2).sum()) / (np.sqrt((E[(f > 1) & (f < 400)] ** 2).sum()) + 1e-12))
    H = 480; e = 10 * np.log10(np.convolve(x ** 2, np.ones(H * 3) / (H * 3), 'same')[::H] + 1e-9); r = e[6:] - e[:-6]; hit = [i for i in range(1, len(r) - 1) if r[i] > 6 and r[i] >= r[i - 1] and r[i] > r[i + 1]]; hit = [h for k, h in enumerate(hit) if not k or h - hit[k - 1] > 8]; w = np.array(W) * (np.array(W) > max(W) * 1e-3); return round(float((np.array(C) * w).sum() / w.sum())), round(float((np.array(Q) * w).sum() / w.sum()), 2), round(len(hit) / (len(x) / SR), 1)

if __name__ == '__main__':          # a listening test: everybody once
    import wave
    out = []
    for name, y in (('section, soft', section('D2', 2, .2)), ('section, loud', section('D2', 2, .95)), ('melody', melody([('A3', .5), ('D4', .5), ('E4', 1)])), ('swarm', swarm('C5', 'G5', 2, dyn=[(0, .2), (1, 1)], move=6)), ('brass', brass('D2', 2, [(0, .2), (1, 1)])), ('metal', metal(262, 2.5)), ('thin', thin('A5', 2, 25)), ('piano, right', piano_('A4', 0)), ('piano, old', piano_('A4', 2)), ('box', box('A5')), ('pizz', pizz('D2')), ('skin', skin())): f = feel(y); out += [at_dB(y, -18)[:int(2.6 * SR)], np.zeros((SR // 4, 2))]; print(f'{name:14s} {len(y) / SR:4.1f} s   middle {f[0]:5d} Hz   rough {f[1]:.2f}')
    if len(sys.argv) > 1: y = np.concatenate(out); y = y / np.abs(y).max() * .7; w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype('<i2').tobytes()); w.close(); print(sys.argv[1])
