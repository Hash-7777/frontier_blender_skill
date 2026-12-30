# Edge decals

Look at the corner of any real step, wall or crate: it is never a line. It is chipped, rubbed, dirty, and it catches light. A computer's edge is perfect, and that is what gives a scene away first, before texture and before light.

An edge decal is a thin strip that lies on the edge, one millimeter above it, bent over it like tape. It carries the damage. The thing below stays as light as it was and keeps its repeating surface.

```
python3 $SKILL/scripts/tiles.py edges cache/tiles/edges
```
```python
from edges import Edges
E = Edges('cache/tiles/edges')
E.wear([wall, steps], 'stone', wide=.06, much=.55)          # every outer edge, found by itself; what is hidden is left out
E.wear([door, crate], 'paint', wide=.02, much=.7)
E.inner([room], 'grime')                                    # every inner corner
E.joint([(0, 0, 0), (12, 0, 0)], out=(0, -1, 0), kind='sand')          # a wall and the street it stands on
o = E.mesh('Edges');  print(E.price())
```

| Row | On | Typical width |
|---|---|---|
| `plaster` | corners of rendered walls, around windows | 4 to 7 cm |
| `stone` | steps, curbs, ledges, quays | 4 to 8 cm |
| `paint` | anything painted: bare metal shows | 1 to 2 cm |
| `wood` | crates, posts, tables | 2 to 3 cm |
| `grime` | inner corners, the foot of a wall | 8 to 14 cm |
| `moss` | joints with water or shade | 8 to 10 cm |
| `sand` | where a wall meets a street, on the side the wind comes from | 10 to 14 cm |
| `seam` | weld or filler between plates | 2 cm |

## Why it is cheap

- **One sheet, one material, one draw call** for a whole street, whatever it is made of. 431 m of edges are 2,080 triangles.
- **Cut out, not see-through:** nothing to sort, nothing painted twice.
- **No shadow from it, gone beyond 25 m.** Nobody sees a chip farther away.
- The alternative, chips modeled into every stone, costs fifty times the triangles and a picture for each thing.

## What makes it believable

1. **Not everywhere.** Hands, wheels, feet and falling water reach some edges only. `where=lambda place, direction: ...` chooses. A cornice at 10 m is whole, the lowest step is a ruin.
2. **It wanders.** `much` is only the middle; along the edge it goes up and down by itself. Equal damage everywhere is a zipper.
3. **What shows is what is under it:** gray below paint, brick below plaster, pale wood below dark. `tint` fits the row to the thing.
4. **The strip turns the light round.** Its directions run from one face to the other, so even a hard edge has a soft shine.
5. **Dirt inside, damage outside.** Inner corners collect, outer ones lose. Never the other way.
6. **Large first:** one missing piece of 10 cm says more than thirty scratches.
7. A strip is never wider than half of the face it lies on; the ends are cut at a slant, so that three of them meet in a corner without lying over each other.

## In the engine

Material: cut out at one half, both picture and corner alpha multiplied (a .glb does that by itself). A small offset toward the lens (`polygonOffset -1, -1`, or depth bias) instead of more distance. Draw it after the solid things. Flickering strips lie too low: 1 mm is enough within 25 m with a near plane of 10 cm.
