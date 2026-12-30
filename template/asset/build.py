# Made by Seif Hashish.
"""An old hurricane lantern, 32 cm tall. The full model and the light one come out of the same numbers: parts(1) has every bevel, screw and wire, parts(0) only
what changes the outline. Replace it with your own thing; keep the two functions."""
import os, sys; sys.path.insert(0, os.environ['KIT'])
from bl_kit import *
from surfaces import Surface, brass
import matter          # wear on edges, dirt in hollows


def painted(name='old paint', color='#6d0d0b'):
    """Enamel that has hung in a shed for sixty years: chipped at the edges to dark metal, rust under it, soot near the flame."""
    s = Surface(name); edge = s.edge(); chips = (s.noise(70, 6, .68, .5) + edge * .26).step(.585, .625); rust = s.noise(120, 6, .7, .6).step(.42, .62); run = s.noise(44, 5, .6, .3, (1, 1, .10)).step(.60, .80); dirt = s.hollow() * .8 + s.noise(20, 6, .7).step(.55, .85) * .35; soot = s.z.step(.215, .275) * s.noise(26, 5).step(.32, .70); fine = s.scratches(90)
    return s.done(s.color(color, (s.noise(14, 5).step(.40, .75) * .6, '#3f0908'), (run * .5, '#2f0f0a'), (dirt * .7, '#160d0a'), (chips, '#34302d'), (chips * rust, '#6e3418'), (soot * .8, '#0b0908')), .24 + s.noise(30, 5).step(.35, .75) * .16 + chips * .30 + soot * .35 + dirt * .25 + fine * .08, [((1 - chips), .00030), (s.noise(420, 3), .00004), (s.noise(9, 3), .0007)], metal=chips * (1 - rust) * .85, coat=.25)
def iron(name='wire'):
    s = Surface(name); r = s.noise(130, 6, .7, .5).step(.44, .66); return s.done(s.color('#5a5753', (r, '#5d331c'), (s.crevice(.004).step(.2, .9) * .6, '#120d0a')), .40 + r * .4, [(s.noise(300, 4), .00012)], metal=(1 - r) * .95)
def glass(name='glass'): return matter.pane(name, (.86, .92, .88), .30)


