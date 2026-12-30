# Made by Seif Hashish.
"""What an old house is made of, for eyes that come close: sawn boards under a hundred years of varnish, block-printed paper, carved panels, a trodden carpet.
The pictures come from scripts/old_pictures.py (run it once, both words, into cache/old of your film); dirt, damp and wear are laid over them by where a thing stands in the house,
so no two boards are alike and dirt lies where hands, feet and water leave it.

  oldwood(name, ax)              ax 0 1 2: along which side of the piece the tree grew
  oldpaper(name, ground, ink_)   the wall, in world height: the floor is z = 0
  oldrunner(name, long)          a carpet
  raised(name, w, h, m, place)   a raised panel in its molding, for doors and wall panels
  grain(objs)                    last of all: gives every wooden piece the grain of its longest side"""
import os, math, bpy
from bl_kit import *
from surfaces import Surface, N
OLD = os.path.join(os.environ.get('FILM', '.'), 'cache/old')
def _img(s, name, vec, color, ext):
    x = s.n.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(os.path.join(OLD, name), check_existing=True); x.extension = ext; s.l.new(vec, x.inputs[0])
    if color: return x.outputs[0]
    x.image.colorspace_settings.name = 'Non-Color'; q = s.n.new('ShaderNodeSeparateColor'); s.l.new(x.outputs[0], q.inputs[0]); return [N(s.t, o) for o in q.outputs]
def _world(s):
    g = s.n.new('ShaderNodeNewGeometry'); a, b = s.n.new('ShaderNodeSeparateXYZ'), s.n.new('ShaderNodeSeparateXYZ'); s.l.new(g.outputs['Position'], a.inputs[0]); s.l.new(g.outputs['Normal'], b.inputs[0]); return [N(s.t, o) for o in a.outputs] + [N(s.t, b.outputs[2])]
def oldwood(name, ax, dark=.25, tint='#160b05'):
    """ax: along which side of the piece the tree grew. Every piece is cut from another place of the board."""
    s = Surface(name); r = N(s.t, s.n.new('ShaderNodeObjectInfo').outputs['Random']); g = (s.x, s.y, s.z); al = g[ax]; ac = g[(ax + 1) % 3] + g[(ax + 2) % 3]; v = s.at(ac * 2.0 + r * 37.0, al * (1 / 1.5) + r * 11.3, 0.0); col = _img(s, 'wood.png', v, True, 'MIRROR'); H_, Q_, cz = _img(s, 'wood-d.png', v, False, 'MIRROR')
    wx, wy, wz, nz = _world(s); W_ = s.at(wx, wy, wz); grip = wz.step(.74, .98) * wz.step(1.12, 1.42, 1, 0) * s.noise(5, 5, .65, .3, None, W_).step(.36, .64); kick = wz.step(.03, .46, 1, 0) * s.noise(7, 6, .7, .4, None, W_).step(.32, .62); drip = s.noise(16, 4, .6, .2, (1, 1, .06), W_).step(.58, .74); dirt = s.crevice(.022).step(.12, .75); dust = nz.step(.55, .92) * s.noise(3.5, 5, .6, .3, None, W_).step(.22, .75); soot = s.noise(1.3, 6, .62, .6, None, W_).step(.44, .72)
    return s.done(s.color(col, (r * .30 + dark, tint), (soot * .42, '#0c0704'), (drip * .40, '#0a0604'), (grip * .55, '#0b0604'), (kick * .62, '#0b0805'), (dirt * .88, '#050302'), (dust * .55, '#5a5246')), Q_ * 1.05 + dust * .3 + dirt * .2 - grip * .12, [(H_, .0013), (s.noise(9, 4, .6, .3), .0016)], spec=.34)
