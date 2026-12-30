# What a game can afford

At 60 pictures a second everything together has 16.6 thousandths of a second; at 30 it has 33.3, in a headset 11.1 or 8.3 **for each eye pair**. Drawing gets about half.

## Starting points

For one thing, near, on a mid-range machine of today. They stand in `BUDGET` in `blender/game.py`; change them there when the game has its own.

| Kind | Triangles | Texture | Materials |
|---|---|---|---|
| small (cup, tool) | 500 | 512 | 1 |
| prop (chair, lantern) | 5,000 | 1024 | 1 |
| rock | 3,000 | 1024 | 1 |
| plant | 6,000 | 1024 | 2 |
| module of a kit | 1,500 | 1024, shared | 1 |
| weapon in the player's hand | 18,000 | 2048 | 2 |
| hero prop | 25,000 | 2048 | 2 |
| character | 45,000 | 2048 | 4 |
| one of a crowd | 6,000 | 1024 | 1 |
| vehicle | 60,000 | 2048 | 4 |

**Phone:** a third of the triangles, half the texture side, one material. **Headset:** half, and never clear things over clear things. These are places to begin, not laws: measure in the game.

## What really costs

1. **Painting over.** Every clear layer paints the screen again: smoke, leaves, glass, hair. A few full screens of smoke can cost more than a million triangles. `effect.cost` counts it.
2. **Draw calls.** Every material on every thing is one. Two hundred chairs with one material each are two hundred, unless they are one mesh drawn many times (instances: same mesh, same material) or joined.
3. **Texture memory.** A picture of 2048 dots with its small copies takes about 5.6 MB when it is packed for the chip, 22 MB when not. Four maps, forty materials: that is a phone's whole memory.
4. **Lights that throw shadows** draw the scene again. One sun, two lamps.
5. **Bones and points that move,** in crowds.
6. **Triangles,** last. But triangles smaller than two dots cost far more than they show: that is what far copies are for.

## Corners as the chip counts them

The chip does not count the points of the mesh. A point is counted again for every border of the net, every hard edge and every material that meets in it. `facts()['chip_vertices']` counts the way the chip does. A cube has 8 points and 24 of these.

A ratio over 1.6 means too many borders or hard edges. Every border of the net costs anyway, so put hard edges exactly there, and nowhere else: `borders(o)` does it.
