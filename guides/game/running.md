# A game that already runs

Somebody has a game, it is fast enough, and wants it to look better. Then there is one rule above all others: **it may not get slower.** A prettier street at half the pictures a second is a worse game. Film habits do exactly that: every leaf a mesh, a material for every thing, a new picture for every wall.

## Before anything is touched

1. **The number.** The same walk through the game, twenty seconds, milliseconds for every frame, written one a line into `before.txt`. Also its worst place, not only a quiet one. No number, no work: ask for it, or for the one line of code that writes it.
2. **The price.** `python3 $SKILL/scripts/game_cost.py place.glb web`, or the engine's own counters: draw calls, triangles, picture memory.
3. **The picture.** One screenshot from three fixed places. `python3 $SKILL/scripts/game_look.py shot.png marked.png` names what gives it away.
4. **What is it short of?** Draw at half the size. Quicker: the chip paints too much (leaves, smoke, shadows, long shaders). The same: too many draw calls, or the game's own code.

## One change at a time

| | |
|---|---|
| Change one kind of thing | the trees, or the road. Never both |
| Weigh it | `python3 $SKILL/scripts/game_cost.py before.glb after.glb` stops with an error when anything got heavier |
| Walk again | `python3 $SKILL/scripts/game_cost.py frames before.txt after.txt`: the usual frame, the slowest in a hundred, the stutters |
| Look again | `python3 $SKILL/scripts/game_look.py after.png before.png` |
| Slower? | take it back, or pay for it somewhere else **in the same step**. Not later |

Tell the person all three in one table: what it looked like, what it costs, how fast it runs. "Looks better" alone is not a result.

## What pays for beauty

In this order; the first ones are nearly free and nobody sees them:

1. **Copies share one mesh and one material,** drawn together. Forty trees in four shapes are eight draw calls, not eighty.
2. **One picture for a family:** all plants on one sheet, everything painted in one material with its color in the corners.
3. **Far copies,** and nothing at all beyond a distance.
4. **Shadows:** only the near part of the world, trees throw theirs from the *second* far copy, grass and leaves on the ground throw none. Often a quarter of the whole frame.
5. **Light kept in a picture** instead of lamps (`light.bake_light`): it looks better *and* runs quicker.
6. **Leaves cut out, never see-through,** cards cut close (`plants.md`).
7. **Pictures packed for the chip,** none over 2048, sides that are powers of two.
8. **What is behind the player** is left out: the world in cells of 16 to 32 m.

## What makes a game slow without anybody noticing at the desk

- **Noise worked out in the shader.** A wall of eight layers of noise is free in Blender and ruinous in a game. Bake it: `tiles.py`.
- **A material for each house, each tree, each window.** Same picture, another tint? The tint goes into the corners or the copy, not into a new material.
- **Things built while the player walks.** Shapes, pictures and colliders of a new street in one frame are a stutter, even at a hundred pictures a second. A little each frame, pictures packed beforehand, shapes made beside the game, not in it.
- **Leaves as real shapes.** Two thousand triangles nobody can tell from a card at 3 m.
- **Every lamp throws a shadow.** One sun. The rest is baked or throws none.
- **Two hundred things that ask every frame whether something happened.**
- **Clear things over clear things:** glass before glass before smoke.

A change that costs nothing and looks better comes first: light, haze, color, roughness, the bias of a shadow. Most of what looks cheap in a game is one of those.
