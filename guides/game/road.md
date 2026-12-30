# From a word to an asset a game can use

A film pays for a picture once. A game pays for it sixty times a second, on somebody else's machine. So the full model is only the beginning, and the asset is finished when its **numbers** are.

```
python3 $SKILL/scripts/game_asset.py new lantern        a folder that already works
cd lantern && python3 $SKILL/scripts/game_asset.py look       the full model, in seconds
python3 $SKILL/scripts/game_asset.py make quick               are the numbers right?
python3 $SKILL/scripts/game_asset.py make                     everything, with a report and a picture that proves it
python3 $SKILL/scripts/game_asset.py check thing.glb prop     any finished file, whoever made it
```

| | Step | Done when |
|---|---|---|
| 1 | **Ask four things:** which machine is the weakest, how near the player comes, how many stand there at once, which way is up in the engine. No answer: a mid-range computer, arm's length, ten, `y-up` | written into `asset.json` |
| 2 | **The place it lives in,** as gray boxes at true size. An asset is judged where it stands | the box has the right size next to a person of 1.8 m |
| 3 | **The full model,** as rich as a film's: `high()` in `build.py`. `guides/craft/shapes.md`, `guides/craft/surfaces.md`, and `guides/craft/critic.md` on every still | `look` holds up |
| 4 | **The light model** from the same numbers: `low()`. It keeps the outline and nothing else | triangles are in the budget, `budgets.md` |
| 5 | **The net,** then color, normal and shade, shine, metal are baked onto it | `textures.md` |
| 6 | **Far copies,** each with the distance from which nobody can tell | `lods.md` |
| 7 | **What it is bumped by, what it weighs** | `physics.md` |
| 8 | **The file, read back** and compared | `export.md`; the report says *the same* |
| 9 | **Beside the full one:** `out/sheet.png` | a stranger needs a moment to say which is which |

The example that `new` copies went this way: 56,156 triangles in the full model, 1,866 in the game, one texture of 1024 dots, three far copies, three colliders, two files, 50 seconds on a small laptop.

## What decides whether it looks good in a game

1. **The outline.** Triangles belong where the shape stands against the background. A flat side with a thousand of them is waste, a round rim with eight corners is ugly.
2. **The same fineness of texture everywhere** in a scene. One sharp thing among soft ones looks like a mistake.
3. **Roughness that changes.** In moving light, shine tells the material, not color.
4. **Shade baked into hollows.** It holds the parts together.
5. **Movement:** something small that moves by itself.

A person who only wants "a sword for my game" gets a sword, its report and two lines on how to bring it in. Not a questionnaire.
