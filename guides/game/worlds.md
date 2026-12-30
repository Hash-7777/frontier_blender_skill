# Places one can walk through

1. **Gray boxes first,** true size, walked through by a person of 1.8 m with eyes at 1.62. Doors, steps, how far one jumps: measured in the game, then written down. Beauty never moves a wall afterward.
2. **One thing to walk to.** From every point where the player stops, something larger or lighter shows the way. Frame it: a gate, two trees, a slope.
3. **Three distances:** near with detail, middle with shape, far with outline only.
4. **Kits,** not single walls (`mesh.md`). Then three layers over them: what broke, what grew, what people left.
5. **Things in groups of a cause:** three crates and the rope that tied them, not one crate every two meters. Turn them by uneven angles.
6. **Light last, with one idea.** Bake what does not move.

## Many of one

- Same mesh, same material: the chip draws ten thousand stones in one go. Vary size (.8 to 1.3), turn and color by their place, not by new meshes.
- Scatter by rules: not on slopes over 35 degrees, not on paths, thicker near water, larger ones farther apart. A distance that no two may come under looks natural, pure chance makes heaps.
- Pieces of a field in cells of 16 to 32 m, so that what is behind the player is left out at once.

## Plants

- A tree: trunk and large branches as mesh, 6 to 8 sides; leaves as cards with a small bend, four to eight on a picture. Cards point outward from a ball in the middle of the crown and take their shading from it, or they flicker like paper.
- Cut the cards close to the leaves. Empty corners are painted as well.
- Cut out, not see-through: clear leaves cannot be sorted.
- `wind(o)`, far copies, then two crossed cards.

## Ground

- One mesh in squares of 64 or 128 steps, finer near the player. A net of 1 m is enough for hills; stones and roots are things.
- Paint with four grounds in the vertex colors: grass, soil, rock, sand. Rock by steepness, sand near water, snow by height.
- Edges of roads and lakes hide under grass.

## Memory

Count the materials of the whole place, not of each thing. Forty materials with three maps of 1024 dots are 170 MB; the same place with six shared ones is 25.
