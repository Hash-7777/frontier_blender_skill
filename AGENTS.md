# For any model that opens this folder

This skill is plain text and plain Python. It needs no special product and no plug-in: a model that can write files and run a command can use all of it, and one that cannot still can use a good part. **It was written for frontier models that are strong in 3D and in Blender, and gives its best results with them.** Where one is weaker, it says what to do.

`SKILL.md` is the front door. Read this page once, find your row in each table, then go there.

## 1. How do you reach Blender?

| You have | Then |
|---|---|
| a shell | the normal way: every script runs Blender by itself, without a window. Test: `python3 scripts/doctor.py` |
| a live connection into an open Blender (you send Python, it runs there) | put the kit on its path and work in small pieces: `import sys; sys.path.insert(0, '<skill>/blender')`. Save the person's file first, build in a new scene, never empty theirs. `bl_kit.start()` clears everything: **do not call it there**; use the shapes, materials and `game.py` calls on their own |
| only a chat | write whole files the person can run, one at a time, each ending in one still. Say which command to run and what they should see. Ask for the still back |

## 2. Do you see pictures?

| | Then |
|---|---|
| Yes | one sheet a round: `python3 scripts/look.py scenes/open.py 1,45,90`, then open `out/look.jpg`. `guides/craft/critic.md` is your loop |
| Surfaces, letters, faces | never judged from a small picture: `look.py full.png at=.6,.4` cuts the place out at its true size |
| No | say so once. Then measure: `game.facts`, `game.check`, `game.distance`, the brightness of the subject against its background, the smallest distance between things that should touch. Show the person a still at every step and ask one exact question about it |

Never describe a picture you did not open.

## 3. How long may one command run?

If your commands end after two or ten minutes, start long work in the background and look again later. `render_film.py`, `film_night.sh` and `render_shot.sh` go on where they stopped, so a broken run is started again with the same words. Stills, `game_asset.py make`, `flipbook.py` and `draft` stay under a minute or two on a small laptop.

If your shell forgets the folder or its variables between commands, write every path out in full, each time.

## 4. How much can you hold?

| | Then |
|---|---|
| a large context | `SKILL.md`, then what `python3 scripts/pick.py plan ...` names for this job, `guides/craft/kit.md` before the first scene, and the one showcase scene nearest in technique |
| a small one | the same, one page a step, long pages by their parts (`pick.py read movie/sound 3`). Keep `notes.md` and trust it more than your memory |

More room is no reason to read more. What does not belong to this job makes the work worse. The scripts are quiet when no window is there; keep the chatter of other programs in a file and read its last lines.

Do not guess the name of a call: every file in `blender/` and `scripts/` begins with its instructions. Blender's own calls change between versions; when one fails, ask Blender (`dir()`, `help()`), not your memory.

## 5. Can you start other agents?

If the person is content with what it costs: a fresh one judges ideas, hooks and the finished work, and is given only the pictures (`guides/movie/crew.md`). One agent holds Blender; others write, measure and listen. Without other agents, do the judging later, from the pictures alone, and say in the notes that no fresh eye was used.

## 6. Where are you strong?

Be honest and use it.

| Strong in | Take | Watch |
|---|---|---|
| code and mathematics | clay, physics, effects, nets, procedural surfaces | beauty: more rounds with the critic |
| seeing | light, color, matching a picture, faults | numbers: measure before you claim |
| story and language | hooks, scripts, titles | the first rough: build it before you polish the words |
| long patient work | creatures, kits, whole films | show something every half hour |
| speed | many variants, drafts, props | the last tenth: it decides |

## 7. What every model does alike

- The questions of `guides/ask.md` first, five at most, each with an answer to offer. Then three lines: what it will be, for whom, how long it takes.
- Something to see early, and at every step.
- Plain words. No jargon the person did not use first.
- A yes before installing, before anything long, before anything that cannot be undone.
- At the end: what is finished, where it is, what was measured, what was not.

## Setting it up

Put this folder where your tool looks for skills, or simply tell your agent: *read `<path>/SKILL.md` and follow it.* Then: *make me a ...*
