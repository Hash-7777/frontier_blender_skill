# Made by Seif Hashish.
"""Wind that comes from somewhere. A gust runs through the place, trees lean into it one after the other, branches answer late, leaves flutter.

  W = Wind(speed=4, way=(1, .3), gusts=.6, loop=0)        meters a second: 1 a breath, 3 leaves, 6 branches, 11 whole trees. loop: seconds after which it repeats, for clips and games
  W.blow([tree, bush, grass, ...])                         moves everything that carries the 'wind' colors (plants.py and game.wind write them). Sharp in motion blur
  W.at(p, wind, t)                                         the same in numbers
  W.adrift(S, 30, (0, -4, 0), (12, 4, 5), 6)               fallen leaves in the air: they tumble, glide, and come down
  W.shader()                                               the same few lines for the game's shader, with the numbers of this wind in it

Colors: red how far a point may bend, green each spray's own moment, blue the flutter at the rim."""
import math
import numpy as np
import bpy
from mathutils import Vector
from bl_kit import bake, sec, link
from surfaces import N

class Wind:
    def __init__(s, speed=4.0, way=(1, .3), gusts=.6, loop=0.0):
        w = np.array((way[0], way[1]), float); s.way = w / np.linalg.norm(w); s.speed, s.gusts, s.loop = speed, gusts, loop; q = lambda f: max(1, round(f * loop / 2 / math.pi)) * 2 * math.pi / loop if loop else f
        s.k = (.42, 1.13); s.w = [q(k * speed * .9) for k in s.k]; s.slow = q(1.25 + speed * .10); s.mid = q(2.3 + speed * .16); s.fast = q(8.5 + speed * .7); s.fast2 = q(13.0 + speed * .9)          # gusts travel a little slower than the wind; the stiffer a thing, the quicker it shakes
        s.lean = min(.55, .0065 * speed ** 1.6); s.branch = min(.16, .0075 * speed ** 1.25); s.leaf = min(.055, .0065 * speed ** .8)
    def gust(s, x, y, t): f = x * s.way[0] + y * s.way[1]; return 1 - s.gusts + s.gusts * (.5 + .32 * np.sin(s.k[0] * f - s.w[0] * t) + .18 * np.sin(s.k[1] * f - s.w[1] * t + 1.7)) * 1.4
    def at(s, p, wind, t):
        """p: points in the world, wind: their colors. Gives how far each has moved."""
        p, c = np.asarray(p, float), np.asarray(wind, float); r, g, b = c.T[:3]; u = s.gust(p[:, 0], p[:, 1], t); a = s.lean * r * u * (1 + .22 * np.sin(s.slow * t + p[:, 0] * .5)); z = s.branch * r * u * np.sin(s.mid * t + g * 6.283); y = s.branch * r * u * np.sin(s.mid * t + g * 12.566 + 1.9) * .7; f = s.leaf * b * u * (np.sin(s.fast * t + g * 50 + p[:, 2] * 6) + .6 * np.sin(s.fast2 * t + g * 87 + p[:, 0] * 7))
        return np.stack([s.way[0] * a - s.way[1] * y, s.way[1] * a + s.way[0] * y, z * .8 + f - a * a * .30], 1)
    def blow(s, objects, strong=1.0):
        t0 = bpy.data.node_groups
        for o in objects if isinstance(objects, (list, tuple)) else [objects]:
            if 'wind' not in o.data.attributes: print(f'{o.name}: no wind colors, it stands still'); continue
            T = t0.new('breeze', 'GeometryNodeTree'); T.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); T.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); n, l = T.nodes, T.links; a, z = n.new('NodeGroupInput'), n.new('NodeGroupOutput'); m = o.modifiers.new('breeze', 'NODES'); m.node_group = T
            tm = n.new('ShaderNodeValue'); bake(tm.outputs[0], 'default_value', sec); t = N(T, tm.outputs[0]); ps = n.new('GeometryNodeInputPosition'); at = n.new('GeometryNodeInputNamedAttribute'); at.data_type = 'FLOAT_COLOR'; at.inputs[0].default_value = 'wind'; sc = n.new('FunctionNodeSeparateColor'); l.new(at.outputs[0], sc.inputs[0]); r, g, b = (N(T, q) for q in sc.outputs[:3])
            M = o.matrix_world.copy(); I = M.inverted().to_3x3(); tr = n.new('ShaderNodeVectorMath'); tr.operation = 'MULTIPLY_ADD'; sz = M.to_scale(); ro = n.new('ShaderNodeVectorRotate'); ro.rotation_type = 'EULER_XYZ'; ro.inputs['Rotation'].default_value = M.to_euler(); mu = n.new('ShaderNodeVectorMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = sz; ad = n.new('ShaderNodeVectorMath'); ad.inputs[1].default_value = M.translation; l.new(ps.outputs[0], mu.inputs[0]); l.new(mu.outputs[0], ro.inputs[0]); l.new(ro.outputs[0], ad.inputs[0]); n.remove(tr); se = n.new('ShaderNodeSeparateXYZ'); l.new(ad.outputs[0], se.inputs[0]); X, Y, Z = (N(T, q) for q in se.outputs)
            f = X * float(s.way[0]) + Y * float(s.way[1]); u = ((f * s.k[0] - t * s.w[0]).sin() * .32 + (f * s.k[1] - t * s.w[1] + 1.7).sin() * .18 + .5) * 1.4 * s.gusts + (1 - s.gusts); u = u * strong; lean = r * u * s.lean * ((t * s.slow + X * .5).sin() * .22 + 1); up = r * u * s.branch * (t * s.mid + g * 6.283).sin(); side = r * u * s.branch * (t * s.mid + g * 12.566 + 1.9).sin() * .7; fl = b * u * s.leaf * ((t * s.fast + g * 50 + Z * 6).sin() + (t * s.fast2 + g * 87 + X * 7).sin() * .6)
            c = n.new('ShaderNodeCombineXYZ'); [l.new(q.sock, c.inputs[i]) for i, q in enumerate((lean * float(s.way[0]) - side * float(s.way[1]), lean * float(s.way[1]) + side * float(s.way[0]), up * .8 + fl - lean * lean * .30))]
            back = n.new('ShaderNodeVectorRotate'); back.rotation_type = 'EULER_XYZ'; back.invert = True; back.inputs['Rotation'].default_value = M.to_euler(); l.new(c.outputs[0], back.inputs[0]); di = n.new('ShaderNodeVectorMath'); di.operation = 'DIVIDE'; di.inputs[1].default_value = sz; l.new(back.outputs[0], di.inputs[0]); sp = n.new('GeometryNodeSetPosition'); l.new(a.outputs[0], sp.inputs['Geometry']); l.new(di.outputs[0], sp.inputs['Offset']); l.new(sp.outputs[0], z.inputs[0])
        return s
    def adrift(s, S, many, lo, hi, seconds, kind='fallen', size=.10, seed=1, matter=None):
        """Leaves in the air. Each falls 1 m a second in swings, turns about its own rib, and begins again above when it has landed. With loop they close."""
        import plants as P
        r = np.random.default_rng(seed); lo, hi = np.array(lo, float), np.array(hi, float); T = s.loop or seconds; cells = [i for i, c in enumerate(S['cells']) if c['kind'] == kind]; M = []; m = matter or P.leaf_matter(S, 'plants', .4); out = []
        for i in cells: q = P.Plant(S); q.add((0, 0, 0), (0, 1, 0), (0, 0, 1), 1.0, i, np.ones(3), 1); q.cards['shade'] = np.ones(1); q.order = np.arange(1); q.matter = m; q.wood = m; o = q.mesh('leaf'); M.append(o.data); bpy.data.objects.remove(o)
        for i in range(many):
            o = link(bpy.data.objects.new('adrift', M[i % len(M)])); k = size * r.uniform(.6, 1.2); o.scale = (k,) * 3; a, b, c, d = r.random(4); fall = max(1, round((hi[2] - lo[2]) / r.uniform(.8, 1.4) and T / ((hi[2] - lo[2]) / r.uniform(.8, 1.4)))); n = max(1, round(T * r.uniform(.5, .9))); turn = max(1, round(T * r.uniform(.4, 1.1))); x0 = lo + (hi - lo) * r.random(3)
            def where(f, k=0, a=a, b=b, c=c, fall=fall, n=n, x0=x0):
                q = (sec(f) / T * fall + a) % 1; z = hi[2] - (hi[2] - lo[2]) * q; sw = 2 * math.pi * (n * sec(f) / T + b); go_ = s.speed * .55 * (T / fall) * (q - .5); return (x0[0] + s.way[0] * go_ + math.sin(sw) * .28 - s.way[1] * math.cos(sw) * .15, x0[1] + s.way[1] * go_ + math.cos(sw * 1) * .22, max(lo[2] + .01, z + abs(math.sin(sw)) * .10))[k]
            for k in range(3): bake(o, 'location', lambda f, k=k, w=where: w(f, k), index=k)
            bake(o, 'rotation_euler', lambda f, n=n, b=b: .9 * math.sin(2 * math.pi * (n * sec(f) / T + b)), index=0); bake(o, 'rotation_euler', lambda f, n=turn, c=c: .5 * math.sin(2 * math.pi * (n * sec(f) / T + c) + 1), index=1); bake(o, 'rotation_euler', lambda f, n=turn, c=c, d=d: 2 * math.pi * ((n if d > .5 else -n) * sec(f) / T + c), index=2); out.append(o)
        return out
    def shader(s):
        v = lambda x: f'{x:.4f}'
        return f'''// Wind by Seif Hashish. p: place in the world, c: the 'wind' colors, t: seconds. Add the result to p before it is projected.
vec3 breeze(vec3 p, vec3 c, float t) {{                 // here z is up; where y is up, swap the last two of p and of the result
  vec2 way = vec2({v(s.way[0])}, {v(s.way[1])});
  float f = dot(p.xy, way);
  float u = {v(1 - s.gusts)} + {v(s.gusts * 1.4)} * (0.5 + 0.32 * sin({v(s.k[0])} * f - {v(s.w[0])} * t) + 0.18 * sin({v(s.k[1])} * f - {v(s.w[1])} * t + 1.7));
  float lean = {v(s.lean)} * c.r * u * (1.0 + 0.22 * sin({v(s.slow)} * t + p.x * 0.5));
  float up   = {v(s.branch)} * c.r * u * sin({v(s.mid)} * t + c.g * 6.283);
  float side = {v(s.branch)} * c.r * u * sin({v(s.mid)} * t + c.g * 12.566 + 1.9) * 0.7;
  float leaf = {v(s.leaf)} * c.b * u * (sin({v(s.fast)} * t + c.g * 50.0 + p.z * 6.0) + 0.6 * sin({v(s.fast2)} * t + c.g * 87.0 + p.x * 7.0));
  return vec3(way * lean + vec2(-way.y, way.x) * side, up * 0.8 + leaf - lean * lean * 0.3);
}}'''
