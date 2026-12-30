# Made by Seif Hashish.
"""Sparks, smoke, dust, blasts, magic: effects built from a few layers, each with one job, and with their price known.

  L = [layer('flash', 1, life=.10, size=(.9, .9), look='glow', color='#fff2d0'),
       layer('sparks', 60, life=(.3, .9), speed=(4, 9), spread=180, pull=1, drag=1.2, size=(.012, .02), look='spark', color=['#fff', '#ff8a2a', '#5a0c00']),
       layer('smoke', 14, born=(.02, .12), life=(1, 1.8), speed=(.4, 1.1), up=.6, size=(.25, .5), grow=2.4, look='puff', color=['#4a4038', '#1b1a1a'])]
  E = Effect(L); E.at(t, cam)              draws the moment t (seconds). A pure function of t: any frame, any order, the same picture
  cost(L, seconds, cam)                    what it costs a game: most alive at once, layers (draw calls), times the screen is painted over
  READY['blast'](), ['embers'], ['step'], ['spell'], ['hit']      five to begin with; scripts/flipbook.py turns any of them into a sheet

A layer: count; born (first, last) when they appear; life; shape point ball disc ring line and reach; way, spread (degrees off it, 180 = everywhere), speed; pull (1 = falls like a
stone, -.1 rises), up (rises by its own heat), drag, swirl (turns a second round the way), curl (strength, size) for air that wanders; size (from, to), grow (times at the end),
fade (share of life to appear, to go), color (one or a list over its life), look glow spark puff flame ring shard, tall (a flame that stands, or a ball of fire), bright, floor (height it comes to rest on), loop (seconds).
The order of a good effect: a flash nobody can name, something fast, something slow, something that stays. Contrast of speeds is what makes it feel strong."""
import bpy, math
import numpy as np
from bl_kit import lin
from mathutils import Vector

def layer(name, count, life=(.5, 1.0), born=(0, 0), shape='point', reach=0.0, way=(0, 0, 1), spread=0.0, speed=(0, 0), pull=0.0, up=0.0, drag=0.0, swirl=0.0, curl=(0, 1), size=(.1, .1), grow=1.0, fade=(.0, .5), color='#ffffff', look='puff', bright=None, floor=None, loop=None, turn=0.0, long=.03, tall=True, at=(0, 0, 0), seed=1):
    pair = lambda v: v if isinstance(v, (tuple, list)) else (v, v); return dict(name=name, count=count, life=pair(life), born=pair(born), shape=shape, reach=reach, way=way, spread=spread, speed=pair(speed), pull=pull, up=up, drag=drag, swirl=swirl, curl=curl, size=pair(size), grow=grow, fade=fade, color=color if isinstance(color, (list, tuple)) else [color], look=look, bright=bright if bright is not None else dict(glow=6, spark=14, ring=4).get(look, 1), floor=floor, loop=loop, turn=turn, long=long, tall=tall, at=at, seed=seed)

_made = {}
def _seeds(L):
    k = id(L)
    if k in _made: return _made[k]
    r = np.random.default_rng(L['seed'] * 7919 + len(L['name'])); n = L['count']; u = lambda p: p[0] + (p[1] - p[0]) * r.random(n); w = np.array(L['way'], 'f8'); w /= np.linalg.norm(w); a = np.cross(w, (1, 0, 0) if abs(w[0]) < .9 else (0, 1, 0)); a /= np.linalg.norm(a); b = np.cross(w, a); c = 1 - r.random(n) * (1 - math.cos(math.radians(L['spread']))); f = r.random(n) * 2 * math.pi; s = np.sqrt(np.maximum(0, 1 - c * c)); d = w * c[:, None] + a * (s * np.cos(f))[:, None] + b * (s * np.sin(f))[:, None]; q = r.random(n) * 2 * math.pi; R = L['reach']
    p = {'point': lambda: np.zeros((n, 3)), 'ball': lambda: d * R * (r.random(n) ** (1 / 3))[:, None], 'disc': lambda: (a * np.cos(q)[:, None] + b * np.sin(q)[:, None]) * R * np.sqrt(r.random(n))[:, None], 'ring': lambda: (a * np.cos(q)[:, None] + b * np.sin(q)[:, None]) * (R * (.62 + .5 * r.random(n) ** .6))[:, None], 'line': lambda: w * R * (r.random(n) - .5)[:, None]}[L['shape']]()
    if L['shape'] == 'ring' and L['spread'] == 0 and L['speed'][1] > 0: d = (a * np.cos(q)[:, None] + b * np.sin(q)[:, None]) * .97 + w * .25          # a ring runs outward
    born = np.sort(u(L['born'])); _made[k] = dict(p=p + np.array(L['at']), d=d, v=u(L['speed']), life=u(L['life']), born=born, size=u(L['size']), spin=(r.random(n) - .5) * 2, id=r.random(n), w=w, a=a, b=b); return _made[k]
