# Music that knows the scene

One track laid under a film knows nothing of it. Write every scene its own cue, from the seconds of the picture. `scripts/players.py` holds the players and a page to write on (`Score`); `python3 scripts/players.py all.wav` lets every one of them play once.

## Dread is not terror

| | Dread: it may come | Terror: it is here |
|---|---|---|
| Middle of the sound | dark, 600 to 1400 Hz | bright, 2300 to 2650 Hz |
| Blows a second | none or one, two at most | three and more |
| Notes | long, few, swelling and falling back for no reason | torn, high, everybody a little beside the others |
| Players | low strings, one bowl, a wire of a note | the whole swarm, heavy horns, skins |

Played the wrong way round it is comedy. `m.feel(a, b)` measures the middle, the roughness and the blows of any stretch: read it beside the scene list.

## The means

- **One small tune with one or two wrong notes.** Eight notes are enough. Give it to a piano out of tune, a music box that runs down, a string. In the scene where all is healed, put the wrong notes right on the word that heals. Nobody will name it and everybody will feel it.
- **One sign for the danger:** half a tone down, low (`m.sign`). Only when the thing is near, never for color. After three times it can say "it is here" in an empty, sunny room.
- **A pulse that limps.** Low plucks with uneven gaps, and it stops when the person stops. In a chase count seven quick notes as 3, 2, 2 (`m.run`): the foot never finds the ground.
- **It comes nearer and never arrives** (`m.rise`): louder, higher, harsher for seconds. End it in nothing, not in a blow.
- **Nothing at all before the blow,** .4 to .6 s, the echo of the room cut too (`m.nothing`). A blow out of silence needs half the loudness.
- **One hole in the middle of the storm,** half a second, just before the worst cry.
- **Beauty first, so that it can be taken away.** The warm chord sinks by half a tone while nothing in the picture has changed yet.
- **A child's counting, a warm home, a lullaby** frighten more than drums when one thing in them is wrong.
- **Afterwards almost nothing:** a floor so low that one notices it when it ends.

## Players, not tones

A tone from a formula is an organ. Every bow here has its own pitch, vibrato, stroke and instrument, and loudness changes the color: soft is dark, loud is bright. So let `dyn` move inside a note, `[(0, .1), (.6, .3), (1, .9)]`, and never play a long one flat.

## Under everything else

The music steps back for a person and for the creature alike. Write the cue round them: long and low under a voice, movement in the gaps, the blow a moment after the cry and not on it. Set loudness in dB: a floor -38, a held chord -30, the tune -27, a run -20, a blow -14.

## An end in peace

A frightening film does not need a last fright. If the person wants to be let go: the tune whole and right, birds and wind through to the last picture, one long breath out, eyes that close by themselves. Then take out everything that says *not yet*: the sign, the steps, the creature in the reflection, the red words, the title that threatens. One of them left in, and nobody believes the morning.

## Check

- A list with a line for every scene: what one should feel, `feel` of its seconds. Two neighbors with the same numbers are one scene.
- Leave the music out of one scene after the other. Where nothing is missing, it goes.
- Say plainly that you measured and did not hear it, and ask the person which second is wrong.
