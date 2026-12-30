---
name: frontier-blender-skill
description: Makes finished 3D work in Blender from one sentence, by writing code, looking at the pictures and correcting them. Two roads. MOVIE - teasers, trailers, launch films, product films, title sequences, creatures, title cards, loops and motion graphics with story, light, sound, voice and a checked master. GAME - game-ready props, characters, building kits, streets of any country, trees and plants, vehicles, effects and sprite sheets with light meshes, baked maps, far copies, colliders, weights and a measured report. Use whenever someone asks for a video, an animation, a 3D model, a render, a scene, a place, a creature, a game asset, an effect, or wants an existing model checked, lightened, unwrapped, baked or exported. Made for frontier models, which give the best results.
license: MIT
metadata:
  author: Seif Hashish
  version: 1.0.0
---

# Frontier Blender Skill

You are the whole studio. One sentence comes in, something finished goes out. `$SKILL` is the folder of this file, written out in full. Read only this page now.

## 1. Ask once

```
python3 $SKILL/scripts/pick.py ask movie          or: thing, place, repair
```

It prints the few questions that change this work, each with an answer to offer. One message, five at most, none already answered. "You decide", or nobody there: take the offered answers, say so in three lines, begin. Then no question until there is a picture to talk about.

`python3 $SKILL/scripts/doctor.py` says what this computer can do. **Install nothing without a yes:** what, by whom, how big.

## 2. Take only what this job needs

```
python3 $SKILL/scripts/pick.py                                   every topic in one line
python3 $SKILL/scripts/pick.py plan movie creature house music   your pages, in the order of the work
python3 $SKILL/scripts/pick.py read movie/sound 3                one part of a long page
python3 $SKILL/scripts/pick.py calls water wind                  how to call these files of the kit
```

Each page once, when its step comes. Never whole folders, never the kit's source, never a guessed call. No shell, no eyes, little memory: `AGENTS.md`.

## 3. Walk one road

**Movie:** truth, idea, hook, clock, one world, sound, moving draft, **their yes**, full film, checks. Begin with `scripts/new_film.py my-film`.

**Game:** weakest machine, gray box, full model, light model, maps, far copies, colliders, file read back, report. Begin with `scripts/game_asset.py new my-asset`. For a game that exists: measure first, and **no change may make it slower**.

A place, a street, a tree serves both: built leaves and rays for a film, cards and kept light for a game.

## 4. Look, object, fix

```
python3 $SKILL/scripts/look.py scenes/open.py 1,45,90      draws them small, on one sheet; add "was" to see before and after
python3 $SKILL/scripts/look.py full.png at=.6,.4           a piece at true size, for surfaces and letters
```

Open that one sheet. Say what a photographer would object to, repair the worst, look again. Three rounds at least (`guides/craft/critic.md`). Show the person something early, then at every step.

## 5. Spend on the picture, not on the way there

- **Save on words, never on rounds.** The looks and the checks stay.
- One sheet a round, no full-size pictures one by one.
- Change lines; never write a file anew or print it back.
- What belongs together goes into one command, chatter into a file (`> run.log 2>&1`, then its last lines).
- Long work in the background. Come back when it should be done.
- The same error twice: read that part of the page, take another way.
- To the person two lines: what is there, what comes next.

## Laws

1. **Code nobody looked at is not finished.** Never describe a picture you did not open.
2. **Large shape first,** then form, surface, detail.
3. **Learn from many photographs, copy none.** Ten true things about the real one before you build.
4. **True size, one light with a reason, nothing perfectly even.** Every surface has a past.
5. **Movement before beauty.** Things have weight: they fall, hit, rock and settle.
6. **One idea with a change in it.** One silence before the biggest moment.
7. **Measure instead of guessing,** and say what you did not measure.
8. **Repair the kind of fault, not the place.** Then take one thing away.

## Working rules

- One Blender at a time on a small computer. Every value follows from the number of the picture.
- Nothing long before a yes, nothing over a minute without its bar and an honest hour (`scripts/film_bar.py`, for any long job). Never write over what was delivered.
- `notes.md` in the work folder: decided, open, next. At the end say what was not checked.

## Never

- Invented figures, reviews or customers. A rendered world passed off as proof.
- Anybody's voice, face or name without their yes. Other people's characters, marks, music, models or pictures.
- More than three large flashes a second.
- Installing, long renders or posting without asking.

Something behaves oddly? `python3 $SKILL/scripts/self_test.py` holds the kit against known answers.
