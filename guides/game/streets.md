# Streets, walls, ground, water

How the surfaces work. A whole street of a certain country: `street-styles.md`.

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
- **Far houses have windows** too: `town()`, one mesh, one picture, lit windows at night. A box without windows looks unfinished at any distance.
- **Bare ground** needs three things: a surface, something that grows, something that fell.

## Houses that are not pale, and not flat

| Seen | Reason | Cure |
|---|---|---|
| all houses the same beige | one picture, no paint | the picture stays light and plain, **each house brings its own paint** in its corners: ocher, terracotta, sage, rose, gray blue. Never two alike beside each other (`PAINTS`) |
| milk in front of everything | haze brighter than a wall in the sun | haze is **darker and bluer than a sunlit wall**: it lifts the shadows, not the lights. Two thirds air at 850 m, not at 260 |
| a printed front | windows painted on the wall | shade under every sill and lintel, directions from a true relief, rain below edges: all in the picture (`tiles.py town`) |
| a cardboard box | nothing sticks out | near: balconies, a cornice, a foot in a darker tone, shutters, corner blocks, a real door, a machine on the wall |
| a flat skyline | every house has the same roof line | heights that differ, a top floor that steps back, a parapet, tanks and a stair house |

**Depth in three steps,** by distance from the player (`town(..., eye=...)`):

1. **Under 70 m:** true balconies, set-back tops, things on the roof.
2. **To 160 m:** walls, cornice, roof house. The rest is in the picture.
3. **Beyond:** walls and a roof.

Then put something at each distance into the same view: a leaf or a post near the lens, the street in the middle, a tower behind the roofs. The eye measures depth from what covers what.

`front(..., tint=(1.03, .80, .50), wall='plaster' | 'brick' | 'concrete', wood='#46604f')`, with `frames`, `foot`, `corners`, `shutters`, `awnings`, `machines` in the plan. Turn the plan round, add a floor, take one away: three plans are a town.

## A boat, a post, a stone in water

More in `guides/craft/water.md`. Three things tell the eye that it floats: a dark wet band 5 to 10 cm above the water, a broken line of foam around the hull (`waterline(hull)`), and a wake that opens behind it with its speed. Its reflection breaks where the foam is. A sail is a belly, not a board; its seams run across, light comes through, and one side is darker. At night it carries a lamp, and the lamp lights the deck.
