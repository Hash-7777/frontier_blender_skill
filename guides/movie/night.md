# Rendering through the night, on the computer you have

Two engines draw the same scene file. Start with the quick one; most shots never need the other.

| | `ENGINE=eevee` (the default of `render_shot.sh`) | `ENGINE=cycles` |
|---|---|---|
| How | the graphics chip draws the frame at once | follows light ray by ray |
| Cost at full size on a small computer | a few seconds a frame, a third of the memory | several to many times longer |
| Weak at | light that bounces, light through thin or clear things, reflections of what is out of the picture | time |
| Use for | rooms, products, places with few clear things; and always the first small preview | everything whose subject is paint, water, glass, skin, fire or daylight; whole films too, with the settings below |

### A whole film, ray traced, on a small computer

It can be done: 1,374 ray traced pictures at 1920x1080, with a car, a town, water and an explosion, took just under eleven hours on a laptop with 8 GB, about 28 seconds a picture. What made that possible, in the order of what it saved:

1. **Few rays and a good noise cleaner.** `render.json`: `{"*": {"engine": "cycles", "rays": "real"}, "blast": {"rays": "fire"}, "splash": {"rays": "water"}}`. `real` is 11 rays a pixel; held against 80 rays, a test picture was one step in 255 away. The cleaner also looks at the clean color and the slope of every surface (`CLEAN=ACCURATE`), so texture stays. What it does eat is weak texture: make stones and grain a little stronger than you think.
2. **`quick()` before `go()`** leaves out work nobody can see: small glowing things no longer count as lamps, the sky is drawn once and not for every ray, relief in layers becomes one, a hundred puffs of smoke become one box, five bounces instead of seven.
3. **Haze as a color, not as a volume.** `air()` turns far things into the color of the air. A real volume over a landscape costs more than everything else together. Keep real volumes for smoke and fire (`thin_air`).
4. **Light that has a way out.** Every closed glass costs a skin each way. A window is one sheet (`pane`), not a box. Only the shot with drops at the lens gets ten bounces (`"rays": "water"`).
5. **One Blender at a time,** and nothing kept between pictures: on 8 GB the second one halves the speed of both.

Before the night: one picture of **every** shot at full size, its seconds written down, times its length. The slowest shot decides the evening. The first pictures of each shot are looked at while the rest draws, and `check` finds the picture the cleaner missed.

What the ray engine gives for nothing, and the quick one has to be told: light under a car from a sunny road, the red of the paint on the ground beside it, the sky in a wet road, true shadows of clear things. What it does not give here: rings of light thrown by glass and water (switched off, they are noise at 11 rays). Paint them with a lamp.

### What the quick engine must be told

Each of these stands in the showcase scenes (`QUICK` is true when it draws):

- **What shiny things see behind the lens**: `probe(place, reach)` near them, `mirror(place, width, depth)` on still water or a polished floor.
- **Light that has bounced**: a weak wide light where the bounce leaves (under a lampshade, by a sunlit wall). If its middle sits inside an object, switch its shadow off, or that object blocks all of it.
- **China, paper and leaves**: `china(..., lamp=...)` makes them shine by themselves; light passing through comes out as grain.
- **Clear water**: draw the floor in the water, bent by the swell.
- **Shadows under open sky** come out too light: lower the sky, not the sun.

Then render one frame with each engine, put them side by side, and correct the quick one until the difference no longer matters.

- **Preview everything first**: `RES=640x360 SPP=6 STEPS=1` plays whole shots in minutes. Look for dead stretches, jumps and landings there, never in the full render.
- **Let the computer choose the work**: with `SPP=auto` (the default) `render_shot.sh` first runs `scripts/plan_render.py`. It draws three frames of every shot lightly and then twice as carefully, compares them the way an eye would, and gives the careful drawing only to the stretches where a difference shows. It prints the minutes for each shot and the whole film before the long render starts. Tell the person that number.
- **Keep the disk free**: `CLIP=1` turns each shot into a clip as it finishes, counts its frames, and only then removes them.
- With `cycles`, most of the cost is the surfaces, worked out again for every ray. `NOISE=0.13 SPP=20` with the noise cleaner could not be told from twice the rays; compare again on a new scene. Keep persistent data off on a small machine: it filled the memory and doubled the time.
- The first run on a machine prepares the graphics chip and can take a minute or two. It is not the scene.
- Time a frame of **every** shot at full size, add them up, and tell the person before starting; the wide shots cost several times the close ones. A render can stop and go on; `scripts/shot_bar.sh` shows how far it is. One render at a time, and no voice model beside it.

## On any computer

A film must come out of an ordinary laptop. Plan for the weakest computer in the room, not for a large graphics card: a small, light film that is finished beats a heavy one that never is.

