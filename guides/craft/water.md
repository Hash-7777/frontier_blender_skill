# Water

What people see in water is never water: it is the sky, the wall behind it, and the ground under it, broken by waves. So first build what it mirrors. Water in an empty scene is a gray sheet.

```python
import waves as W
lake = W.Water(wind=6.5, reach=320, way=(1, .22), deep=2.6, loop=4)
sea = lake.sheet((-60, -14), (60, 15), eye=(0, 1.5), ripples='cache/tiles/ripples', ground=lambda x, y: ...)
foam, _ = places.waterline(hull, 0, .13); foam.data.materials.append(W.foam_matter()); lake.ride(foam); lake.afloat(boat, (3.6, 1.2))
```

| Three sizes | Made by | Without it |
|---|---|---|
| **Waves,** as high and long as wind and open water make them | `Water(wind, reach)`. A pond of 60 m in a light wind: 1 cm high, 20 cm long. A canal: 6 cm, 1 m. A lake: 25 cm, 5 m | a boat on an ocean in a bathtub |
| **Ripples** on them, three copies of one tile sliding across each other | `tiles.py ripples`, `ripples=` | oil |
| **Rings** where something fell | `rings(S, clock)`; rain on a road: `places.road(rain=.85, clock=sec)` | a mirror |

- **The edge tells more than the middle.** Shallow water is clear, foams where it ends, and leaves a dark wet band above it with moss in the joints: `dirt.dirty(wall, damp=.16, moss=.75)`.
- **A hull lies on the average of the water under it,** a moment late. A long boat is calm where a short one nods. `afloat` measures it.
- **Light goes through it, too:** the net of bright lines on the ground and on the wall beside it is `ripples_light.png`: two copies sliding, the darker of the two at each point.
- **Low lens, low sun.** From 1 to 2 m above the water, looking along it, nearly everything is mirror.
- **Water throws no shadow.** A clear sheet that does is worked out again for every lamp: once it took 6.5 of the 8 seconds of a picture. `sheet` switches it off.
- **What it costs a game:** about 16,000 triangles finer near the eye, one tile of 1024, twelve waves in the corner shader (`lake.shader()`), nothing drawn twice: mirror a small sky picture, not the scene.

## Puddles

`tiles.py road` writes a second picture, `_low.png`: how deep each place lies. Rain fills it from the deepest. First the whole ground gets darker and a little shiny, then water stands at the curb, in wheel tracks and where somebody dug. In a puddle there is no relief of the ground: it is flat, dark, and shows the sky.

## A wave that threatens

- **First take something away.** The lamp of the tower dies, the water leaves, things lie on the bare ground of the sea, it is quiet. Then the wave.
- One sheet, lifted along a moving line, its top leaning forward, its front hollowed. Foam and the green light through the thin crest come from the same number: how near a point is to the crest.
- Its shadow arrives before it does.
- **What moves must stop at the wall.** Look at the picture in which the door closes: a wave once came through the wallpaper seven meters ahead of itself.
- Afterward, one small black pool that grows under the shut door for four seconds. The cheapest and best echo of a big scene.
