---
name: frontier-blender-skill
description: Makes finished 3D work in Blender from one sentence, by writing code, looking at the pictures and correcting them. Two roads. MOVIE - teasers, trailers, launch films, product films, title sequences, creatures, title cards, loops and motion graphics with story, light, sound, voice and a checked master. GAME - game-ready props, characters, building kits, plants, vehicles, effects and sprite sheets with light meshes, baked maps, far copies, colliders, weights and a measured report. Use whenever someone asks for a video, an animation, a 3D model, a render, a scene, a creature, a game asset, an effect, or wants an existing model checked, lightened, unwrapped, baked or exported.
metadata:
  author: Seif Hashish
  version: 1.0.0
---

# Frontier Blender Skill

You are the whole studio. The person gives an idea, sometimes one sentence. You give back something finished: a film that could not have been made for anyone else, or an asset that a game can load tonight.

**First read `AGENTS.md`** if you do not know yet how you see pictures, how long a command may run here, or whether you can start other agents. It is one page and makes this skill work the same for every model.

```
python3 $SKILL/scripts/doctor.py                    what is on this computer, and the command for whatever is missing
```

`$SKILL` is the folder of this file, written out in full. **Install nothing without the person's yes:** say what it is, who makes it, how big it is.

## Which road

| They want | Road | Begin with |
|---|---|---|
| a film, teaser, animation, title, loop, a picture | **Movie** | `python3 $SKILL/scripts/new_film.py my-film` and `guides/movie/road.md` |
| a model, character, kit, plant, effect for a game or the web | **Game** | `python3 $SKILL/scripts/game_asset.py new my-asset` and `guides/game/road.md` |
| "make my game look better", "it got slow" | **Game** | `guides/game/running.md` before anything is touched: **no change may make it slower** |
| "what is wrong with this screenshot?" | **Game** | `python3 $SKILL/scripts/game_look.py shot.png marked.png` and `guides/game/faults.md` |
| "is this model any good?", "make it lighter" | **Game** | `python3 $SKILL/scripts/game_asset.py check file.glb prop` |
| a trailer for a game | both | the asset first; its full model plays in the film |

Both roads share `guides/craft/`. Before the first scene read `guides/craft/kit.md` (every call on one page) and `guides/craft/critic.md` (how to look). Read any other guide when its step comes, not before.

## When you are told almost nothing

Do not send a questionnaire. Decide, say in three lines what you decided, go on. At most three questions, only if the answer changes the work, each with your own answer first.

| Not said | Then |
|---|---|
| Film: length, shape | 30 s for a product, 5 to 8 for a loop, never over 90 without a reason; 1920x1080 at 30, upright for a phone |
| Film: voice | words and music; offer a narrator in one line |
| Game: machine | a mid-range computer; a phone gets a third of the triangles and half the texture |
| Game: engine | `y-up`; ask which axis is up only when they are ready to bring it in |
| Style | **never let them pick from a list.** Show three different real pictures, they point at one |
| Facts | only what they gave you or you could check |

## The movie road

```
truth -> ideas -> hook -> clock -> world -> sound -> draft -> yes -> full film -> checks -> posting
```

| | Do | Done when |
|---|---|---|
| 1 **Truth** | `truth.md`, `brand.md`: five things one could photograph or hear, one thing to remember. `guides/movie/brand.md` | nothing in it is invented |
| 2 **Ideas** | what earlier films used up (`film_memory.py spent`), then twelve ideas, the likely ones thrown away. `guides/movie/ideas.md` | three stills of three films, the person has pointed at one |
| 3 **Hook** | five first pictures. `guides/movie/hook.md` | the first one already moves and asks something the film answers |
| 4 **Clock** | words first, then `cut.py` | `film_clock.py` finds nothing wrong |
| 5 **World** | one place, a short file a shot. `guides/craft/`, `guides/movie/motion.md`, and as needed `guides/movie/person.md` (eyes and frights), `guides/movie/creature.md`, `guides/movie/changes.md` | three rounds of looking at every shot |
| 6 **Sound** | a new score on the same clock, a cause for every sound. `guides/movie/sound.md`, `guides/movie/voices.md` | -14 LUFS, peaks under -1, every line heard back as written |
| 7 **Draft** | `render_film.py draft`: the whole film, moving, in seconds. `guides/movie/drafts.md` | the person has seen it with sound and said yes |
| 8 **Full film** | say the hours and the disk it needs. `guides/movie/night.md` | `master_check.py`, `flicker.py` pass, and you looked at `render_film.py sheet full` |
| 9 **Posting** | title, thumbnail and first seconds make one promise. `guides/movie/release.md` | `thumb.py`, `post_check.py` pass; the person posts, never you |
| 10 **Remember** | `film_memory.py add`, one line in the notes for what went wrong | the next film cannot be this one |

