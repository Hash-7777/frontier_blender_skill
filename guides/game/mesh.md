# The light model

## Three ways, best first

1. **From the same numbers with fewer sides.** `low()` in `build.py`: a lathe of 18 instead of 96, a wire with three corners, no screws. Clean loops, clean net, and a change of the shape changes both.
2. **Worked out:** `low_from(high, name, tris)`. Hidden faces go, flat stretches become large faces, then the edges that change the outline least. Good for rock, ruins, clutter and clay. Bad for anything that bends.
3. **Laid by hand over the clay,** loop by loop, for faces and hands. `craft/shapes.md` says where the loops go.

## Where the triangles go

- Round things: sides by their size on the screen. A cup 8 to 12, a barrel 16, a wheel near the lens 24 to 32, a wire 3.
- Nothing inside, nothing behind, nothing under a thing that never lifts: `drop_hidden` removes what no ray can reach.
- A screw, a seam, a vent, a dent under 5 mm: into the normal map.
- Anything that breaks the outline: into the mesh.
- Long thin triangles are slow and flicker. Even ones, no fans of forty round one point.
- Points of separate parts may stand in each other. Welding a handle to a cup costs more than it brings, unless it bends.

## Hard and soft

Soft everywhere, hard only at borders of the net (`borders`). One rounded edge of a single row, with the large faces kept flat, looks richer than a hard edge and often costs nothing, because the hard edge split the points already.

## Building kits: walls, floors, pipes

- One grid for all: 4, 2, 1, .5 m. Walls 4 by 3 m or 3 by 3. Doors 2.1 by 1. Steps .17 high and .29 deep.
- Held in a **corner on the grid**, not in the middle. `snap(o, grid)` names every side that is off.
- The ends are identical, or one repeats and the other covers. Trim hides seams: a post, a skirting, a pipe.
- One texture for the whole kit (`textures.md`, strips), so that a whole house is one material.
- Three walls, not twenty: plain, worn, broken. Turn them, and lay marks and plants over them.
- `trips(floors)` finds where a wheel would stumble.

## Hygiene

`check(o, kind)` counts them, and every one is a bug report later: loose points, doubled points, edges with three faces, faces that look inward, faces without area, scale not applied, slots nobody uses, no net.
