#!/usr/bin/env python3
# Made by Seif Hashish.
"""Where a sound is. Every place answers in its own way; what stands behind a wall or round a corner loses its edge; far things lose their air.

    from sound_place import there, at_dB, engine
    y = there(x, az=-70, dist=6, place='hall', hid=1)      two channels, for headphones and for speakers
    y = there(x, az=lambda u: -60 + 120 * u, dist=lambda u: 5 - 4 * u, place='room')      it passes by

  az    degrees round the listener's head: 0 ahead, 90 at the right ear, 180 behind; a number, or a function of 0 to 1
  dist  meters, a number or a function; hid  0 in sight, 1 behind a closed door
  PLACE hall, room, workshop, stairs, open (a field), ear (right beside the head): add your own, the numbers are explained above them

    engine(x)   (beat, times a second, middle in hertz): is there one even beat in a growl or a snarl? Over .42 it sounds like a motor, not like a throat. Break the beat up.

    heard(voice, rest)   [(from, to, dB)]: how far a voice stands over everything else, only in what a phone can play. Under 3 it is hidden, 6 and more is clear.
    sings(x)      0 to 1: how much of it is a pitch. A voice that is all air and tearing is measured loud and still nobody hears a voice; .5 and more is a throat

    python3 sound_place.py heard voice.wav rest.wav      the same for two files of the same length

Which loudness for what, from quiet to loud: a breath -34, steps -30, a door -24, a voice -20, a scare -10. Needs numpy and scipy."""
import os, sys
import numpy as np
from scipy.signal import fftconvolve
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sound_kit import SR, band, high, low

def around(x, az, reach=1.0):
    """One sound to two ears: the far ear hears it later (up to .66 ms), softer and duller; from behind both hear less of the air."""
    n = len(x); u = np.linspace(0, 1, n); a = np.radians(np.array([az(q) for q in np.linspace(0, 1, 64)]) if callable(az) else np.full(64, float(az))); a = np.interp(u, np.linspace(0, 1, 64), a); s = np.sin(a); back = np.clip(-np.cos(a), 0, 1); dull = low(x, 2600); x = x * (1 - .45 * back) + low(x, 5200) * (.45 * back); t = np.arange(n); out = []
    for side in (-1, 1): away = np.clip(-s * side, 0, 1); d = away * .00066 * SR; h = np.interp(t - d, t, x, left=0) * (1 - .62 * away) + np.interp(t - d, t, dull, left=0) * (.40 * away); out.append(h * (1 - .30 * away) * reach)
    return np.stack(out, 1)
_g = np.random.default_rng(77); _ir = {}
#            how long it rings, how bright, first walls (seconds, how much), a note the room adds, how much of it
PLACE = dict(hall=(.95, 3600, [(.0058, .62), (.0117, .50), (.0171, .40), (.0236, .33), (.0292, .27), (.046, .30), (.061, .20), (.083, .24)], 172, .30), room=(.34, 2700, [(.0042, .42), (.0079, .36), (.0121, .30), (.0177, .2)], 118, .22), workshop=(1.9, 5200, [(.011, .24), (.019, .20), (.031, .17), (.044, .10), (.067, .09)], 64, .26), stairs=(2.4, 4400, [(.011, .4), (.024, .35), (.041, .3)], 92, .30), open=(.10, 5000, [(.007, .10)], 0, .05), ear=(.06, 6000, [(.0016, .30)], 0, .06))
def answer(p):
    if p not in _ir:
        ring, hz, walls, note, _ = PLACE[p]; n = int((ring * 1.15 + .02) * SR); t = np.arange(n) / SR; o = []
        for ear in (0, 1):
            y = np.zeros(n)
            for q, (a, g) in enumerate(walls): i = int((a * (1 + .05 * (ear if q % 2 else 1 - ear))) * SR); y[i:i + 60] += g * (1 if q % 2 == ear else .62) * np.exp(-np.arange(60) / 4.)[:max(0, n - i)]
            tail = _g.standard_normal(n) * np.exp(-6.9 * t / ring) * np.clip((t - .012) / .03, 0, 1) * .055; hi = low(tail, hz) * np.exp(-3.0 * t / ring) + low(tail, hz * .35); y = low(y, hz * 1.3) + hi; y = y + (band(y, note * .84, note * 1.2) * .9 if note else 0); o.append(high(y, 60))
        k = np.stack(o, 1); deep = low(k, 320); k = k - deep + deep.mean(1, keepdims=True); m = np.abs(np.fft.rfft(k, 1 << 17, axis=0)) ** 2; f = np.fft.rfftfreq(1 << 17, 1 / SR); _ir[p] = k / np.sqrt(m[(f > 110) & (f < 5000)].mean(0))[None]          # each ear for itself, over the notes that matter: else the room leans to one side and drowns where a sound comes from. The deep notes reach both ears alike
    return _ir[p]
