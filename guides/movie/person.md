# A film through somebody's eyes

The strongest camera there is: no rails, no drone, one person who walks, looks, stops and is frightened. `blender/person.py` holds it.

```python
from person import Walk, through
w = Walk(places=[(0, 0, 0, 1.62), (4, 0, 5.2, 1.62), (4.6, 0, 5.2, .34)],      # seconds, x, y, height of the eyes
         looks=[(0, 0, -8, 0), (2.4, 35, 0, 0), (3.1, 0, 2, 0), (4.6, 12, 20, 12)],   # seconds, yaw, pitch, roll
         lenses=[(0, 24), (4, 18)], shocks=[(4.6, 1.0)])
through(w, fps=24)          # makes the camera of the scene
w.STEPS                     # every footfall in seconds: the sound uses the same ones
```

## A body, not a camera

- **Curves that never overshoot.** An ordinary soft curve slides past a stop and comes back, and the person looks drunk. `Walk` uses curves that do not.
- **The head turns first.** Eyes, then head, then chest about .17 s later. Flesh has weight: places are softened by .06 s, looks by .04 s.
- **Steps come from the ground covered:** .62 m plus .17 times the speed. The head sinks once a step by 1.2 cm plus 1.35 cm times the speed, and sways once every two steps.
- **Hands shake in four uneven waves,** never in one: one wave is a boat. Seven tenths of a degree is enough.
- **A shock rings** at nine a second and is gone in half a second: 1.6 degrees, 1.2 cm.
- **Eyes at 1.62 m** standing, 1.13 m sitting, .34 m on the floor. From standing to the floor takes .6 to .9 s, with 12 degrees of roll.
- **Lenses** 24 to 28 mm to read a screen, 20 to walk, 18 to run. Wide makes walls run.
- **They look at things.** Down at what they hold, up, at the handle, at the door, into the room. In 87 seconds one person had 120 marks for where he looks. A camera that only looks ahead is a camera.
- **What they carry moves by itself:** at the side when walking, in front when used, flung away in a fall.
- **Hands are not needed.** Keys that press themselves and a handle that turns are stronger than a hand that is not perfect.
- **Never cut where a person would walk.** A cut inside one pair of eyes feels like being moved by force. Walk through the door.

## Fast turns

Sharp pictures stutter in a quick turn. `finish.turned()` smears the picture along the turn at .62 of a picture's time, averaged as light. Where bright doors or lamps fly past, darken by up to a third as well: it keeps the changes of light under the safe limit (`scripts/flash_scan.py`).

## The set from the other side

- **From outside nobody may see the back of the inside.** While they are in the yard, draw only the yard: the back of a hall once stood in the sea like a strange house.
- **Backward through a wall gives empty pictures.** A lens that leaves a room rises first, then moves back. Search the draft for pictures without any contrast.
- **The lamp that follows a face gets weaker as the face comes near,** or the best moment is a white blot. If it is drawn already: divide by a soft copy of the brightness, then sharpen the small shadows.
- **Look at the second picture of every loud moment.** What screams must be lit.
- **Who looks at you looks with everything.** Body, neck, head and eyeballs turned to the lens in every picture: `face_to(root, head, face, eye, way, near)`. A face turned aside in a loud moment is furniture. At 20 mm and 20 cm it fills the picture.

## Doors

First 13 degrees while the latch gives, a wait, then the swing to about 112 degrees and a small bounce. A slammed door takes .27 s. What lies behind is a **real room, drawn from where the eye is in every picture**: a still picture in a frame is seen at once.

## Waking, breathing, the end of a dream

Lids from the inside, warm red, three tries before they stay open. Too bright and gray at first, color after 1.7 s. Then the look round, then the breath out: the longest sound of the film.

# Frights that are earned

| Kind | How |
|---|---|
| Something stands far away | under the last lamp, only an outline, one second; the lamp blinks; gone |
| Look back, nothing. Look ahead: it moved | turn round in half a second, hold a full second of nothing |
| What looks at you from below | dark water becomes clear in one circle, a lid opens |
| Everybody turns at once | the lamp dies three times; each time it comes back they are nearer |
| The screen shows your back | the picture on it is the true room behind you, a moment late |
| It is behind you in a mirror | black glass with a second true camera behind it |

- **Silence first.** A tenth to a fifth of a second of nothing before the hit. The gap is the fright, the hit only confirms it.
- **Air pulled in, then the scream.** A breath played backward for .4 s tells the body that something comes.
- **Half hidden is worse.** Haze, an edge, a doorway. Let the light do the cutting: two places with the lamp out between them need no movement at all.
- **A quick movement, never a white flash.**
- **A sound the viewer learns.** Its ticking is far away at first, overhead later, faster in the hunt. By then the sound alone is the fright.
- **Rest before each one.** Some seconds in which nothing happens, on purpose.
- **A chase breathes:** 2.6, 3.4, 2.8, 3.6, 2.4, 1.6, 4.6 m between them. An even gap looks tied to a rope.
