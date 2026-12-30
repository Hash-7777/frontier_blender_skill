# Made by Seif Hashish.
"""From one place into the next through a door, with no cut: he sees the next place through the opening before he is in it.

  walk(t, sec, long)          how far he has walked: the same short walk again and again, so every place can be drawn alone and still fits the next
  opening(lo, hi)             the hole of the door as a dark plane that throws no shadow: put it just behind the leaf
  masks(frames, path)         after the pictures of this place: one plain picture each, white where the next place shows

Each place is its own scene with the same lens, the same walk and a door at the same spot. Draw the next one `early` pictures sooner, then: python3 scripts/through.py A B early OUT"""
import bpy, math


def walk(t, sec=2.0, long=6.4, ease=.8):
    """Slow in the middle, where one reads; quick through the door. ease: 0 an even pace, under 1 he never stands."""
    v = long / sec; return v * t + ease * v * sec / (2 * math.pi) * math.sin(2 * math.pi * t / sec)

def opening(lo, hi, name='doorway'):
    (x0, y, z0), (x1, _, z1) = lo, hi; me = bpy.data.meshes.new(name); me.from_pydata([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF'].inputs; b['Base Color'].default_value = (0, 0, 0, 1); b['Specular IOR Level'].default_value = 0
    me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = o.visible_glossy = False; return o

def masks(frames, path, leave_out=(), before=None):
    """The last thing a scene does: it loses its matter and its lamps. path: '.../a-door-{:04d}.png'. leave_out: beginnings of names that hide nothing (smoke, dust, beams). before(f): what you do yourself before each picture."""
    s = bpy.context.scene; ob = bpy.data.objects
    def flat(name, v): m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (v, v, v, 1); t.links.new(e.outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs[0]); return m
    black, white = flat('hides', 0), flat('shows', 1); v = s.view_settings; v.view_transform, v.look, v.gamma = 'Raw', 'None', 1; v.exposure = 0; s.world = None; s.render.image_settings.color_mode = 'BW'; out = []
    if s.node_tree if hasattr(s, 'node_tree') else getattr(s, 'compositing_node_group', None): s.render.use_compositing = False
    for f in frames:
        s.frame_set(f); before and before(f); v.exposure = 0; s.world = None
        for o in ob:
            if o.type == 'LIGHT' or o.name.startswith(tuple(leave_out)) and leave_out: o.hide_render = True
            elif o.type in ('MESH', 'CURVE', 'FONT', 'SURFACE', 'META') and o.data:
                m = white if o.name.startswith('doorway') else black; len(o.data.materials) or o.data.materials.append(m)
                for q in o.material_slots: q.link = 'OBJECT'; q.material = m
        s.render.filepath = path.format(f); bpy.ops.render.render(write_still=True); out.append(s.render.filepath)
    return out
