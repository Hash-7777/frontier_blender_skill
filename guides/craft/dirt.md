# Dirt

Clean things are the first sign of a machine. Dirty ones without a reason are the second.

```python
from dirt import dirty
dirty(wall, dust=.25, rain=.75, moss=.75, damp=.16, foot=.35)          # a material, a thing, or a list of things
dirty(boat, rain=.45, wear=.5, under='#8b8378', size=.6)
```

| | Where it is | Why |
|---|---|---|
| `dust` | on what looks up, in corners, never on what is handled | it falls and is not wiped |
| `rain` | long thin runs on what stands, strongest under edges | water takes dust with it and drops it |
| `mud` | up to the knee, in splashes that get rarer upward | wheels, feet, drops that jump |
| `wear` | edges, corners, around handles, under heels | hands and knocks. `under` is what shows: metal, wood, an older paint |
| `damp` | at the foot, darker and shinier, its upper line uneven | the ground is wet |
| `moss` | in joints, at the water, on the side without sun | it needs wet and shade |

- **Five layers at a fifth are better than one at full.** Squint: the thing must keep its color.
- **Dirt changes the shine more than the color.** Dust is dull on lacquer, damp is shiny on stone. Without it, it looks printed.
- **It ignores the borders of a thing** and follows the place: two boxes side by side share one splash.
- Dried mud has a thickness and a cracked rim. Wet mud shines.
- **In a game:** one picture of the years for large things (`tiles.py`), baked into the thing's own maps for small ones (`game.bake`). Never worked out in the shader.