def arc(r, z, a, b, n, y=0.0): return [(r * math.cos(t), y, z + r * math.sin(t)) for t in [a + (b - a) * i / n for i in range(n + 1)]]
def parts(full):
    N = lambda hi, lo: hi if full else lo; paint, metal, wire = (painted(), brass('old brass', '#8f6a2b', '#5c3d16', '#241709'), iron()) if full else (None,) * 3; O = []; turn = lambda n, p, m, hi=96, lo=16, sm=30, **k: O.append(lathe(n, p, m, N(hi, lo), sm, **k)) or O[-1]
    # the tank: two pressed halves and the rolled seam between them
    tank = [(0, .004), (.052, .004), (.054, 0), (.0585, 0), (.0605, .002), (.0605, .006), (.0635, .010), (.0665, .018), (.0665, .024), (.0688, .0248), (.0688, .0276), (.0665, .0284), (.0655, .036), (.061, .044), (.050, .0505), (.034, .0545), (.022, .0565), (0, .0565)]
    turn('tank', tank if full else [(0, .001), (.0595, .001), (.0665, .016), (.0675, .0262), (.0655, .036), (.052, .0495), (.022, .0565), (0, .0565)], paint, lo=20)
    # filler cap with a milled rim, and the wheel that turns the wick
    c = turn('cap', [(0, .0130), (.0085, .0130), (.0102, .0118), (.0106, .0100), (.0106, .0030), (.0096, .0020), (.0070, 0), (0, 0)] if full else [(0, .013), (.0100, .0122), (.0106, .002), (0, .001)], metal, 40, 8); c.location = (.0385, -.0215, .0475); c.rotation_euler = (math.radians(14), math.radians(24), 0)
    if full: [O.append(box('milling', (.0011, .0016, .0062), (0, 0, 0), metal, .0003)) or setattr(O[-1], 'parent', c) or setattr(O[-1], 'location', (.0108 * math.cos(a), .0108 * math.sin(a), .0064)) or setattr(O[-1], 'rotation_euler', (0, 0, a)) for a in [2 * math.pi * i / 26 for i in range(26)]]
    w = turn('wheel', [(0, .0036), (.0092, .0036), (.0100, .0028), (.0100, .0008), (.0092, 0), (0, 0)] if full else [(0, .0036), (.0099, .0032), (.0099, .0004), (0, 0)], metal, 36, 8); w.rotation_euler = (math.pi / 2, 0, 0); w.location = (0, -.0520, .0705); O.append(tube('stem', [(0, -.050, .0705), (0, -.035, .0705), (0, -.012, .0705)], .0016, wire, N(12, 4)))
    # burner: a drum with air holes, a rim, the dome over the wick
    turn('burner', [(.0200, .0550), (.0225, .0565), (.0225, .0600), (.0208, .0612), (.0208, .0800), (.0225, .0812), (.0350, .0830), (.0372, .0842), (.0372, .0868), (.0350, .0880), (.0250, .0880), (.0232, .0945), (.0180, .1010), (.0105, .1050), (.0092, .1052), (.0092, .1035), (0, .1035)] if full else [(.0215, .0555), (.0212, .0810), (.0372, .0845), (.0368, .0878), (.0245, .0882), (.0110, .1048), (0, .1040)], metal, 72, 14)
    if full: [O.append(lathe('hole', [(0, .0004), (.0021, .0004), (.0027, 0), (.0027, -.0004)], mat('hole', '#050403', .9), 14)) or setattr(O[-1], 'rotation_euler', (0, math.pi / 2, a)) or setattr(O[-1], 'location', (.0208 * math.cos(a), .0208 * math.sin(a), z)) for z, k in ((.0660, 0), (.0745, .5)) for a in [2 * math.pi * (i + k) / 14 for i in range(14)]]
    O.append(box('wick', (.0125, .0022, .0060), (0, 0, .1062), mat('wick', '#2a211a', .95) if full else None, N(.0006, 0)))
    # the globe
    g = turn('globe', [(.0290, .0880), (.0300, .0900), (.0355, .1020), (.0405, .1180), (.0425, .1350), (.0410, .1530), (.0365, .1700), (.0320, .1820), (.0310, .1870)] if full else [(.0295, .0885), (.0405, .1175), (.0422, .1410), (.0355, .1725), (.0310, .1870)], glass() if full else glass('clear'), 96, 14, 60); g['clear'] = True
    # hood and chimney
    turn('hood', [(.0300, .1860), (.0345, .1870), (.0365, .1885), (.0365, .1905), (.0330, .1925), (.0285, .1985), (.0280, .2040), (.0300, .2060), (.0470, .2105), (.0490, .2120), (.0490, .2140), (.0465, .2152), (.0290, .2190), (.0262, .2230), (.0258, .2380), (.0275, .2395), (.0400, .2425), (.0418, .2440), (.0410, .2458), (.0250, .2540), (.0120, .2585), (0, .2595)] if full else [(.0300, .1865), (.0365, .1895), (.0283, .2005), (.0300, .2060), (.0490, .2128), (.0275, .2200), (.0260, .2390), (.0418, .2442), (.0230, .2550), (0, .2595)], paint, 96, 18)
    if full: [O.append(box('slot', (.0010, .0060, .0100), (0, 0, 0), mat('slot', '#060403', .9), .0018)) or setattr(O[-1], 'location', (.0260 * math.cos(a), .0260 * math.sin(a), .2305)) or setattr(O[-1], 'rotation_euler', (0, 0, a)) for a in [2 * math.pi * i / 12 for i in range(12)]]
    t = turn('ring', [(.0050, 0), (.0066, .0012), (.0066, .0028), (.0050, .0040), (.0036, .0028), (.0036, .0012), (.0050, 0)], wire, 28, 6) if full else None; t and setattr(t, 'location', (0, 0, .2590))
    # the two flat tubes that carry the air, and give a lantern its outline
    for s in (-1, 1):
        P = [(s * .0545, 0, .0410), (s * .0660, 0, .0540), (s * .0715, 0, .0800), (s * .0725, 0, .1300), (s * .0705, 0, .1800), (s * .0630, 0, .2080), (s * .0440, 0, .2165), (s * .0270, 0, .2175)]; q = tube('side', P, lambda u: .0062, paint, 20) if full else rail(P, .0064, 6); O.append(q)
        for v in q.data.vertices: v.co.y *= 1.35
        O.append(tube('ear', [(s * .0700, 0, .1905), (s * .0765, 0, .1905), (s * .0800, 0, .1905)], .0030, wire, N(16, 5)))
        if full: [O.append(lathe('rivet', [(0, .0014), (.0016, .0011), (.0024, 0)], metal, 18)) or setattr(O[-1], 'location', (s * .0725, -.0084, z)) or setattr(O[-1], 'rotation_euler', (math.pi / 2, 0, 0)) for z in (.090, .165)]
    # the wire cage round the globe, and the handle
    for z, r in ((.1120, .0455), (.1580, .0462)): L = [(r * math.cos(a), r * math.sin(a), z) for a in [2 * math.pi * i / N(24, 10) for i in range(N(24, 10) + 1)]]; O.append(tube('hoop', L, .00125, wire, N(10, 3)) if full else rail(L, .0014))
    for a in [math.pi / 4 + math.pi / 2 * i for i in range(4)]: L = [(r * math.cos(a), r * math.sin(a), z) for r, z in ((.0370, .0860), (.0455, .1120), (.0475, .1360), (.0462, .1580), (.0365, .1890))]; O.append(tube('cage', L, .00125, wire, 10) if full else rail(L, .0014))
    H = arc(.0800, .1905, math.pi * .965, math.pi * .035, N(26, 11), -.0); H = [(-.0790, 0, .1880)] + [(x, y, .1905 + (z - .1905) * 1.42) for x, y, z in H] + [(.0790, 0, .1880)]; O.append(tube('handle', H, .0018, wire, N(14, 4)) if full else rail(H, .0020))
    if full: O.append(tube('grip', [(x, y, z) for x, y, z in H if abs(x) < .030], .0048, mat('grip', '#2b1a10', .6, bump=((60, .0004, 5),), rough_var=.15), 20))
    else: O.append(rail([p for p in H if abs(p[0]) < .030], .0048, 5))
    return O
