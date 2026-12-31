# Made by Seif Hashish.
"""A hero or a place of a film as a Blender file of its own: for the next film, for a game, and before the pictures of a finished film are thrown away.

  keep.place('old_house', 'library/old_house.blend', leave=[creature], groups={'ceilings': ('ceiling', 'beam')}, off=('shed',))
      the scene as it stands at this picture: one collection with that name, inside it `lamps`, your groups (by the beginning of a name, their own or a parent's) and `things`.
      leave: objects that stay out, with everything that hangs on them. off: groups that are kept but switched off. Copies of a collection become real, or one of them could never be changed alone.
      Pictures are packed into the file. The last line of a run: afterward the scene is no longer the film's.

  blender -b --factory-startup --python blender/keep.py -- library/old_house.blend [...]      opens each file alone and says what is in it and what is missing

What a handler of yours moves (a wave, a walking body) is kept as it stands at that picture: choose the picture first, and keep the scene file beside it."""
import os, sys
import bpy


def _up(o):
    while o: yield o; o = o.parent


def place(name, path, leave=(), groups=None, off=(), about='', author=''):
    """Returns {group: how many}. The camera stays in the scene, outside the collection."""
    s = bpy.context.scene; out = {q for o in leave for q in (o, *o.children_recursive)}
    for h in (bpy.app.handlers.frame_change_pre, bpy.app.handlers.frame_change_post): h.clear()
    for o in out: bpy.data.objects.remove(o)
    twins = [o for o in s.collection.all_objects if o.instance_type == 'COLLECTION' and o.instance_collection]
    if twins:
        for o in s.collection.all_objects: o.hide_set(False); o.select_set(o in twins)
        bpy.context.view_layer.objects.active = twins[0]; bpy.ops.object.duplicates_make_real(use_base_parent=False, use_hierarchy=True)
        for o in twins: bpy.data.objects.remove(o)
    bpy.context.view_layer.update(); top = bpy.data.collections.new(name); s.collection.children.link(top); part = {}; groups = dict(groups or {})
    for k in (*groups, 'lamps', 'things'): part[k] = bpy.data.collections.new(f'{name} {k}'); top.children.link(part[k])
    old = {c for c in (s.collection, *s.collection.children_recursive)} - {top, *part.values()}
    for o in list(s.collection.all_objects):
        if o.type == 'CAMERA': continue
        k = next((g for g, w in groups.items() if any(q.name.startswith(tuple(w)) for q in _up(o))), 'lamps' if o.type == 'LIGHT' else 'things')
        for c in list(o.users_collection): c in old and c.objects.unlink(o)
        part[k].objects.link(o)
    for k in off: part[k].hide_render = part[k].hide_viewport = True
    top.asset_mark(); top.asset_data.description = about; top.asset_data.author = author
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True); bpy.ops.file.pack_all()
    path = os.path.abspath(path); os.makedirs(os.path.dirname(path), exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=path, compress=True, copy=True)
    n = {k: len(c.objects) for k, c in part.items()}; print(f'KEPT {name}: {n}, {os.path.getsize(path) / 1e6:.1f} MB', flush=True); return n


def look_into(path):
    """What a stranger gets who opens this file and nothing else: {things, faces, missing pictures, other files it leans on, collections marked as assets}."""
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(path)); d = bpy.data
    return dict(things=len(d.objects), faces=sum(len(o.data.polygons) for o in d.objects if o.type == 'MESH'), missing=[i.name for i in d.images if i.source == 'FILE' and not i.packed_file], leans_on=[q.filepath for q in d.libraries], assets=[c.name for c in d.collections if c.asset_data])


if __name__ == '__main__' and '--' in sys.argv:
    for p in sys.argv[sys.argv.index('--') + 1:]: r = look_into(p); print(('KEEP ok     ' if r['things'] and r['assets'] and not r['missing'] and not r['leans_on'] else 'KEEP WRONG  ') + os.path.basename(p), r, flush=True)
