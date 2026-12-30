# A creature people believe

## Look first

Ten minutes with photographs of the real thing did more than three rounds of guessing: dried faces, worn teeth, deep-sea jaws, a dead centipede. Write down ten things that are true about it, then build those. Imagination alone makes a toy.

Then build in this order, and show the person at every line: outline from three sides, gray clay under one hard lamp, face, skin, movement in an empty room, only then the scene.

## The way with clay

`blender/sculpt.py`: a block of small cells that holds the distance to the skin.

1. **Bones** as rods and eggs with real measurements, melted together (`rod`, `egg`, `path`).
2. **Skin that spans them** (`span(.010)`): every hollow narrower than a ball of 10 mm is bridged, then it all sinks by 1.9 mm. That is what dried skin does. Round eyes, nose and mouth use a smaller ball, 2.6 mm.
3. **Wrinkles, veins, scars** pressed into the block before it becomes a mesh (`press`). Pressed in later as a bump, they end at the outline.
4. **The mesh** carries where every point was at rest and how deep it lies in a fold: the skin's color reads both.

It builds in seconds, which is why it can be changed twenty times in a day. A game takes this one as the full model and works out the light one (`guides/game/road.md`).

## Its parts

| Part | What is true |
|---|---|
| Teeth | flat in front, wide at the edge, narrow at the neck, touching each other; brown long roots; one broken, one missing; each its own color |
| Long teeth | lengths that differ by more than double, none parallel |
| Gums, lips | thin, dark, gone back. Any fat shiny roll is lipstick |
| Eyes | deep in the skull, the lid over the top of the iris; iris made of threads, a soft dark rim, veins, a wet line. Two are worse than ten, ten worse than a hundred |
| Horns | each its own way: kinks, bulges where it was hurt, splits along the grain, a tip lost, skin torn up where they come out |
| Spine | rigid plates that slide over each other, carved one by one. One bending skin is a worm |
| Limbs | spindles of muscle with tendons, shrunk to 70%, veins on the finished surface |
| Hands | nails darker than you think, dirt under and beside them |
| Cheeks | cords from the cheekbone to the jaw, unequal, some torn. The mouth is what is left open between them, never a hole cut into a ball |
| What comes out of a mouth | few needles of very unequal length from the dark behind the teeth. A beak or a comb is funny |
| Wrinkles | dark in the fold, rubbed pale on the ridge |
| Neck | slim, one skin into the first plate. A ball where two volumes meet is the first thing an eye finds |
| Saliva | seven unequal threads, never thirteen even ones: sag, thin middle, bead, part |
| Slime | clear, a little cloud, a little yellow, old blood. Green is a toy |

## Moving it

- **A path and a train.** One smooth line over floor, wall and ceiling; every segment follows it at its own distance. Measure along the middle of the body, not along the wall.
- **Hands are planted.** A foot is on the ground six tenths of the time and does not move until its next step; neighbors are half a step apart. Find the place with a ray into the real room.
- **Fingers find the surface:** each bends until its nail goes 2 mm in.
- **A run is a whole number of steps,** so that all hands are down when it stops.
- **Elbows:** two bones and a pole that turns with the arm. Limit the twist of the wrist to 90 degrees.
- **Round every corner** by about a quarter of a meter, and take half a second to a second and a half to change from wall to ceiling.
- **Check it in numbers:** no joint turns more than its limit in one picture; never outside the room by more than a hand; never into the lens.
- **Kinks in the path are kinks in the back.** Print every 5 cm how much the path turns. Mend the path, never the pose.
- **A light copy** with a tenth of the points and the same bones is three times faster for every rough.

## Standing up to strike

One smooth glide up with both arms raised reads as cheering. What worked:

1. **Coil:** down first, the back comes up.
2. **Burst:** the base of the back before the head; the eyes stay on their victim all the time.
3. **Weight:** a hand hits a wall and holds, the other pulls. What it hits answers: the door shakes, the wall thuds, the hit runs back through the spine.
4. **Bow:** it bends back.
5. **Strike,** and time stops in the middle of it, never in a finished pose.

- **Every joint is a spring** that chases the next pose, each a little later than the one below it: `alive.chase(poses)`. Swinging on and following through come by themselves.
- **Never both arms the same.** One claw up, the other hand on the wall.
- **A hand that has hit does not slide.**
- **Judge it as lines first:** the skeleton drawn from the victim's eyes and from the side takes three seconds and shows hands out of reach, horns in the ceiling, limbs in walls.
- **An open claw:** the wrist well inside the picture, fingers forward and a little up, bent 4 to 22 degrees, spread wide. Fingers straight at the lens are a lump.

**A mouth that screams:** the jaw turns down **and back** round its hinge before the ear, 27 to 30 degrees; lips stay thin, the upper teeth show, cheeks fall in, both lids stand off a small pupil. An even round hole with a thick rim is a doll.

**A scream one can see:** jaw 20 degrees wider in .2 s, the head shaking 7 degrees five times a second, one weak lamp from below for that moment. Too strong, and the sockets fill with light and the face turns friendly.

## Its light

One warm hard key from high and beside, a cold rim, almost no fill: texture lives where light grazes. Give it its own lamp (`lamps.own_lamp`): it stays equally bright near the lens and far away, where a fixed lamp makes a pale thing of it. **Pale skin is almost never the skin:** before its color is changed, list every lamp that reaches it and how far away each is. One from the direction of the lens makes chalk. Keep every other fill lamp away from it (`lamps.leave_out`). Lamps for the eyes must not light the haze: `volume_factor` 0.

## Its voice

Real throats, never computed tones: see `sound.md`, "Voices of things that never lived".

## Found out the hard way

| Seen | Reason | Fix |
|---|---|---|
| a toy | many round shiny things, evenly spread, glued on | fewer, deeper, unequal, behind the surface |
| plastic teeth | capsules with gaps | flat, touching, with roots |
| an ant | short round body, all legs from one place | a long row of plates, legs from different plates |
| lumps | fat rolls | rigid plates, bare ribs, dry sinew |
| bark instead of skin | folds with too much contrast in one even field | fewer, deeper, broken by a second noise |
| a cut-off arm | it left the block of cells | `c.room()` names the side |
| legs flip at corners | the elbow's hinge is fixed to the body | let it turn with the arm |
| pale when it comes near | the lamp keeps its strength | weaker as it comes |
| pink and plastic under a ceiling | the lamp for the ceiling reaches its skin | take the skin out of that lamp (`lamps.leave_out`), one warm key of its own |
| eyes glitter like noise | a relief in meters, made for a bigger eye | a fiftieth of it for an eye of 13 mm |
| lags behind the film | still pictures were moved | a real body on a real path |
| a scream nobody sees | the jaw is in shadow | wider jaw, one weak lamp from below for that second |

**Keep the history.** Save every approved state. Four portraits with the same lens and light are the best proof of the work, and a second film for nothing.
- **It stands up in the dark.** A thin body that rises in full light is a stick man. Let the lamp die as it rises: an outline against a lit wall behind it, a wet edge, two pale eyes. The lamp comes back a quarter of a second before it strikes.