def oldpaper(name='paper', ground='#9a8450', ink_='#1f2a1b'):
    """Printed wallpaper on a wall that stands in the world's height: damp from above, rubbed at the hand's height, torn in places down to the plaster."""
    s = Surface(name, True); a = s.y + s.x; k = a * (1 / .53); no = k.floor(); jog = ((no * 12.9898).sin() * 43758.5).frac(); v = s.at(k, s.z * (1 / .6625) + jog * .010, 0.0); ink, rel, st_ = _img(s, 'damask.png', v, False, 'REPEAT'); seam = (k.frac() - .5).abs(); sm = seam.step(.4955, .4992); lift = seam.step(.478, .4975)
    run = s.noise(5.5, 5, .62, .25, (1, 1, .045)).step(.53, .74); top = s.z.step(1.5, 2.7); br = s.noise(.9, 6, .65, .5); wet = (run * (top * .75 + .25) + br.step(.54, .70) * .8).min(1.0); ring_ = (br - .555).abs().step(0, .012, 1, 0); old = s.noise(2.4, 5).step(.35, .7); mold = s.cells(30).step(.10, .34, 1, 0) * s.noise(1.6, 5, .7).step(.58, .70) * top
    big = s.noise(1.15, 8, .68, .6); tear = big.step(.618, .624) * s.noise(7, 4).step(.30, .42); lip = (big - .614).abs().step(0, .014, 1, 0) * s.noise(23, 4, .7).step(.42, .66); crack = s.cells(3.4, True).step(0, .010, 1, 0); rub = s.z.step(.95, 1.02) * s.z.step(1.25, 1.75, 1, 0) * s.noise(2.6, 5, .65).step(.36, .66); damp = s.noise(.75, 7, .70, .8).step(.48, .72); foot = s.z.step(.95, 1.40, 1, 0); soot = s.z.step(1.9, 2.75); wr = s.noise(2.1, 4, .6, .9, (1, 1, .35)); keep = 1 - tear
    return s.done(s.color(ground, (jog * .22, '#6f6038'), (st_.step(.30, .78, 1, 0) * .42, '#5f4f2b'), (old * .40, '#7c6a3e'), (ink * (1 - old * .32) * .92, ink_), (wet * .58, '#46311a'), (ring_ * .55, '#2c1c0c'), (mold * .85, '#0e0f0a'), (damp * .55, '#211b0f'), (rub * .50, '#17120a'), (foot * .45, '#171209'), (soot * .60, '#120f09'), (sm * .75, '#1c170d'), (tear, '#75694f'), (tear * crack * .6, '#251f15'), (tear * s.noise(9, 5).step(.45, .7) * .6, '#4a4030'), (lip * .5, '#231c10')), .90 - wet * .10 - ink * .02 * keep, [(wr, .0085), (lift * keep, .0016), (rel * keep, .0010), (st_ * keep, .00022), (keep, .0026), (1 - tear * crack, .0010)], spec=.16, sheen=.12)