def rail(P, r, n=3):
    """A wire for a game: one ring of three points at each corner, no more."""
    v, f = [], []; P = [Vector(p) for p in P]; loop = (P[0] - P[-1]).length < 1e-6; P = P[:-1] if loop else P; k = len(P); flat = sum(((P[i] - P[0]).cross(P[i + 1] - P[0]) for i in range(1, k - 1)), Vector()); side = flat.normalized() if flat.length > 1e-9 else None
    for i, p in enumerate(P):
        a, b = P[(i - 1) % k] if loop or i else p, P[(i + 1) % k] if loop or i < k - 1 else p; d = (b - a).normalized(); side = (side - d * side.dot(d)).normalized() if side else d.orthogonal().normalized(); up = d.cross(side); v += [tuple(p + (side * math.cos(t) + up * math.sin(t)) * r) for t in [2 * math.pi * q / n for q in range(n)]]
    f = [(i * n + q, i * n + (q + 1) % n, ((i + 1) % k) * n + (q + 1) % n, ((i + 1) % k) * n + q) for i in range(k if loop else k - 1) for q in range(n)] + ([] if loop else [tuple(range(n))[::-1], tuple(range((k - 1) * n, k * n))]); return mesh('rail', v, f)


def high(): return parts(1)
def low(): return parts(0)
