# Light and air

- **One light with a reason.** Say what it is: this window, that lamp. Everything else is weaker and has a reason as well.
- **Hard or soft is its size as seen from the thing.** A lamp of 10 cm at 2 m draws every pore, a window at 1 m forgives everything.
- **Texture lives where light grazes.** From beside and a little behind, never from the lens.
- **Three brightnesses:** what matters, what surrounds it, what may go under. Squint: the subject still has to stand out.
- **Never an empty background.** The dark needs a place in it.
- **Metal and glass show the room, not themselves.** Give them something to look at: a bright card, a dark one, a warm wall behind the lens.

## The hour decides

```python
import light
light.hour(16.6, lat=30, day=250, north=128)          # sun, its color and strength, the sky, and the lens, from the hour and the place
```

A sun of 5 degrees is a twentieth as strong as at noon and deep orange, because its light comes through ten times more air. Set by hand, one of the three is always wrong. Before nine and after four a place has shape; at noon it is a map.

## Ray by ray

**At night** `daylight.night(up, turn)` gives a moon, clouds it lights from behind and a cold hard light. Then: no lamp that shows in the water or on wet ground (`visible_glossy = False`), and nothing that only stands for a light may throw a shadow. A model of a moon once kept a whole pier in the dark for days.

**In a film** the true engine (`ENGINE=cycles`, `guides/movie/night.md`) brings what no trick does: red light from a red wall, soft dark in corners, the sky in a wet road. Start with the quick engine, and give the true one the shots that live from light.

**In a game** the same rays are followed once, at your desk:

| | Costs the game | For |
|---|---|---|
| `light.into_corners(things)` | nothing | small things, dense nets |
| `light.bake_light(things, 'out/light/yard', sun=False)` | one picture for a whole yard | walls, floors, houses. The sun stays the game's own, so its shadows can move |
| the same with `sun=True` | the same, and no shadows drawn at all | places where nothing moves |

`color x light x times`, no more. A room with kept light runs quicker than one with three lamps and looks like a film. Things that move take their light from the nearest place: one color for up, one for down, every two meters.

## Set-ups that held

| For | Key | Others |
|---|---|---|
| a thing on a table | warm (1, .92, .82), from high left, as large as the thing | cold (.70, .83, 1) from behind right at three quarters of its strength |
| a face, a creature | warm and hard (1, .87, .70), almost a point, high and beside | cold rim (.48, .68, 1), a small warm one opposite, fill nearly nothing |
| a room by day | sun 6 to 15 degrees high, through something: leaves, bars | the sky, and a weak wide light where the sun leaves the wall |
| fear | one strong lamp **behind** the thing, the next lamp dead, haze between | an eye light that only the eyes receive |
| a morning | sun through real leaves, curtains, one plant's shadow | cream, never white |

- **The shade makes the drama,** not the lamp. Lower its rim: the light is cut off, stands on the wall as an arc, and leaves dark between two lamps.
- **An empty blur is the cheapest-looking background there is.** Old concrete with water stains, a wet floor, covered shapes standing in it: give the dark a place.
- **Two rims, one cold, one warm,** a warm key from the side, hardly any fill.
- **A glow or a stain without a reason:** switch the lamps off one by one, at tiny size. Ten seconds each.

## Air

- **Haze** between .017 and .05, uneven, slowly moving. **Only the key may light it:** set the volume factor of every helper to 0, or a lamp near the lens becomes a glowing cloud.
- `lamps.cone` and `lamps.dust` show the light without the price of real haze. Motes are a third of a millimeter; none within a meter of a lamp.
- Far things take on the color of the air (`matter.air`).

## Lamps that live

- A lamp that dies is a wire that cools: it heats in .04 s, cools in .08. Red leaves last (`lamps.wire`). It stutters first.
- A flame moves its shadow more than its strength.
- **No white flashes.** Never more than three large changes of light in a second.

## The lens and the print

- 45 to 85 mm for things, 28 to 40 for places, 18 to 28 for a person who runs. A small thing close up has little in focus, a courtyard has everything.
- Focus on the near eye.
- **A print, not a filter** (`color.md`, `blender/finish.py`): soft shoulder in the lamps, cool shadows, warm lights, glow only from what is really bright, corners a little darker, grain less in the lights.
- Burnt under a thousandth of the picture, black under a fifth. **Too dark for a phone** is the most common fault: lift the subject, not the room.
- **Find a stain of light** by switching lamps off one by one at tiny size.

A color for every part of a film, decided before the first lamp: a line of six swatches is enough. Neighbors differ, the end answers the beginning.
