# Plants

Leaves decide whether a place lives, and nothing costs more when done wrong. `blender/plants.py` does all of it:

```python
import plants as G
S = G.sheet('out/plants', ['broad'] * 3 + ['small'] * 3 + ['petal'] * 2 + ['feather'] * 2 + ['palm', 'grass', 'fallen'], 2048)
T = G.tree(S, 'broad', high=7, wide=6, stems=2, seed=3);  print(T.price());  T.lods('Tree')
```

One sheet, one material, for every plant of the place. Real leaves are built, with a fold, a rib and veins, and drawn once. Kinds: `broad`, `small`, `feather`, `petal`, `palm`, `grass`, `fallen`; a new one is ten lines in `spray()`.

| | |
|---|---|
| `tree(S, kind, high, wide, stems, shape='ball' or 'umbrella')` | branches reach for light and are as thick as what they feed |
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

## What they cost

| | Triangles near | Farthest | Painted over |
|---|---|---|---|
| street tree of 6 m | 6,700 | 330 | 7 times |
| flowering bush | 3,800 | 250 | 4 |
| palm | 900 | 470 | 5 |
| hedge of 6 m | 4,900 | | |

- **Fewer and larger cards, never thinner ones.** `lods()` grows them until the measured cover of the crown is the same as near by. A far tree that becomes thin has lost its leaves in the small copies of the picture: `S['cover']` says by how much to strengthen the cut there.
- **Cards are cut along the leaves:** about half of a square. The other half would be painted for nothing.
- **Cut out, not see-through.** Under every empty place the color of the leaf runs on, or each gets a light rim.
- **Shadows from a far copy,** and only near by. Grass throws none.
- Four shapes of a tree, turned and scaled, are a wood.
- The second set of corner colors, `wind`: red how far it bends, green each spray's own moment, blue the flutter at the rim.
