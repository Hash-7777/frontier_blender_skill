# Made by Seif Hashish.
"""How far every point of a picture is from the lens, and where the lens stood. scripts/steady.py makes a run with few rays calm with it.

  near('hall')          instead of go('hall'), with the same command line: frames 1 96. Writes near/hall/00001.png (16 bit, .25 / meters) and near/hall/lens.json"""
import json, os
import bpy
from bl_kit import ARGS, FILM

def near(name, first=None, last=None, folder=None):
    s = bpy.context.scene; r = s.render; a, b = first or int(ARGS[1]), last or int(ARGS[2]); out = folder or os.path.join(FILM, 'near', name); os.makedirs(out, exist_ok=True); m = bpy.data.materials.new('near'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o, e, c, d = (t.nodes.new(k) for k in ('ShaderNodeOutputMaterial', 'ShaderNodeEmission', 'ShaderNodeCameraData', 'ShaderNodeMath')); d.operation = 'DIVIDE'; d.inputs[0].default_value = .25; t.links.new(c.outputs['View Z Depth'], d.inputs[1]); t.links.new(d.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], o.inputs[0])
    keep = (r.engine, s.world, s.view_settings.view_transform, s.view_settings.look, s.view_settings.exposure, r.use_motion_blur, r.film_transparent); vl = bpy.context.view_layer; vl.material_override = m; r.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = 1; s.world = None; s.view_settings.look = 'None'; s.view_settings.view_transform = 'Raw'; s.view_settings.exposure = 0; r.use_motion_blur = False; r.image_settings.color_mode = 'BW'; r.image_settings.color_depth = '16'; L = dict(lens=s.camera.data.lens, wide=r.resolution_x, high=r.resolution_y)
    for f in range(a, b + 1): s.frame_set(f); L[str(f)] = [list(q) for q in s.camera.matrix_world]; r.filepath = f'{out}/{f:05d}.png'; bpy.ops.render.render(write_still=True)
    json.dump(L, open(out + '/lens.json', 'w')); vl.material_override = None; r.engine, s.world, s.view_settings.view_transform = keep[:3]; s.view_settings.look, s.view_settings.exposure, r.use_motion_blur, r.film_transparent = keep[3:]; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'; return out
