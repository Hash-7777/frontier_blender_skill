# Building the shape

The large shape decides whether something is believed. Color, light and detail never repair it.

## Before the first corner

1. **Collect three true things:** its size, how it is made (cast, turned, folded, sewn, grown), what has been done to it. How a thing was made tells you where its edges, seams and screws are.
2. **Its outline from three sides,** as numbers in meters. Fill it black: can one still say what it is?
3. **Large, middle, small.** Three sizes of form, about 60, 30 and 10 parts of a hundred of the surface. A thing with only large ones is a toy, one with only small ones is noise. Leave quiet areas for the eye.

## Which way

| The thing | Way | Kit |
|---|---|---|
| turned, cast round: cups, lamps, bottles, wheels | a profile spun round | `lathe` |
| bent: wires, handles, pipes, cables, branches | a line with a thickness | `tube` |
| flat with holes: signs, gears, letters, brackets | an outline with a depth | `outline`, `mark` |
| boxes that a press or a caster made | a block without a hard corner | `matter.form` |
| smooth skins: cars, boats, helmets, shoes | rings of points under one skin | `matter.skinned` |
| living: faces, hands, creatures, roots, rock | clay | `sculpt.Clay` |
| thousands of the same | one mesh whose points move | `go('name', before)` |

Write shapes as functions with a switch for detail: `parts(full=True)`. The film gets every screw, the game gets the outline, and both come out of the same numbers (`template/asset/build.py`).

## Edges

- Nothing real has a sharp edge. A knife has .02 mm, a phone 1 mm, a table 3, a stone step 10. The rounded edge is the line of light that makes a thing look made.
- One width for one kind of edge. Where two rounded edges meet, the wider one wins.
- Panels are cut with a gap of .3 to 3 mm, dark in its depth. Things that open need the gap to open.
- A screw sits in a hole, a bolt on a washer, a pipe in a clamp. Detail that is not held by anything is stuck on.

## A net that behaves

A film sees the surface; a game and a moving body also feel the net under it.

- **Four corners to a face** where it bends or is smoothed; three are fine where nothing moves.
- **Loops follow the movement:** round the eyes, round the mouth, three at an elbow, a knee and a knuckle, across the way it bends.
- Points where five or more edges meet stand on flat quiet places, never on a fold or an edge.
- Spacing even; longer faces only along a straight limb.
- No point in the middle of a neighbor's edge, no face inside the body, no two faces in one place, all of them looking outward. `game.check` counts all of it.
- Modifiers work from top to bottom: mirror, thickness, cut, rounded edge, smoothing. A rounded edge after a scale that was not applied is wider on one side.

## Clay

Sizes of a cell: a face near the lens 1 to 1.6 mm, a body 3 to 5. Work from large to small, never the other way: bones, muscles, skin over them, folds, pores. A pore belongs into the surface material, a fold into the clay. The block cuts off what leaves it: ask `room()`.

Turn the model over. From below and from behind a film finds what was forgotten.