def there(x, az=0.0, dist=2.0, place='hall', hid=0.0):
    x = np.asarray(x, 'f8'); D = float(np.mean(dist(np.linspace(0, 1, 9)))) if callable(dist) else float(dist); g = np.array([1 / (1 + (dist(u) / 2.4) ** 1.35) for u in np.linspace(0, 1, 64)]) if callable(dist) else np.full(64, 1 / (1 + (D / 2.4) ** 1.35)); x = low(x, 16000 / (1 + D / 7)) if D > 2 else x
    if hid > 0: x = x * (1 - hid) ** 1.5 + low(x, 1500 - 1000 * hid) * (1 - .35 * hid)
    dry = around(x, az, 1.0) * np.interp(np.linspace(0, 1, len(x)), np.linspace(0, 1, 64), g)[:, None] * (1 - .55 * hid); k = answer(place); amt = PLACE[place][4] * (.75 + .5 * hid) * (.55 + .45 * min(1.0, D / 6)); wet = np.stack([fftconvolve(x, k[:, c]) for c in (0, 1)], 1) * amt * (.45 + .55 / (1 + D / 9)); out = wet; out[:len(dry)] += dry; return out
def loud(y):
    """The loudest tenth of a second in dB, with the weight an ear gives it."""
    m = y.mean(1) if y.ndim == 2 else y; f = np.diff(m, prepend=0) * .5 + m * .35; n = 5760; return 10 * np.log10(np.convolve(f ** 2, np.ones(n) / n, 'same').max() + 1e-12)
def at_dB(y, dB):
    """The same sound at this loudness: set every sound by its loudest tenth, never by its peak."""
    return y * 10 ** ((dB - loud(y)) / 20)

def engine(x):
    x = x.mean(1) if x.ndim == 2 else np.asarray(x, 'f8'); H = 120; e = np.sqrt(np.convolve(x ** 2, np.ones(H) / H, 'same'))[::H]; fs = SR / H; e = e - np.convolve(e, np.ones(41) / 41, 'same'); best = at = 0; W = int(.5 * fs)
    for i in range(0, max(1, len(e) - W), W // 2):
        w = e[i:i + W]; w = w - w.mean(); a = np.correlate(w, w, 'full')[len(w) - 1:]
        if a[0] <= 1e-12: continue
        a = a / a[0] / (1 - np.arange(len(a)) / len(a) + 1e-9); lo, hi = int(fs / 60), int(fs / 8); seg = a[lo:hi]; k = int(np.argmax(seg)) if len(seg) else 0
        if 0 < k < len(seg) - 1 and seg[k] > best: best = float(seg[k]); at = fs / (lo + k)
    X = np.abs(np.fft.rfft(x)) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR); m = f > 30; return round(best, 2), round(at), round(float(np.exp((np.log(f[m]) * X[m]).sum() / (X[m].sum() + 1e-12))))

def heard(voice, rest, step=.25, floor=-42):
    m = lambda x: band((x.mean(1) if x.ndim == 2 else np.asarray(x, 'f8')), 500, 6000); H = int(step * SR); lv = lambda x: 10 * np.log10((x[:len(x) // H * H].reshape(-1, H) ** 2).mean(1) + 1e-9); a, b = lv(m(voice)), lv(m(rest)); n = min(len(a), len(b)); out, k = [], 0
    while k < n:
        if a[k] > floor:
            j = k
            while j + 1 < n and a[j + 1] > floor: j += 1
            i = k + int(np.argmax(a[k:j + 1])); out.append((round(k * step, 2), round((j + 1) * step, 2), round(float(a[i] - b[i]), 1))); k = j
        k += 1
    return out
def sings(x):
    x = band(x.mean(1) if x.ndim == 2 else np.asarray(x, 'f8'), 70, 6000); n = int(.04 * SR); w = np.hanning(n); own = np.fft.irfft(np.abs(np.fft.rfft(w, 4 * n)) ** 2)[:n // 2]; own = own / own[0]; P, E = [], []
    for i in range(0, len(x) - n, n // 2): r = np.fft.irfft(np.abs(np.fft.rfft(x[i:i + n] * w, 4 * n)) ** 2)[:n // 2]; E.append(r[0]); P.append(min(1.0, float((r / (own + 1e-9) / (r[0] + 1e-12))[SR // 1500:SR // 80].max())))
    return round(float(np.median(np.array(P)[np.array(E) >= np.median(E)])), 2) if P else 0.0

if __name__ == '__main__' and sys.argv[1:2] == ['heard']:
    import wave
    def rd(p): w = wave.open(p); return np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, w.getnchannels()).mean(1) / 32768
    for a, b, d in heard(rd(sys.argv[2]), rd(sys.argv[3])): print(f'{a:7.2f} to {b:7.2f} s   {d:+5.1f} dB   ' + ('hidden' if d < 3 else 'clear' if d >= 6 else 'just heard'))
elif __name__ == '__main__':          # a listening test: a knock walks round the head in every place
    import wave
    t = np.arange(int(.12 * SR)) / SR; knock = np.sin(2 * np.pi * 180 * t) * np.exp(-t / .02) + band(np.random.default_rng(1).standard_normal(len(t)), 600, 3000) * np.exp(-t / .006) * .5; out = []
    for p in PLACE:
        for az in (-90, 0, 90, 180): y = there(np.r_[knock, np.zeros(int(.5 * SR))], az, 2.5, p); L, R = (y ** 2).sum(0); out.append(y[:int(.7 * SR)]); print(f'{p:9s} {az:4d} degrees   left over right {10 * np.log10(L / R):+5.1f} dB   rings {len(y) / SR - .62:.2f} s')
    y = np.concatenate([np.pad(o, ((0, int(.7 * SR) - len(o)), (0, 0))) for o in out]); y = y / np.abs(y).max() * .7; to = sys.argv[1] if len(sys.argv) > 1 else 'places.wav'; w = wave.open(to, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype('<i2').tobytes()); w.close(); print(to)
