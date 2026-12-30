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

## A wave that breaks

```python
from breaker import Breaker
B = Breaker(high=14, level=-1.4, day=0); B.graze(60)          # from 1.5 m at a beach to 15 m; day=1 in sunlight, then without graze
B.run(lambda t: 44 - 9 * t, eye=lambda t: (0, 0, 1.9), broken=lambda t: .3 + .14 * t)          # meters away, the lens, 0 steep to 1 thrown over
```

**What makes it a wall:** one smooth face, one color running from teal to black, foam as dots. **What makes it water:**

- **Its shape is made new for every picture.** Back, crest, thrown lip, hollow face, foot; and how far it has broken differs along it, so one end curls while the other still stands.
- **Everything on the face climbs.** The water is drawn up, so ribs and threads of foam run upward, pulled long.
- **Torn white water is round and lumpy.** Pointed ridges are ice or snow.
- **Drops are one or two pixels thick,** many thousands, each on its way, as long as an open shutter sees it. Thicker ones are needles. Mist behind the crest and at the foot.
- **A light that grazes from one side.** From the front the relief is gone, and it is a wall again. Let only the wave have it.

**The scene round it:** first take something away. The lamp of the tower dies, the water leaves, things lie on the bare ground of the sea, it is quiet: half a second of almost nothing. Then the wave. Its shadow arrives before it does. What moves stops at the wall: look at the picture in which the door closes. Afterward one small black pool that grows under the shut door, the cheapest echo of a big scene.

**Its sound:** `scripts/water_sound.py`: `leaves()`, `comes(far=)`, `lands()`. Loudness and brightness follow from the distance.