def oldrunner(name='runner', long=8.0):
    """A narrow carpet .76 m wide along y, 'long' meters, its middle in the middle of the thing: woven rows, a border, a path trodden down the center."""
    L = long; s = Surface(name); y = s.y + (L / 2 + .1); k = s.x.abs(); ink, rel, st_ = _img(s, 'damask.png', s.at(s.x * (1 / .20) + .5, y * (1 / .25), 0.0), False, 'REPEAT'); fld = k.step(.262, .2635, 1, 0); b1 = k.step(.268, .2695) * k.step(.276, .2775, 1, 0) + k.step(.352, .3535) * k.step(.360, .3615, 1, 0); bz = (((y * (1 / .062)).frac() - .5).abs() * 2 - ((k - .314) * (1 / .036)).abs()).step(-.06, .06) * k.step(.280, .2815) * k.step(.348, .3495, 1, 0)
    wd = float(os.environ.get('RES', '1920x1080').split('x')[0]) / 1920; near = N(s.t, s.n.new('ShaderNodeCameraData').outputs['View Distance']).step(.42 * wd, 1.05 * wd, 1, 0); th = ((y * 1700).sin() * .5 + .5) * ((s.x * 1500).sin() * .5 + .5) * near + (1 - near) * s.noise(240, 3, .6) * .5; W_ = s.at(s.x, y, 0.0)
    worn = ((s.x * s.x * -30).exp()) * s.noise(1.5, 6, .65, .3, None, W_).step(.30, .62); rows = s.noise(1, 3, .6, 0, None, s.at(s.x * .6, y * 55, 0.0)).step(.35, .70); dirt = s.noise(1.7, 7, .68, .6, None, W_).step(.50, .64); ed = k.step(.345, .38); fr = s.noise(30, 4, .7, 0, None, W_)
    return s.done(s.color('#5a1a14', (rows * .40, '#3c100d'), (ink * fld * .80, '#b08a4a'), ((b1 + bz).min(1.0) * .78, '#a07c42'), (rel * fld * .18, '#1d2a2c'), (worn * .62, '#6a5442'), (fr.step(.40, .70) * .22, '#2a0b09'), (th * .38, '#170504'), (dirt * .72, '#130907'), (ed * .5, '#1a0c09'), (s.noise(5, 6, .7, 0, None, W_).step(.44, .72) * .50, '#574c3f')), .95, [(th, .0014), (rows, .0007), (ink, .0006), (s.noise(3, 3), .010)], sheen=.25, spec=.12)
RING = [(0, 0), (.0035, 0), (.0050, -.0022), (.0085, -.0040), (.0125, -.0044), (.0150, -.0085), (.0195, -.0118), (.0240, -.0128), (.0300, -.0130), (.0320, -.0112), (.0600, -.0032), (.0618, -.0008), (.0640, -.0004)]
def raised(name, w, h, m, place):
    """A raised panel in its molding: nested frames, each a little farther in and at another depth. place(x, z, d) says where a point of the panel stands."""
    k = min(1.0, min(w, h) / 2 / .075); v = [place(sx * (w / 2 - i * k), sz * (h / 2 - i * k), d) for i, d in RING for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; n = len(RING); f = [(4 * r + q, 4 * r + (q + 1) % 4, 4 * r + 4 + (q + 1) % 4, 4 * r + 4 + q) for r in range(n - 1) for q in range(4)] + [(4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1)]; c = Vector(place(0, 0, 0)); return_ = mesh(name, [tuple(Vector(p) - c) for p in v], f, m); return_.location = c; return return_
GR = {}
def grain(objs=None):
    """Call it last: every piece whose material is named 'wood' or 'leaf' (a door leaf) gets the wood whose grain runs along its longest side."""
    for o in objs or bpy.data.objects:
        if o.type != 'MESH' or not o.data.materials or not o.data.materials[0]: continue
        nm = o.data.materials[0].name
        if nm not in ('wood', 'leaf'): continue
        d = [max(c[i] for c in o.bound_box) - min(c[i] for c in o.bound_box) for i in range(3)]; ax = 2 if o.name.startswith(('field', 'raised')) else d.index(max(d)); k = (nm, ax)
        if o.name.startswith('raised') and len(o.data.materials) == 1:          # a molding is cut from a strip: over and under the panel its grain lies flat
            h_ = 0 if d[0] > d[1] else 1; k2 = (nm, h_)
            if k2 not in GR: GR[k2] = oldwood(nm + 'xyz'[h_], h_, *DARKS[nm])
            o.data.materials.append(GR[k2]); [setattr(o.data.polygons[4 * r_ + q_], 'material_index', 1) for r_ in range(len(RING) - 1) for q_ in (0, 2)]
        if ax == 2: continue
        if k not in GR: GR[k] = oldwood(nm + 'xyz'[ax], ax, *DARKS[nm])
        o.data.materials[0] = GR[k]
DARKS = dict(wood=(.28, '#150b05'), leaf=(.06, '#1e1007'))