def _path(L, S, t):
    """Thrown with air in the way, solved, not stepped."""
    k = max(L['drag'], 1e-4); g = np.array((0, 0, -9.81 * L['pull'] + L['up'] * k)); e = (1 - np.exp(-k * t))[:, None] / k; v0 = S['d'] * S['v'][:, None]; vt = g / k; x = S['p'] + (v0 - vt) * e + vt * t[:, None] if L['drag'] > 1e-3 else S['p'] + v0 * t[:, None] + g * (t * t / 2)[:, None]
    if L['swirl']: c = np.array(L['at']); q = x - c; h = q @ S['w']; X, Y = q @ S['a'], q @ S['b']; f = L['swirl'] * 2 * math.pi * t; x = c + S['w'] * h[:, None] + S['a'] * (X * np.cos(f) - Y * np.sin(f))[:, None] + S['b'] * (X * np.sin(f) + Y * np.cos(f))[:, None]
    if L['curl'][0]: s, z = L['curl']; q = x / z + S['id'][:, None] * 3; T = t[:, None]; x = x + s * np.minimum(T * 1.5, 1) * np.stack([np.sin(2.1 * q[:, 1] + 1.3 * t) + .5 * np.sin(4.7 * q[:, 2] - 2.1 * t), np.sin(1.9 * q[:, 2] - 1.1 * t) + .5 * np.sin(5.1 * q[:, 0] + 1.7 * t), .6 * np.sin(2.3 * q[:, 0] + .9 * t) + .4 * np.sin(4.3 * q[:, 1] - 1.9 * t)], 1)
    return x
def state(L, t):
    """Everything alive at t: place, speed, size, age (0 to 1), number."""
    S = _seeds(L); a = t - S['born']; a = np.mod(a, L['loop']) if L['loop'] else a; on = (a >= 0) & (a < S['life']); i = np.nonzero(on)[0]; Q = {k: (v[i] if isinstance(v, np.ndarray) and len(v) == L['count'] and v.ndim and k not in 'wab' else v) for k, v in S.items()}; a = a[i]
    if L['floor'] is not None and len(i):          # found by halving: the moment it touches; there it stays
        lo, hi = np.zeros(len(i)), a.copy(); down = _path(L, Q, a)[:, 2] < L['floor']
        for _ in range(18): m = (lo + hi) / 2; z = _path(L, Q, m)[:, 2] < L['floor']; hi = np.where(z & (m > .01), m, hi); lo = np.where(z & (m > .01), lo, m)
        T = np.where(down, hi, a); x = _path(L, Q, T); x[:, 2] = np.maximum(x[:, 2], L['floor']); v = np.where(down[:, None], 0, (x - _path(L, Q, np.maximum(T - .004, 0))) / .004)
    else: x = _path(L, Q, a); v = (x - _path(L, Q, np.maximum(a - .004, 0))) / .004 if len(i) else x
    u = a / Q['life']; return x, v, Q['size'] * (1 + (L['grow'] - 1) * (1 - (1 - u) ** 2)), u, i, Q
def _ramp(cols, u): C = np.array([lin(c if len(c) == 7 else '#' + ''.join(x * 2 for x in c[1:])) for c in cols]); x = np.linspace(0, 1, len(C)) if len(C) > 1 else [0]; return np.stack([np.interp(u, x, C[:, k]) for k in range(3)], 1)