- **Ask the computer, not the person.** `python3 <skill>/scripts/plan_render.py name:frames ...` reports the memory, the free disk and the real minutes. `--minutes 45` (or `MINUTES=45` for `render_shot.sh`) fits the film into that time: first the careful drawing goes, then the picture is drawn smaller and enlarged into the clip. It always says what was given up, and never drops a frame.
- **Let it run beside other work.** The render goes shot by shot, at low priority, and can be stopped and started again at any moment; finished frames and clips are kept. Never run a voice model beside it on a small memory.
- **Spend where the eye is.** Soft wood, cloth and walls need almost no samples; sparkling metal and moving water need twice as many. That is why each shot is measured by itself.
- **What costs time, in order:** samples, then the number of pixels, then surfaces worked out by the scene (each bump is worked out three times). Reflections and saving the file cost little: leave them on. Shadows cost little with two or three lamps and most of the picture with ten: see below.
- **When a picture costs more than two or three seconds, measure before changing anything.** Draw the same frame with one thing switched off at a time (samples, shadows, movement blur, haze, reflections, half the size). In a long hall with twelve lamps, shadows took four fifths of the time; joining a thousand loose bolts into a few hundred parts changed nothing. Then switch off the shadows nobody can see (the far lamps, the sun that lights only a planet), and ask `gi_cubemap_resolution` for 256: the same picture in little more than half the time. At 128 the gold went dark, so stop there and compare the pictures side by side.
- **Through the night, on somebody's own computer.** `GPU_MAX=90` lets the graphics chip rest after every picture, a ninth of the time it has worked, and longer when a Mac says it is hot; the time grows by a tenth. Say how long it will take, that the charger stays in and the lid open, and that it goes on by itself: `scripts/film_night.sh` starts it again if a shot breaks off, and only a stop by hand ends it (exit code 130). Measure the load for a minute at the start instead of trusting the number. To know what to promise: a film of 4,620 pictures at 2560x1440, a hall full of reflections with haze, took 4 to 9 seconds a picture on a small Mac with 8 GB, 20 for the one shot that needed the most careful drawing, and 3.7 MB of disk each: with the rests a little under nine hours, and 17 GB. A person can watch it on `scripts/film_bar.py`.
- **A full disk ends a night at one picture,** and a chain of commands then jumps to the next step as if all were well. `render_film.py` makes room by itself when less than 3 GB are free; for other work `scripts/room.py 5 <folders>` turns the oldest finished pictures into JPEG, a third of the size, each read back before the old one goes. After any break count the pictures, never trust that the next step has begun.
- **One at a time, or two?** Two frames side by side are quicker only while one of them leaves the graphics chip waiting. A heavy scene at full size fills the chip by itself; then two hold each other up, and the film is finished later than one at a time. It cannot be guessed from the scene, so `plan_render.py` and `render_film.py` measure it before a long render (`JOBS=1`, `LANES=1` or `2` set it by hand). Never a third, and never a preview or a voice beside them.
- **Know when to stop looking for speed.** Once the lamps nobody sees have lost their shadows, switch each effect off once more, one at a time, on a full-size frame. When every one of them saves next to nothing or can be seen to be missing, the cost is the place itself: leave the picture alone, let it run overnight, and say how long it takes.
- **A stronger computer for hire** is worth thinking about for four times the pixels or twice the frames, not for a film that is ready by morning. Untried here: draw ten pictures on it first, count the hours of copying, and never mix two computers inside one shot, because two graphics chips need not draw the same picture.
- **Build light.** One shot of a hundred frames with a slow camera costs a third of three hundred. Share one mesh between copies, keep surfaces made by the scene instead of large pictures, light with few lamps, and cut on the beat instead of holding.
- **Without a usable graphics chip** the planner says so and measures the ray engine on the processor instead. Then keep built worlds for one or two hero shots, and carry the rest with flat drawn shots, which cost half a second a picture. A single frame drawn well, with a slow move over it, can be a whole shot.
- **What differs between systems.** Clips and delivery files are made by the system's encoder on a Mac and by ffmpeg elsewhere (`scripts/clip.sh`). The listening check (`hear.swift`) needs a Mac. On Windows run the scripts in the Bash that comes with Git.

## Before the long night

- **One picture of every scene at the exact settings of the night:** size, rays, full hair. Then the log, then the first pictures after a minute. A night once died in its first minute.
- **A file of yours may not be called like a part of Python** (`numbers.py`, `random.py`, `types.py`): it hides the real one, and something far away falls over.
- **Bake modifiers once before a moving shot:** 4 s a picture became .13. A run in one go beats picture by picture.
- **Patterns for copies do not stay in the scene.** A hidden ball a meter wide blocked a lamp for a day. Look at the scene as a mesh: it shows what hides in the dark.
- **Everything the film needs lies in its own folder,** the added Python packages too. A folder somewhere else gets tidied away in the middle of the work.
- **Work folders end in `.noindex`** on a Mac, or the system reads every new picture.
- **Pause, do not fight.** The night's Blender can be held (`kill -STOP`), a test drawn, and let go again (`kill -CONT`). Two at work make both slow.
- **Do not edit a shell script that is running.** What it calls later may still change.
- **Draw again only what is missing.** Pictures carry their number: take out the fifteen that are wrong and start the same command.
- **A thing is saved when it was started once from its new place,** not when it was copied there.
- **Look at every effect at the final size.** A smear with steps nobody saw at 540 was corrugated paper at 1080.

## Few rays, and still calm

Six rays a picture crawl. `near.near('shot')` writes the distances, about a second a picture, and `steady.py` looks every point up in the three pictures before and after it, where it truly was then, and takes the mean of those that agree. Six rays then look like thirty. What moves by itself keeps its own picture.

```
python3 $SKILL/scripts/steady.py frames/hall near/hall frames/hall-calm
```
