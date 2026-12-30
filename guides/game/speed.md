# When it is slow

**A game that already runs:** `running.md` first. The price of a file or a whole place: `python3 $SKILL/scripts/game_cost.py place.glb web`; two files, and it says what got heavier.

**Measure first.** Is it the processor or the chip? Draw at half the size: if it gets quicker, the chip is painting too much. If not, it is draw calls, physics or the game itself.

| Slow because of | See it | Then |
|---|---|---|
| painting over | smoke, leaves, glass near the lens | fewer layers, cut cards close, sheets, smaller on the screen |
| draw calls | thousands of small things | instances, joined meshes, one material for a kit |
| shadows | many lamps with shadows | one sun, bake the rest, small things throw none |
| tiny triangles | slow though little is painted | far copies earlier |
| memory | it stutters when turning round | halve textures nobody looks at, share materials |
| physics | slow when things fall | simpler colliders, let heaps sleep, fewer swept tests |
| bones | many people | fewer bones far away, every second picture for the farthest |

- One change at a time, the same place, the same second, three times, the middle value.
- The worst moment counts, not the average: thirty enemies, two blasts, rain.
- Half of everything that costs cannot be seen. Take it away and ask somebody what changed.

## Inside Blender

A scene that is slow to work in needs the same care: copies that share a mesh (`ob.copy()` without copying its data), smoothing only for the drawing, `foreach_set` instead of a loop over points, `bmesh` or numpy instead of `bpy.ops` for more than a handful of things. `bpy.ops` changes selection and context; everything in `blender/` therefore works on data and touches it only where nothing else exists.