def _look(L):
    """One small shader for each look. The fourth number of 'tint' is how much is there, 'more' carries age and a number of its own."""
    m = bpy.data.materials.new('fx ' + L['name']); m.use_nodes = True; t = m.node_tree; n, l = t.nodes, t.links; n.clear(); m.surface_render_method = 'BLENDED'; m.use_backface_culling = False; m.use_transparency_overlap = True; out = n.new('ShaderNodeOutputMaterial'); A = lambda k: (x := n.new('ShaderNodeAttribute'), setattr(x, 'attribute_name', k))[0]; tint, more = A('tint'), A('more')
    from surfaces import N
    uv = n.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; q = n.new('ShaderNodeSeparateXYZ'); l.new(uv.outputs[0], q.inputs[0]); X, Y = N(t, q.outputs[0]) * 2 - 1, N(t, q.outputs[1]) * 2 - 1; r = (X * X + Y * Y) ** .5; have = N(t, tint.outputs['Alpha']); s = n.new('ShaderNodeSeparateColor'); l.new(more.outputs['Color'], s.inputs[0]); age, own = N(t, s.outputs[0]), N(t, s.outputs[1])
    if L['look'] == 'puff':          # smoke: a cloudy ball, eaten away from its thin places, lit from above
        v = n.new('ShaderNodeCombineXYZ'); l.new((X * .9 + own * 40).sock, v.inputs[0]); l.new((Y * .9).sock, v.inputs[1]); l.new((age * 1.1 + own * 9).sock, v.inputs[2]); z = n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = 1.15; z.inputs['Detail'].default_value = 6; z.inputs['Roughness'].default_value = .6; l.new(v.outputs[0], z.inputs[0]); c = N(t, z.outputs[0]); body = (1 - r) * 1.25 + (c - .5) * 1.9; gone = age * age * .55 + .16; a = body.step(0, 1) * 0 + (body - gone).step(0, .42); a = a * have; lamp = (Y * .5 + c * 1.4 - .30).step(.05, .95) * .85 + .22; k = n.new('ShaderNodeVectorMath'); k.operation = 'SCALE'; l.new(tint.outputs['Color'], k.inputs[0]); l.new((lamp * L['bright']).sock, k.inputs['Scale']); col, power = k.outputs[0], None
    elif L['look'] == 'flame':          # a tongue of fire: hot inside, torn at its rim, narrow at the top, the tearing runs upward
        wide = X * (1.05 + Y * .55); v = n.new('ShaderNodeCombineXYZ'); l.new((X * 1.15 + own * 40).sock, v.inputs[0]); l.new((Y * .62 - age * 1.9).sock, v.inputs[1]); l.new((age * .9 + own * 9).sock, v.inputs[2]); z = n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = 1.7; z.inputs['Detail'].default_value = 4; z.inputs['Roughness'].default_value = .52; z.inputs['Distortion'].default_value = .5; l.new(v.outputs[0], z.inputs[0]); c = N(t, z.outputs[0])
        body = (1 - (wide * wide + Y * Y * .92) ** .5) * 1.35 + (c - .5) * (1.7 + Y * .5); heat = (body - age * .62 - .06).step(0, .95) * (.35 + have * .65); a = heat.step(.02, .22) * have; k = n.new('ShaderNodeValToRGB'); e = k.color_ramp.elements; e[0].position, e[0].color = .04, (*lin(L['color'][-1]), 1); e[1].position, e[1].color = .92, (*lin(L['color'][0]), 1); [setattr(e.new(q), 'color', (*lin(w), 1)) for q, w in zip((.62, .30), L['color'][1:-1])]; l.new((heat * (1 - age * .45)).sock, k.inputs[0]); col, power = k.outputs[0], None
    else:
        a = {'glow': lambda: ((1 - r).max(0) ** 2.2), 'spark': lambda: ((1 - Y.abs()).max(0) ** 1.4) * ((1 - X.abs()).max(0) ** .7), 'ring': lambda: ((r - .84).abs() * -7 + 1).max(0) ** 1.5}[L['look']]() * have; col, power = tint.outputs['Color'], L['bright']
    e = n.new('ShaderNodeEmission'); l.new(col, e.inputs[0]); e.inputs[0].default_value = (1, 1, 1, 1); e.inputs[1].default_value = power or 1; tr = n.new('ShaderNodeBsdfTransparent'); cover = L['look'] == 'puff'; mix = n.new('ShaderNodeMixShader') if cover else n.new('ShaderNodeAddShader')
    if cover: l.new(a.min(1.0).sock, mix.inputs[0]); l.new(tr.outputs[0], mix.inputs[1]); l.new(e.outputs[0], mix.inputs[2])
    else: l.new(((heat * heat * 1.3 + .12) * a if L['look'] == 'flame' else a).__mul__(L['bright']).sock, e.inputs[1]); l.new(tr.outputs[0], mix.inputs[0]); l.new(e.outputs[0], mix.inputs[1])
    l.new(mix.outputs[0], out.inputs[0]); return m

