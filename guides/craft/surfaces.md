# Surfaces with a past

The rule under all of them: **big, middle, fine**, three sizes of change that do different jobs, and one thing that tells a history: where hands go, where water ran, where light bleached.

`Surface` in `blender/surfaces.py` builds them from sums: masks between 0 and 1, colors laid over each other, relief in meters.

```python
s = Surface('old paint'); chips = (s.noise(70, 6, .68, .5) + s.edge() * .26).step(.585, .625)
s.done(s.color('#6d0d0b', (chips, '#34302d')), .24 + chips * .3, [(1 - chips, .0003)], metal=chips * .85)
```

## Causes of wear

| Cause | Where | How it looks |
|---|---|---|
| hands | 1.0 to 1.3 m on walls, round handles, on grips | darker, shinier, never above reach |
| feet | the middle of a path, the foot of doors | color rubbed away, gray |
| water | under edges, from the top down | runs pulled twenty times longer than wide, a dark rim where it dried |
| sun | on the side that faces it | paler and yellower |
| dust | on everything that looks up, in corners | dull, gray-brown, gone where things are used |
| knocks | edges and corners first (`edge()`) | paint, then primer, then metal, then rust round it |

**Multiply the masks.** Wear on every edge alike is not wear: `edge() * noise(30).step(.4, .6)`.

## Values that are true

| | Color | Rough | Metal |
|---|---|---|---|
| coal, black rubber | never under .02 | .9 | 0 |
| fresh snow, white paint | never over .85 | .5 to .9 | 0 |
| bare metal | .5 to .95, with its own tint | .05 to .5 | 1 |
| painted or rusty metal | the paint's, the rust's | .3 to .9 | 0 |
| skin | reddish where blood is near | .35 to .6 | 0 |

A thing is metal or it is not: half a metal exists only at the soft border of a chip. A surface with one roughness everywhere is plastic.

## Recipes that held

| Surface | Recipe |
|---|---|
| Old varnished wood | rings cut at a slant, soft first and hard last; pores in the soft part; amber varnish in clouds, crazed, worn through; each board from another place of the tree, grain along its longest side (`oldwood`) |
| Printed wallpaper | crisp print with thin ink, seams every 53 cm, brown runs from above, rubbed dark at the hand's height, a tear that shows plaster |
| Painted doors | coat on coat, chips at the edges, gray round the handle, kicks at the foot |
| Concrete | near black (.03 to .09), joints of the formwork, runs, pits; wet patches change the shine, not the color alone |
| Dead skin | livid ground, yellow at the edge of bruises, dark in folds, pale on ridges, raw where it peeled, 900 pores a meter |
| Teeth | ivory, never white; brown at the root, gray at the edge, cracks along the length |
| Clay | lumps of 2.2 mm, thumb prints .3 mm, rakes in two directions, a little light inside |
| Sea | true waves, foam from their tops, dark blue green, .07 rough and .6 in the foam |

- **A weave finer than two dots of the picture swims.** Let it fade with distance.
- **Random marks can form a known sign.** Look at each one at full size.
- **A pattern repeats** for every eye after the third time. Shift, turn or break it.

## An old house from inside

- **Plastic is one color, one shine, one soft edge.** Wood turned real when the picture held rings, pores and cracks, when shine and relief came from the same board, and when every piece was cut from another place of it (`oldwood.py`).
- **Grain runs along the longest side** of every piece; strips above and below a panel need it flat, or it smears at the corners.
- **A panel is a set of steps:** post, bead, hollow, slope, raised field. A flat box with a line round it never looks carved.
- **Old wallpaper:** a dense printed pattern, slightly raised, on paper with fibers; then stains, torn places, seams, soot at the top, wear at the height of a hand.
- **A weave finer than two dots of the picture swims** when one walks. Let it fade into soft noise with distance.
- **Clay is not white plastic:** lumps, thumb prints, rake marks in two directions, pores, a little light inside.
- **Look at every scratch and stain once at full size.** Chance can write a sign everybody knows.
