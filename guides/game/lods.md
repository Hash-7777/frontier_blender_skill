# Far copies

A thing that fills a tenth of the screen needs a hundredth of its triangles, and nobody will ever know, if the moment of the change is right.

`lods(low, (.5, .25, .1))` makes the copies, **measures** how far each one's skin stands from the first in millimeters, and works out from which distance that is smaller than a dot and a half on the screen:

```
distance = error x height of the screen / (2 x tan(view / 2) x dots)
```

The report gives the distance and the share of the screen's height, because some engines want one and some the other. Give the game's own screen: `"screen": {"height": 1440, "view": 70}`. A phone has fewer dots and may change much earlier, a headset later.

- A copy that saves less than a quarter is left out: it costs memory and brings nothing.
- **LOD1 good enough from 10 cm?** Then the near one is too heavy. Start with it.
- **The farthest** loses whole parts, not corners: wires, screws and handles thinner than a dot go (`drop_small`). A collapsed wire is a splinter.
- They share one texture and one net. A new texture for a far copy would be a second material.
- Bones: fewer in the distance. Fingers go first, then the face.
- **Change softly** where the engine can blend dots; where it cannot, wait a little longer in both directions, or it flickers at the border.
- **Beyond the last:** a flat card with the picture on it, two or three crossed for trees and bushes, or nothing at all. Say from where on a thing vanishes.
- Everything small on the floor may vanish early: at 20 m nobody misses a cup.

What must keep its size for the player (a door, a gap to shoot through, the collider) never changes with distance.