SHARD = np.array([(-1, -.6, -.25), (.9, -.75, -.2), (.2, .95, -.15), (-.1, .05, .45)]); FACES = np.array([(0, 2, 1), (0, 1, 3), (1, 2, 3), (2, 0, 3)])
class Effect:
    def __init__(s, layers, stuff=None):
        s.L = layers; s.O = []
        for L in layers:
            o = bpy.data.objects.new('fx ' + L['name'], bpy.data.meshes.new('fx ' + L['name'])); bpy.context.scene.collection.objects.link(o); o.visible_shadow = L['look'] == 'shard'; s.O.append(o)
            if L['look'] == 'shard' and stuff: o['stuff'] = stuff.name
            s.m = getattr(s, 'm', []) + [stuff if L['look'] == 'shard' and stuff else _solid(L) if L['look'] == 'shard' else _look(L)]
    def at(s, t, cam=None):
        cam = cam or bpy.context.scene.camera; M = np.array(cam.matrix_world); right, up, eye = M[:3, 0], M[:3, 1], M[:3, 3]
        for L, o, m in zip(s.L, s.O, s.m):
            x, v, z, u, i, Q = state(L, t); me = bpy.data.meshes.new(o.data.name); old = o.data; o.data = me; bpy.data.meshes.remove(old); me.materials.append(m); k = len(i)
            if not k: continue
            a, b = L['fade']; show = np.minimum(1, np.where(a > 0, u / max(a, 1e-6), 1)) * np.minimum(1, np.where(b > 0, (1 - u) / max(b, 1e-6), 1)); order = np.argsort(-np.linalg.norm(x - eye, axis=1)); x, v, z, u, show, own, spin = [q[order] for q in (x, v, z, u, show, Q['id'], Q['spin'])]; col = _ramp(L['color'], u)
            if L['look'] == 'shard':
                w = spin * 14 * u * Q['life'][order] + own * 6; ax = np.stack([np.sin(own * 91), np.cos(own * 57), np.sin(own * 33 + 1)], 1); ax /= np.linalg.norm(ax, axis=1)[:, None]; P = SHARD[None] * (z * np.minimum(1, show * 3))[:, None, None]; c, n_ = np.cos(w)[:, None, None], np.sin(w)[:, None, None]; A = ax[:, None, :]; P = P * c + np.cross(A, P) * n_ + A * (P * A).sum(2, keepdims=True) * (1 - c) + x[:, None]; F = (FACES[None] + np.arange(k)[:, None, None] * 4).reshape(-1, 3); me.from_pydata(P.reshape(-1, 3).tolist(), [], F.tolist()); n = 4
            else:
                if L['look'] == 'spark': d = v; f = d - ((x - eye) / np.linalg.norm(x - eye, axis=1)[:, None]) * (d * (x - eye)).sum(1)[:, None] / np.linalg.norm(x - eye, axis=1)[:, None]; q = np.linalg.norm(f, axis=1); f = np.where(q[:, None] > 1e-4, f / np.maximum(q, 1e-9)[:, None], up); lx = f * (z / 2 + q * L['long'] / 2)[:, None]; e = np.cross((x - eye), f); ly = e / np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None] * (z / 2)[:, None]
                else: w = L['turn'] * spin * u * Q['life'][order] * 2 * math.pi + (own * 6.28 if L['look'] == 'flame' else 0); lx = (right * np.cos(w)[:, None] + up * np.sin(w)[:, None]) * (z / 2)[:, None]; ly = (up * np.cos(w)[:, None] - right * np.sin(w)[:, None]) * (z / 2)[:, None]
                if L['look'] == 'flame' and L['tall']: lx = right * (z * .36)[:, None] * np.sign(spin)[:, None]; ly = up * (z * .72)[:, None]
                P = np.stack([x - lx - ly, x + lx - ly, x + lx + ly, x - lx + ly], 1).reshape(-1, 3); me.from_pydata(P.tolist(), [], (np.arange(k)[:, None] * 4 + np.arange(4)).tolist()); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', np.tile([0, 0, 1, 0, 1, 1, 0, 1], k).astype('f4')); n = 4
            T = me.attributes.new('tint', 'FLOAT_COLOR', 'POINT'); T.data.foreach_set('color', np.repeat(np.c_[col, show], n, 0).astype('f4').ravel()); T = me.attributes.new('more', 'FLOAT_COLOR', 'POINT'); T.data.foreach_set('color', np.repeat(np.c_[u, own, show, np.ones(k)], n, 0).astype('f4').ravel()); me.update()
