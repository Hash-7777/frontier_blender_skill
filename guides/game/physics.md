# What it is bumped by, and how it falls

Never the picture itself. The game's physics gets its own, simpler shape: `colliders(o, kind, n)`.

## Cheapest first

| Shape | For |
|---|---|
| ball | round things, pick-ups, anything small that flies |
| box | crates, walls, doors, furniture |
| capsule | people, animals, anything that walks: it glides over edges |
| hull (up to 32 points) | rocks, tools, anything without a hollow |
| a few hulls (`'pieces'`) | chairs, tables, lanterns, arches: `colliders` cuts where a cut saves the most empty space |
| the mesh itself | only for what never moves: ground, buildings |

- **A moving thing never gets a mesh for a collider.** It has no inside: whatever gets into it does not know the way out. And it is slow.
- **A true cylinder** rolls and stands badly in most engines. A capsule or a hull with twelve sides is steadier.
- Colliders a little smaller than the picture for things one squeezes past, a little larger for things one picks up.
- Stairs get a slope. Feet are placed by the animation, the body slides up.

## Weight

`body(colliders, 'steel', fill=.06)` works it out from the volume: kilograms, balance point, how it resists turning, grip and bounce. **fill** is how much is really material: a tin lantern .06, a bucket .04, a full crate .5, a stone 1. A lantern that weighs 30 kg because it was taken as solid steel is the classic mistake.

- **Tips at** says how far it can lean before it falls. Under 8 degrees it will not stand in a room where people run. Lower its balance point before you make its foot wider.
- **Ten to one.** Something heavy resting on something light, or hanging from a thin chain, trembles. Keep neighbors within ten times each other's weight, or lie about the light one.
- Between two things, grip works like the square root of both multiplied, bounce usually like the larger of the two. One rubber ball is enough to make a marble floor bounce it.
- Things from 10 cm to 10 m behave. A coin is a larger coin for the physics. A ship is moved by hand.
- Let things rest: engines put a quiet heap to sleep, and a heap that never quite rests costs for ever. More damping, wider feet, fewer pieces in it.

## Too fast

Physics goes in steps, usually sixty a second. A bullet at 300 m/s moves 5 m in one: it is before the wall, then behind it. `swept_above` in the report is the speed above which this thing can jump through something as thin as itself. Over it, switch on the swept (continuous) test for this one thing, not for all, or make walls thicker than they look.

## Stumbling on nothing

A ball that rolls over a floor of tiles jumps at some seams though everything is level. It meets the hidden edge between two shapes. `trips(floors)` finds the two causes: a corner in the middle of another tile's edge, and a step of a few millimeters. Cut tiles so that corners meet corners, and join the colliders of one floor into one body.

## Joints

- A spring is easier told by two numbers than by its stiffness: how often it swings in a second, and how quickly it calms down (0 never, 1 without swinging over). Doors 1 to 2 and .7; a car on its wheels 1.5 to 2 and .3 to .5; a weapon in the hand 6 and 1. Never more than half the steps of the physics.
- Give every hinge its true limits, and a little friction.
- Ropes: few heavy links beat many light ones.
- Rag dolls: capsules for limbs, weights as in a body (trunk half of it), limits smaller than a person's.

## Far from the middle

Numbers get coarse far from the origin: at 5 km a hand begins to tremble. Large worlds move the origin with the player.

## In a film

The same rules, and one more way: `blender/physics.py` solves falls, swings and throws as functions of time, so that the sound knows every hit and no run is ever different from the last.
