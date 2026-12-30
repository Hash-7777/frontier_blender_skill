# Things that move by themselves

## Bones

- **The root on the ground,** between the feet, looking the way it walks. Hips, spine (3), neck, head; shoulder, upper arm, forearm, hand; thigh, shin, foot, toes. Left and right with the same names and `.L` `.R`.
- **Only what must bend.** A person in a crowd 25 to 30 bones, the hero 60 to 90, on a phone under 50. Twist bones in forearm and thigh are worth more than a tenth finger bone.
- Joints stand in the true middle of the limb; knees and elbows are bent by two degrees the right way, so that they know where to go.
- Controls and helpers stay in Blender. Only bones that move points are exported (`deform` on).
- Machines need no weights: every part hangs from one bone.

## Weights

Four bones to a point, sum of one, nothing under a hundredth: `weights(o)` sees to it and names the points nobody holds. Then **bend it to its limits and look**: elbow 140 degrees, knee 150, arm straight up, head to the side. A joint that collapses needs three loops, not other weights. For a film add a shape that corrects it; for a game a twist bone.

## Clips

- One movement, one clip, one name: `walk` `run` `idle` `hit_left`. Thirty pictures a second.
- **On the spot,** and the game moves the body. `ground_speed(rig, clip, feet)` measures how fast it must go so that no foot slides, and how much the feet still do. Write that number beside the clip.
- **A cycle closes in place, turn and speed.** `loop_gap(rig, clip)`: under 1 mm, half a degree and 15 percent. The last picture is the one *before* the first, not a copy of it.
- **Weight:** hips lowest just after a foot lands, highest when it passes the other. Arms follow hips a little late.
- **An attack** gathers (a third), strikes (two or three pictures), rests (half). The player reads the first part. Strike on picture 5, not 15: hands are impatient.
- **Standing still is a movement:** breath, a change of weight every few seconds. Two or three to choose from.
- Things that swing (tails, straps, hair) belong to the game's springs, not into the clip.
- Bake before exporting: one value a picture, then the exporter thins them out.

## Wind

`wind(o)` writes into the vertex colors: red how far a point bends, green each leaf's own moment, blue the flutter at its rim. `breeze.Wind(...).shader()` prints the shader that reads it, for a whole forest, without a bone. How wind behaves: `guides/craft/wind.md`.
