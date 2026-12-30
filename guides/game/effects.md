# Effects

`blender/effect.py` builds sparks, smoke, dust, fire and magic from layers, as a pure function of time: any moment, any order, the same picture. `scripts/flipbook.py` turns one into a sheet that every engine can play, and says what it costs.

```
python3 $SKILL/scripts/flipbook.py blast              ready ones: blast embers step hit spell
python3 $SKILL/scripts/flipbook.py my_effect.py grid=8x8 size=128
```

```python
from effect import layer
LAYERS = [layer('sparks', 60, life=(.3, .9), speed=(4, 9), spread=180, pull=1, drag=1.2, size=(.012, .02), look='spark', color=['#fff', '#ff8a2a', '#5a0c00'])]
SECONDS, HEIGHT = 1.0, 3.0          # how long, and how many meters the picture shows
```

## Four jobs

| Layer | Job | Time |
|---|---|---|
| flash | says *now* | .05 to .12 s, gone before anybody names it |
| something fast | sparks, a ring, thrown stones: direction and force | .2 to .6 s |
| something slow | smoke, dust: size and place | 1 to 3 s |
| something that stays | a scorch, chips on the floor, a glow | until it is forgotten |

**Contrast of speeds is what feels strong.** Everything at one speed is a screen saver. Three to six layers; each must have a job, or it goes.

- **First the shape, then the color, then the detail.** In black and white, small, is it still clear what happened and where?
- **It starts before it starts:** a hit has a tenth of a second of gathering, a door of light draws dust in first.
- Fast at the beginning, slow at the end: `drag` does that. Straight lines at one speed are what cheap effects have in common.
- Smoke is eaten away from its thin places, it does not simply fade: `puff` does it.
- Light that adds (fire, sparks) has no edge; smoke covers. `flipbook` keeps both in one sheet.
- Colors go from hot to cold: white, yellow, orange, dark red. Magic keeps the order with its own colors.
- The player must see the enemy through it. Clear the middle early.
- Every effect has a sound at the same moment, and moves something: a lamp, grass, the lens a little.

## Its price

`cost(layers, seconds)` answers the three questions that matter:

| | | Keep under |
|---|---|---|
| **painted over** | how many times the whole screen is painted at the worst moment | 1.5 on a phone, 4 on a computer |
| **alive** | particles at once | 100 for a common one, some thousands when the chip moves them |
| **draw calls** | layers | 6 |

- Fewer large puffs beat many small ones, until they cover the screen. Cut corners away: a puff in an eight-sided card paints a third less.
- **A sheet** is one card instead of thirty. Good for blasts, fire and smoke that are seen for a second. Its light is baked, and it always faces the player.
- **Cells:** 6x6 for a blast, 8x8 for smoke, 4x4 for a spark. Engines can blend between two cells: then half of them are enough.
- `flipbook` warns when a cell is cut off, a loop jumps or the sheet is mostly empty.
- **Far away** it has its own far copy: beyond 30 m the flash and the smoke, beyond 80 only the flash.
- Give each effect a sphere outside of which it is not even worked out, and an end. Effects that never end are the usual reason why a game gets slower by the hour.
- Soft where smoke meets the ground: let the engine fade the card near surfaces.

## In a film

The same `Effect`, drawn in the scene: `go('blast', before=lambda f: E.at(sec(f)))`. For fire that fills the picture use `fire.py`, which solves real flames.
