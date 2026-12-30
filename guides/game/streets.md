# Streets, walls, ground, water

## One surface that repeats, one picture of its years

The rule that keeps large places cheap and stops them from looking cheap:

```
color     = tile.rgb * years.rgb * 4.67          (years: gray .5 changes nothing; both in linear light)
roughness = tile.g + years.a - .5
```

- **The tile** (2 m, 1024 dots) holds only what is the same everywhere: grains in four sizes, joints, sand. No crack, no stain: seen twice, it is a wallpaper.
- **The years** (one picture for a whole road or front, 40 to 60 dots a meter) hold what happened once.

```
python3 $SKILL/scripts/tiles.py make out/tiles asphalt paving plaster soil bark
python3 $SKILL/scripts/tiles.py road out/tiles/road 7.5 48
python3 $SKILL/scripts/tiles.py front out/tiles/front 12 10 front.json
python3 $SKILL/scripts/tiles.py check out/tiles/asphalt        seam, repeat, sizes, contrast. Works for any tile
```

## Every mark has a cause

| Where | What | Why |
|---|---|---|
| under sills, ledges, balconies | dark runs, each of its own length, strongest at the two ends | rain drips where the edge stops |
| foot of a wall, to 60 cm | brown, a pale line above it, paint that lets go | splash and salt |
| corners of doors and windows | fine cracks, slanting away | the wall moves, the hole does not |
| road | two darker bands a lane, oil between them, patches where somebody dug, dust at the curb | wheels, engines, pipes, wind |
| curb and wall foot | leaves in drifts, grass in the joint | wind stops there: `gather()` |

Damage spread evenly over a wall is the surest sign of a machine. So are panels that are each tinted a little differently: one sees the squares.

## Building it

`blender/places.py`: `road()`, `front()`, `town()`, `gather()`, `waterline()`, and `painted()`, the one material for everything that is only painted.

- **A window is a hole** 16 cm deep, with a frame, glass, and a room 30 cm behind it (`tiles.py insides`). A window painted on the wall is flat from every side.
- **Curbs are single stones** that do not quite line up.
- **Far houses have windows** too: `town()`, ten triangles each, one mesh, one picture, lit windows at night. A box without windows looks unfinished at any distance.
- **Bare ground** needs three things: a surface, something that grows, something that fell.
- **Haze:** distant things lose contrast before they lose detail.

## A boat, a post, a stone in water

Three things tell the eye that it floats: a dark wet band 5 to 10 cm above the water, a broken line of foam around the hull (`waterline(hull)`), and a wake that opens behind it with its speed. Its reflection breaks where the foam is. A sail is a belly, not a board; its seams run across, light comes through, and one side is darker. At night it carries a lamp, and the lamp lights the deck.