def _solid(L):
    m = bpy.data.materials.new('fx ' + L['name']); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; a = m.node_tree.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'tint'; m.node_tree.links.new(a.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .8; return m

def cost(layers, seconds, cam=None, fps=30):
    """What the game pays: how many are alive at the worst moment, how many times the whole picture is painted over (each layer of smoke over smoke is a full screen of work), draw calls."""
    cam = cam or bpy.context.scene.camera; M = np.linalg.inv(np.array(cam.matrix_world)); r = bpy.context.scene.render; w, h = r.resolution_x, r.resolution_y; f = cam.data.lens / cam.data.sensor_width * max(w, h); worst = most = 0; when = 0
    for i in range(int(seconds * fps) + 1):
        paint = n = 0
        for L in layers:
            x, v, z, u, k, _ = state(L, i / fps); n += len(k)
            if not len(k) or L['look'] == 'shard': continue
            p = (M[:3, :3] @ x.T).T + M[:3, 3]; d = np.maximum(-p[:, 2], 1e-3); s = np.minimum(z * f / d, w * 2); X, Y = p[:, 0] * f / d, p[:, 1] * f / d; wide = s if L['look'] != 'spark' else s + np.linalg.norm(v, axis=1) * L['long'] * f / d; a = np.maximum(0, np.minimum(X + wide / 2, w / 2) - np.maximum(X - wide / 2, -w / 2)) * np.maximum(0, np.minimum(Y + s / 2, h / 2) - np.maximum(Y - s / 2, -h / 2)); paint += a.sum() / (w * h)
        most = max(most, n)
        if paint > worst: worst, when = paint, i / fps
    return dict(alive=most, painted_over=round(float(worst), 2), worst_at=round(when, 2), draw_calls=len(layers))


def blast(size=1.0):
    k = size; F = ['#fff6d6', '#ffb340', '#e8490e', '#35100a']; return [layer('flash', 1, life=.12, size=2.2 * k, look='glow', color='#fff0cf', bright=5, fade=(0, 1)), layer('wave', 1, life=.30, size=.4 * k, grow=6.5, look='ring', color=['#ffe6bd', '#7a5a44'], bright=.9, fade=(0, .95)),
        layer('smoke', 20, life=(1.0, 1.85), born=(.06, .30), shape='ball', reach=.34 * k, spread=100, speed=(.5 * k, 1.6 * k), drag=2.6, up=.75 * k, size=(.60 * k, 1.05 * k), grow=1.75, look='puff', color=['#8f7f72', '#59524e', '#383635'], bright=1.0, fade=(.16, .55), turn=.12, seed=7), layer('fire', 26, life=(.30, .80), born=(0, .09), shape='ball', reach=.2 * k, spread=180, speed=(1.2 * k, 3.1 * k), drag=5, up=.7, size=(.60 * k, 1.0 * k), grow=1.5, look='flame', tall=False, turn=.4, color=F, bright=1.7, fade=(0, .45), seed=3),
        layer('sparks', 80, life=(.35, 1.0), spread=180, speed=(3 * k, 8 * k), pull=.9, drag=3.0, size=(.014 * k, .030 * k), look='spark', color=['#fffbe8', '#ffb04a', '#a02205'], bright=9, fade=(0, .4), seed=5), layer('stones', 24, life=(1.0, 1.8), spread=62, speed=(2.4 * k, 5 * k), pull=1, drag=.6, size=(.02 * k, .06 * k), look='shard', color='#3d342c', fade=(0, .15), floor=-.75 * k, seed=9)]
def embers(seconds=2.0):
    F = ['#fff2bf', '#ffab33', '#ee4a10', '#5a0f03']; return [layer('heart', 6, life=(.5, .9), born=(0, seconds), loop=seconds, shape='disc', reach=.03, at=(0, 0, .10), size=(.42, .55), look='glow', color=['#ff9a3a', '#ff6a14'], bright=.35, fade=(.45, .5), seed=4), layer('fire', 34, life=(.45, .85), born=(0, seconds), loop=seconds, shape='disc', reach=.085, at=(0, 0, .14), speed=(.15, .32), spread=8, up=.62, drag=1.4, curl=(.022, .3), size=(.26, .44), grow=.62, look='flame', color=F, bright=.72, fade=(.16, .45), seed=2),
        layer('sparks', 16, life=(.8, 1.6), born=(0, seconds), loop=seconds, shape='disc', reach=.10, at=(0, 0, .15), speed=(.3, .7), spread=18, up=.75, drag=.8, curl=(.06, .3), size=(.007, .013), long=.02, look='spark', color=['#ffe9b8', '#ff7a1e', '#7a1400'], fade=(.05, .5), seed=6)]
def step(): return [layer('dust', 9, life=(.45, .9), shape='ring', reach=.07, speed=(.35, .8), drag=3.8, up=.10, size=(.12, .22), grow=2.0, look='puff', color=['#a99478', '#8d7b65'], fade=(.05, .8), turn=.1, seed=2), layer('grit', 14, life=(.3, .55), spread=65, speed=(.8, 1.9), pull=1, drag=.5, size=(.005, .013), look='shard', color='#6b5a47', floor=0.0, fade=(0, .2), seed=3)]
def hit(): return [layer('flash', 1, life=.07, size=.5, look='glow', color='#fff4dc', bright=10, fade=(0, 1)), layer('sparks', 34, life=(.16, .5), spread=62, way=(0, -.5, 1), speed=(2.5, 6.5), pull=1, drag=1.5, size=(.007, .016), look='spark', color=['#fffdf2', '#ffc257', '#b43a08'], fade=(0, .5), floor=-.35, seed=8), layer('puff', 4, life=(.3, .5), spread=80, speed=(.2, .6), drag=3, size=(.12, .2), grow=2.2, look='puff', color='#8b8782', fade=(.05, .8), seed=4)]
def spell(color=('#e9fbff', '#5fd0ff', '#1b4dff')): return [layer('ring', 2, born=(0, .35), life=.75, size=.35, grow=4.2, look='ring', color=list(color), bright=2.4, fade=(.1, .7), seed=2), layer('threads', 70, life=(.6, 1.2), born=(0, .8), shape='ring', reach=.62, at=(0, 0, -.45), way=(0, 0, 1), spread=1, speed=(.5, 1.5), swirl=.7, drag=.6, size=(.020, .036), long=.10, look='spark', color=list(color), bright=2.6, fade=(.2, .5), seed=5), layer('heart', 1, life=1.6, size=1.1, look='glow', color=color[1], bright=1.4, fade=(.35, .5)), layer('dust', 30, life=(.7, 1.5), born=(0, .7), shape='ball', reach=.5, spread=180, speed=(.05, .3), up=.35, drag=1.2, curl=(.10, .4), size=(.012, .03), look='glow', color=list(color), bright=3, fade=(.2, .6), seed=7)]
READY = dict(blast=blast, embers=embers, step=step, hit=hit, spell=spell)
