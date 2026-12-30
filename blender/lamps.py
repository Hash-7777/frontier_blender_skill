# Made by Seif Hashish.
"""Lamps that behave: a wire that cools, a lamp that belongs to one thing, dust that shows the light.

  own = own_lamp([creature], lambda f: head(f), lambda f: eye(f))    its own warm key, always equally far from the face: as bright near the lens as far away
  leave_out(hall_lamp, [creature])                                   this lamp must not see it (a fill lamp near a face makes chalk of it)
  wire(t, [(0, 1), (2.0, 0), (2.3, .7), (2.35, 0)])                  (how bright, color) of a real bulb that is switched on and off at these seconds
  bake(lamp.data, 'energy', lambda f: 60 * wire(sec(f), marks)[0]);  bake(lamp.data, 'color', lambda f: wire(sec(f), marks)[1])
  cone(at, down=1.7)                                                 faint dust in the light under a lamp
  dust((-1, -1, 0), (1, 1, 2.4))                                     motes in the air, a third of a millimeter"""
from bl_kit import *
import numpy as np


def _group(name, objs):
    c = bpy.data.collections.new(name)
    for o in objs:
        for q in [o] + list(o.children_recursive): q.name in c.objects or c.objects.link(q)
    return c
def only_for(lamp, objs, blocked_by_all=False):
    """The lamp reaches these things alone; only they throw its shadow, or everything does."""
    c = _group('seen by ' + lamp.name, objs); lamp.light_linking.receiver_collection = c
    if not blocked_by_all: lamp.light_linking.blocker_collection = c
    return lamp
def leave_out(lamp, objs):
    c = bpy.data.collections.new('not for ' + lamp.name); inner = _group('left out of ' + lamp.name, objs); c.children.link(inner); c.collection_children[0].light_linking.link_state = 'EXCLUDE'; lamp.light_linking.receiver_collection = c; return lamp


def own_lamp(objs, face, eye, watts=46.0, color=(1, .82, .60), side=(.42, .74, .52), far=2.1, size=.12, low=4.6, lowcolor=(.55, .75, 1.0)):
    """A warm key beside and above the way from the lens to the face, and a faint cold one from under the chin. face, eye: places by frame.
    side: toward the lens, to the right, up. low=0 leaves the second one out."""
    d = bpy.data.lights.new('own key', 'POINT'); d.color, d.energy, d.shadow_soft_size = color, watts, size; k = bpy.data.objects.new('own key', d); bpy.context.scene.collection.objects.link(k); d.volume_factor = 0
    def at(f): c, e = Vector(face(f)), Vector(eye(f)); w = (e - c).normalized(); r = w.cross(Vector((0, 0, 1))).normalized(); return c + (w * side[0] + r * side[1] + Vector((0, 0, side[2]))).normalized() * far
    bake(k, 'location', at); only_for(k, objs)
    if not low: return k, None
    d2 = bpy.data.lights.new('own low', 'POINT'); d2.color, d2.shadow_soft_size = lowcolor, .16; d2.volume_factor = 0; u = bpy.data.objects.new('own low', d2); bpy.context.scene.collection.objects.link(u); under = lambda f: Vector(eye(f)) + Vector((0, 0, -.55)); bake(u, 'location', under)
    bake(d2, 'energy', lambda f: (lambda r: low * min(1.0, 1.5 / r) * r * r)(max(.15, (under(f) - Vector(face(f))).length))); only_for(u, objs); return k, u


def wire(t, marks, heat=.04, cool=.08):
    """A bulb is a hot wire: it heats in .04 s and cools in .08 s, and what is left of it is red."""
    h, last, on = 0.0, None, 0.0
    for s, v in sorted(marks):
        if s > t: break
        if last is not None: k = cool if on < h else heat; h = on + (h - on) * math.exp(-(s - last) / k)
        last, on = s, v
    if last is not None: k = cool if on < h else heat; h = on + (h - on) * math.exp(-(t - last) / k)
    h = max(0.0, h); c = tuple(b * h ** p for b, p in zip((1.0, .70, .40), (0, .6, 1.5))); return h ** 2.5, c


def cone(at, down=1.75, angle=36, strength=.05, color=(1, .66, .32)):
    """Only adds light, thin at its rim and toward the floor, and gone close to the lens."""
    from surfaces import Surface, N
    n, rows = 48, 10; v = [((.11 + down * j / rows * math.tan(math.radians(angle))) * math.cos(6.28318 * i / n), (.11 + down * j / rows * math.tan(math.radians(angle))) * math.sin(6.28318 * i / n), -down * j / rows) for j in range(rows + 1) for i in range(n)]; f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(rows) for i in range(n)]
    s = Surface('dust in light'); s.m.surface_render_method = 'BLENDED'; lw = s.n.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; edge = (1 - N(s.t, lw.outputs['Facing'])) ** 2.4; near = N(s.t, s.n.new('ShaderNodeCameraData').outputs['View Distance']).step(.7, 2.4); low = ((s.z * (1 / down) + 1).max(0.0)) ** 2.2
    e = s.n.new('ShaderNodeEmission'); e.inputs[0].default_value = (*color, 1); s.l.new((edge * near * low * (s.noise(2.6, 4) * .8 + .2) * strength * 8).sock, e.inputs[1]); a = s.n.new('ShaderNodeAddShader'); s.l.new(e.outputs[0], a.inputs[0]); s.l.new(s.n.new('ShaderNodeBsdfTransparent').outputs[0], a.inputs[1]); s.l.new(a.outputs[0], s.n['Material Output'].inputs['Surface'])
    o = mesh('dust in light', v, f, s.m); o.location = at; o.visible_shadow = o.visible_glossy = o.visible_diffuse = False; return o


def dust(lo, hi, n=900, size=.00033, drift=.02, seed=3):
    """Every mote its own slow way. Keep them a meter away from lamps and half a meter from the lens."""
    r = np.random.default_rng(seed); P = r.uniform(lo, hi, (n, 3)); m = glow('mote', '#cfc6b4', .6); ball = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]; F = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]; out = []
    for g in range(6):
        q = P[g::6]; s = size * r.uniform(.5, 1.6, len(q)); v = [tuple(p + np.array(b) * k) for p, k in zip(q, s) for b in ball]; o = mesh(f'motes {g}', v, [tuple(i * 6 + x for x in t) for i in range(len(q)) for t in F], m, None); a, b, c = r.uniform(0, 6.28, 3); w = r.uniform(.12, .3, 3); bake(o, 'location', lambda f, a=a, b=b, c=c, w=w: Vector((drift * math.sin(sec(f) * w[0] + a) * 3, drift * math.sin(sec(f) * w[1] + b) * 3, drift * math.sin(sec(f) * w[2] + c) * 2 - drift * .3 * sec(f)))); o.visible_shadow = False; out.append(o)
    return out
