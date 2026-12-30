# Made by Seif Hashish.
"""Dirt with a cause, on any material that is already there. Dust lies on what looks up and in corners, rain draws it down what stands, mud jumps up from the ground, hands and knocks take the paint off edges.

  dirty(m, dust=.4, rain=.4, mud=.5, foot=.45, wear=.3, damp=.0, moss=.0)          m: a material. All from 0 to 1; foot: how high mud splashes, in meters; ground: the height of the ground
  dirty([a, b, c], ...)                                              every material of these things
It reads the place in the world, so two things of one material are dirty in two ways. For a game bake it (game.bake) or paint the same masks once into the picture of the years (tiles.py)."""
import bpy
from surfaces import Surface, N
from bl_kit import lin

def _open(m):
    m.use_nodes = True; S = Surface.__new__(Surface); S.m, S.t = m, m.node_tree; S.n, S.l = S.t.nodes, S.t.links; S.b = next(q for q in S.n if q.type == 'BSDF_PRINCIPLED'); S.I = S.b.inputs; g = S.n.new('ShaderNodeNewGeometry'); S.geo, S.p = g, g.outputs['Position']
    a, b = (S.n.new('ShaderNodeSeparateXYZ') for _ in 'ab'); S.l.new(S.p, a.inputs[0]); S.l.new(g.outputs['True Normal'], b.inputs[0]); S.x, S.y, S.z = (N(S.t, o) for o in a.outputs); S.up = N(S.t, b.outputs[2]); return S
def _was(S, name):
    q = S.I[name]
    if q.links: return q.links[0].from_socket
    x = S.n.new('ShaderNodeRGB' if name == 'Base Color' else 'ShaderNodeValue'); x.outputs[0].default_value = q.default_value; return x.outputs[0]
def dirty(m, dust=.35, rain=.30, mud=.0, foot=.45, wear=.20, damp=.0, moss=.0, ground=0.0, color='#a5967c', soil='#5f4a33', under='#8f8a80', size=1.0):
    if isinstance(m, (list, tuple)): return [dirty(q, dust, rain, mud, foot, wear, damp, moss, ground, color, soil, under, size) for q in {k for o in m for k in (o.data.materials if hasattr(o, 'data') else [o]) if k}]
    if hasattr(m, 'data'): return dirty([m], dust, rain, mud, foot, wear, damp, moss, ground, color, soil, under, size)
    S = _open(m); base, rough = _was(S, 'Base Color'), N(S.t, _was(S, 'Roughness')); metal = N(S.t, _was(S, 'Metallic')); k = 1 / size; above = S.z - ground; big, mid, fine = S.noise(.9 * k, 4, .6), S.noise(5 * k, 5, .65, .4), S.noise(48 * k, 4, .7); stands = S.up.abs().step(.35, .75, 1, 0); corner = S.crevice(.05 * size); stops = [base]; relief = []
    if wear: a = S.n.new('ShaderNodeAmbientOcclusion'); a.inside = True; a.samples = 4; a.inputs['Distance'].default_value = .012 * size; edge = (1 - N(S.t, a.outputs['AO'])).step(.25, .75) * mid.step(.62 - wear * .35, .74 - wear * .35); chip_ = fine.step(.80 - wear * .14, .82 - wear * .14) * mid.step(.5, .62); worn = edge.max(chip_ * wear); stops.append((worn, under)); rough = rough * (1 - worn) + worn * .62; relief.append((1 - worn, .0004 * size))
    if rain: a = S.at(S.x * 7 * k, S.y * 7 * k, S.z * .28 * k); run = S.noise(1, 5, .62, .15, None, a).step(.46, .74) * big.step(.35, .62) * stands; stops.append(((run * rain * .85).min(1), '#4a4036')); rough = rough + run * rain * .06
    if dust: lie = S.up.step(.35, .92) * (mid * .75 + big * .65 - .12).max(0); film = (lie * dust * 1.5 + corner.step(.12, .8) * dust * 1.1 + fine.step(.45, .8) * dust * .16).min(.96); stops.append((film, color)); rough = rough * (1 - film) + film * .95; metal = metal * (1 - film)
    if moss: grow = (corner.step(.08, .5) * .8 + above.step(0, foot * 1.6, 1, 0) * .7) * S.noise(7 * k, 5, .7).step(.62 - moss * .30, .70 - moss * .30); stops.append(((grow * 1.2).min(1), '#4d5a2c')); rough = rough * (1 - grow.min(1)) + grow.min(1) * .97; relief.append((grow, .003 * size))
    if mud: reach = above / foot; drop = S.cells(11 * k, False, None, S.at(S.x + mid * .16, S.y + mid * .16, S.z * .8)).step(.10, .22, 1, 0) * S.noise(4 * k, 2).step(.40, .62); splash = ((reach + (mid - .5) * .9).step(.05, .55, 1, 0) + drop * reach.step(.3, 1.5, 1, 0) * .9).min(1) * (.35 + mud * .65); stops.append((splash, soil)); rough = rough * (1 - splash) + splash * .93; metal = metal * (1 - splash); relief.append((splash * (fine * .5 + .5), .0025 * size))
    if damp: wet = (above + (big - .5) * .35).step(damp, damp + .14, 1, 0); stops.append((wet * .55, '#1d1914')); rough = rough * (1 - wet * .62)
    S.l.new(S.color(*stops), S.I['Base Color']); S.l.new(rough.max(.03).min(1).sock, S.I['Roughness']); S.l.new(metal.sock, S.I['Metallic']); prev = S.I['Normal'].links[0].from_socket if S.I['Normal'].links else None
    for v, h in relief:
        u = S.n.new('ShaderNodeBump'); u.inputs['Distance'].default_value = h; S.l.new(v.sock, u.inputs['Height']); prev and S.l.new(prev, u.inputs['Normal']); prev = u.outputs[0]
    prev and S.l.new(prev, S.I['Normal']); return m
