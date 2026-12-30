# The whole film in two minutes, before the night

A film is judged by its movement, and movement cannot be judged from stills. The draft shows every picture of the film, moving, with its sound, minutes after the scenes are written. Everything below it is about what must be looked at before a long render starts, because a fault found in the morning costs a night.

## Order that saved a film

1. **The hardest thing alone,** still and moving, until the person says yes. Then the film.
2. **The whole film as a moving sketch,** small. 144 seconds at 960 x 540 took about an hour on a small laptop and showed every fault that single pictures hide.
3. **Not stills with a sliding lens.** A still moved through its own depth carries about 30 cm. More, and thin near things melt; a door with a still behind it reads as a picture in a frame.
4. **Search the whole film for the kind of fault that was named,** not only the place.
5. **Same lens, same light** for before and after, or the comparison proves nothing.
6. Send two copies: a full one, and one under 30 MB for the phone.

## The draft

```
python3 $SKILL/scripts/render_film.py draft            every shot, joined with sound/film.wav: out/draft/film.mov
python3 $SKILL/scripts/render_film.py draft open       one shot drawn anew, after a change
```

Blender's own workbench draws it: plain colors, one studio light, shadows, true movement. The scene file does not change (`ENGINE=draft`). Measured on a small laptop: 9.5 seconds of film, 285 pictures, in 13 seconds, joined and with its sound.

| True in the draft | Missing in the draft |
|---|---|
| the cuts, the speed, every movement, cloth and other shapes that change | fire, smoke, clear water, light that adds |
| where things stand, what hides what, where the shadow of the main light falls | the real lamps: a dark scene is as bright as a light one |
| the main color of each thing | relief, patterns, soft focus, reflections |

**So judge there:** the story, the order, the rhythm, dead seconds, jumps, whether a leap has weight, whether words can be read in time, whether the lens goes through something. **Not there:** surfaces, faces, fire, the last ten percent of the light. Those need one real picture each, in the engine of the film.

Send the person the draft with one honest sentence: *"This is a sketch of the movement. The surfaces come later."* `glance` shows fewer pictures in the engine of the film, when light is what you doubt.

## Movement before beauty

A film was once drawn finely for a whole night and thrown away the next morning. Not one picture was ugly. It did not move: rooms were pictures behind a frame, the creature slid, the lens jumped between places. So:

1. **The story as one unbroken line** of cause and effect, on a clock in seconds, told in five sentences.
2. **The hero alone,** clay, then skin, then moving in an empty room, until the person says yes to it.
3. **The whole film as a rough,** 960x540, light models, rough sound. It must be exciting at this size, without any beauty.
4. Sound. 5. Beauty. 6. The fine drawing, once, after one yes for the whole film.

- One picture moved through its depths carries the lens about 30 cm. Beyond that thin things melt. Never use it to tell a story.
- One clock file for picture, light, sound and words. Moving a fright then moves everything.
- Repair the kind of fault, not the place: "sounds like a motor" was said about a voice, and was true of the planks as well.

## Before the night

Go through this list. Each line was learned from a fault that was found too late.

1. **Every model from below and from behind**, not only from where the first shot stands. A thing closed underneath with one flat sheet turns into a mirror the first time it is seen from there.
2. **One real picture of each shot at full size**, at the moment that is hardest: water closest to the lens, the brightest fire, the smallest letters, metal seen flat.
3. **The way of the lens, after every change of a model:** the smallest distance to anything on its way, on every second picture. Models grow while they are being improved, and lenses then fly through them.
4. **The same engine for the test as for the film.** A quick engine draws drops as diamonds, and somebody then looks for a fault the film never had.
5. **Colors in the engine of the film.** Its tone curve bends a bright red toward orange. Draw three or four versions of the main color in one run, changing only the material, and choose there.
6. **The slowest shot measured, not the average one.** Multiply, say the hours, and offer what would make it shorter: `quick()` as the last line before `go()` (`blender/quick.py`), fewer steps in smoke, fewer passes where nothing is soft. A quality test needs a reference drawn the old, careful way, or it favors the new settings.
7. **Room on the disk, the charger in, one Blender, nothing else open.** Then `film_night.sh`, and `film_bar.py` in a window the person can look at.

## After it

```
python3 $SKILL/scripts/render_film.py check full      missing, broken, grainy and odd pictures, by number
python3 $SKILL/scripts/render_film.py sheet full      look at every shot with your own eyes
python3 $SKILL/scripts/flicker.py out/full/film.mov   never more than three flashes a second
$SKILL/scripts/deliver.sh out/full/film.mov My-Film   MOV, MP4 and a copy for a phone
```

A fault in ten pictures is ten pictures of work: `redraw`. Then look at the five pictures on each side of the new part: a changed thing throws a changed shadow. Put the joint inside a fast turn of the head, or take that one picture half from the old and half from the new. Say what is wrong and how long the mending takes, and let the person decide; do not start another long render by yourself.
