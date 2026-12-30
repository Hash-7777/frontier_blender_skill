# Plants

Leaves decide whether a place lives, and nothing costs more when done wrong. `blender/plants.py` does all of it:

```python
import plants as G
S = G.sheet('out/plants', ['broad'] * 3 + ['small'] * 3 + ['petal'] * 2 + ['feather'] * 2 + ['palm', 'grass', 'fallen'], 2048)
T = G.tree(S, 'broad', high=7, wide=6, stems=2, seed=3);  print(T.price());  T.lods('Tree')
```

One sheet, one material, for every plant of the place. Real leaves are built, with a fold, a rib and veins, and drawn once. In Blender set `T.matter = G.leaf_matter(S, thin=.45)` to see light through them; a game does that in its own shader. Kinds: `broad` `small` `toothed` `lobed` `feather` `palm` `grass` `fallen`, and the flowers `petal` `blossom` `rose` `daisy`; a new one is a few lines in `spray()`.

| | |
|---|---|
| `tree(S, kind, high, wide, stems, shape='ball', 'umbrella' or 'spire')` | it grows year by year: twigs reach for light, shaded ones die, and each branch is as thick as what it feeds. `clear` is the share of the height without leaves, `most` how many twigs it may have |
| `bush(S, high, wide, flowers='petal', bloom=.6)` | on stems that are seen, leaves down to the ground; flowers only where light is |
| `hedge(S, long, deep, high)` with `core(h)` | nearly flat, a soft top, leaves that break the edge |
| `vine(S, edge, out, drop)` | long and short strands over a wall, the wall seen between them |
| `palm(S, high)` | upright leaves inside, arching ones around, dry ones below |
| `tufts(S, points)`, with `lie=True` and `kind='fallen'` | grass; leaves on the ground |

## What makes a crown look real

- **No dark shell inside.** It is the first thing one sees from below: black holes between the leaves. Branches and sky belong there. A hedge alone may have a dark body, because nobody looks in.
- **A leaf has its true size.** 8 to 12 cm for a street tree. A card may be 80 cm, the leaves on it not.
- **Shade is measured,** not painted: every spray is darker by what hangs between it and the sky (`settle`).
- **Light comes through.** Seen against the sun, leaves are yellower and brighter than from the sunny side. In the game's shader: add `color * vec3(1.6, 1.5, .6) * max(0, dot(-N, L)) * .5`, and a little of it without the shadow.
- **Shading of the whole crown,** not of the card: the directions point outward from the middle and are in the file. Do **not** turn them round on the back of a card, or half of the leaves go black.
- **Cards seen from the side fade.** `a *= smoothstep(.06, .30, abs(dot(true_normal, view)))`. Without it they are streaks.
- **Young leaves outside are lighter and yellower,** old ones inside darker.
- **The foot spreads and goes into the ground;** the ground beside it is darker. Nothing floats.
- Flowers stay under 80 % of full color and have two hues and shade between them.

## For a film: leaves that are built

`T.real('Tree')` instead of `T.mesh('Tree')`: the same tree, the same wood, but every leaf is a small bent sheet with a rib, waxy above and dull below, some of them spotted or dry at the rim, and each moves by itself. A tree of 6 m has about 360,000 faces. Use it for the one or two trees near the lens; the others stay cards, and nobody finds the border. **Count first:** a full tree is up to a million faces, and five of them at once stopped an 8 GB computer.

One flower or one leaf for a close-up: `leaves.bloom('Rose', 'rose', .05, open=.8)`. Petals follow the golden angle, `open` runs from bud to flower, `age` lets it hang.

Movement: `guides/craft/wind.md`.

## What they cost

| | Triangles near | Farthest | Painted over |
|---|---|---|---|
| street tree of 6 m | 6,500 | 370 | 6 to 8 times |
| flowering bush | 3,700 | 250, or 84 from 45 m | 8 |
| palm | 900 | 470 | 5 |
| hedge of 6 m | 4,900 | | |

- **The cap.** A tree grows more twigs than a game can pay for. `cards=300` keeps the best spread ones and makes them a little larger; `real()` still builds them all.
- **Fewer and larger cards, never thinner ones.** `lods()` grows them until the measured cover of the crown is the same as near by. A far tree that becomes thin has lost its leaves in the small copies of the picture: `S['cover']` says by how much to strengthen the cut there.
- **Cards are cut along the leaves:** about half of a square. The other half would be painted for nothing.
- **Cut out, not see-through.** Under every empty place the color of the leaf runs on, or each gets a light rim.
- **Shadows from a far copy,** and only near by. Grass throws none.
- Four shapes of a tree, turned and scaled, are a wood.
- The second set of corner colors, `wind`: red how far it bends, green each spray's own moment, blue the flutter at the rim.