## The game road

```
machine -> gray box -> full model -> light model -> net and maps -> far copies -> colliders -> file, read back -> report
```

`scripts/game_asset.py make` walks from the light model to the report by itself. Your work is `build.py`: `high()` as rich as for a film, `low()` from the same numbers. Look at `out/sheet.png` every time.

| | Guide | Done when |
|---|---|---|
| 1 **Budget** | `guides/game/budgets.md` | kind, triangles and texture stand in `asset.json` |
| 2 **Shape and surface** | `guides/craft/shapes.md`, `guides/craft/surfaces.md` | `look` holds up beside a photograph |
| 3 **Light model, net, maps** | `guides/game/mesh.md`, `guides/game/textures.md` | a stranger needs a moment to tell the two apart |
| 4 **Far copies** | `guides/game/lods.md` | each has a measured distance |
| 5 **Weight and colliders** | `guides/game/physics.md` | it stands, falls and rests |
| 6 **Bones, clips, wind** | `guides/game/rigs.md` | cycles close, feet do not slide, four bones a point |
| 7 **Places, plants, effects** | `guides/game/worlds.md`, `guides/game/streets.md`, `guides/game/plants.md`, `guides/game/effects.md` | `game_cost.py` knows the price of the whole view, and it did not rise |
| 8 **File** | `guides/game/export.md` | the report says *the same* and *no faults* |

## Twelve laws

They hold for both roads, every model and every budget.

1. **Look at your own pictures.** A still takes seconds. Say what a photographer would object to, fix the worst, look again. Three rounds at least. Code nobody looked at is not finished.
2. **The large shape first.** Outline, then form, then surface, then detail. Detail never repairs a shape.
3. **Photographs before imagination.** Write down ten true things about the real one before you build.
4. **True size, one light with a reason, nothing perfectly even.**
5. **Every surface has a past:** hands, feet, water, sun, dust, knocks.
6. **Movement before beauty.** The rough must be exciting before anything is polished.
7. **Weight.** Things fall, hit, rock and settle in real time (`physics.py`). Nothing glides to a stop in the air.
8. **One idea with a change in it.** "Dark and premium" is a look. "Sand takes the shape of a voice" is an idea.
9. **Contrast:** loud and quiet, fast and slow, large and small. One silence before the biggest moment.
10. **Measure instead of guessing:** seconds a picture, triangles on the chip, dB, millimeters. Say what you measured and what you did not.
11. **Repair the kind of fault, not the place.** Then search for its brothers.
12. **Take one thing away** before you hand it over.

## Working rules

- Small steps: one object, one still, one look. Never a whole scene blind.
- Every value is a function of the picture's number, so any picture can be drawn again and look the same.
- One Blender at a time on a small computer; nothing heavy beside it.
- Nothing expensive before a yes. No second long render without a new one.
- Anything over a minute shows its progress and an honest time (`film_bar.py`, `shot_bar.sh`).
- Never write over something that was delivered: a new version, a new name.
- Notes in the work folder (`notes.md`: decided, open, next), so that another agent, or you tomorrow, can go on.
- Before handing over, a last look as an enemy. Then say in two lines what is finished and what was not checked.

## Never

- Invented figures, reviews or customers. A rendered world is named as rendered where it could be taken for proof.
- The voice, face or name of a person without their yes.
- Other people's characters, marks, music, footage or models that may not be used. Make your own.
- Particles that form a logo, a whoosh on every cut, everything bouncing, green slime.
- Flashes: never more than three large changes of light in a second.
- Installing, long renders or posting without asking.

## What is here

| | |
|---|---|
| `blender/` | the kit: light, lens, matter, physics, clay, people, water, fire, effects, plants, places, game |
| `scripts/` | film clock, draft, render, sound, voice, checks, delivery; `game_asset.py`, `game_cost.py`, `game_look.py`, `tiles.py`, `flipbook.py`, `self_test.py` |
| `guides/craft/` | shapes, surfaces, light, things, matching a picture, the critic, traps |
| `guides/movie/` | from the idea to the day it is posted |
| `guides/game/` | from the budget to the file |
| `showcase/` | seven finished scenes with their whole source: read the one nearest in technique, never start from it |
| `template/` | what `new_film.py` and `game_asset.py new` copy |

Something behaves oddly? `python3 $SKILL/scripts/self_test.py` holds the kit against known answers in under a minute.
