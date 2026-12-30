# Sound

Half of what people call production value is heard. `scripts/sound_kit.py` holds the players: struck things, strings, choir, piano, bass, drums, rain, cloth, impacts, a room and a master. It holds no piece, on purpose. Write a new one for every film. For suspense, dread, a chase, relief: `guides/movie/music.md` and its players.

## Compose for this film

1. **Tempo from the picture.** Take the distance between the two moments that matter most and choose the tempo that puts both on a beat. 120 to the minute gives a beat every 15 pictures.
2. **A key and four chords** nobody used last time (`film_memory.py spent`). Minor is not deeper than major. Try a chord with its ninth or fourth before adding instruments.
3. **Three players at most** at any one time: something low, something in the middle that carries the pulse, one color on top.
4. **A phrase of three to five notes** that belongs to the brand. Asked at the first surprise, answered at the end, in another instrument in between.
5. **The shape**: almost nothing, a pulse, more, a breath of silence, the largest moment, less than you began with.

```python
s = Sound(end, seed=4)
s.pad(0, 6, ['A2', 'E3', 'B3'], .3)
for i in range(12): s.at(i * .5, s.struck(('E5', 'B4', 'F#5')[i % 3], 'glass'), .15, pan=.4 * (-1) ** i, room=.5)
s.at(hit, s.impact(), .8, room=.3); s.silence(hit - .5, hit)
s.speak(1.2, 'voice/raw/a1.wav')
s.save('sound/film.wav')
```

## A cause for every sound

- Read the moments from `timing.json`, the same file the scenes read. `physics.hits(height, bounce)` gives every strike and how hard it was.
- Make the knock from the thing struck: small and hard is high and short, large and wooden low and short, brass rings, cloth breathes.
- A crowd of pieces is a crowd of clicks (`grains`), louder where the picture moves more. One stock whoosh never sounds like it.
- Nothing sounds without something moving, and nothing large moves in silence unless the silence is the point.
- **Big water** goes and comes by its causes: `water_sound.py` (`guides/craft/water.md`).
- A place has a sound: rain, a hall, a room at night. Very low, all the way through, and it is what makes the cut to silence work.

## Under a voice

- The voice is the loudest thing for as long as somebody speaks. `speak` and `save` make the music step back and leave the voice its own band.
- Compose around it: long notes under words, movement in the gaps between them.
- Keep something of the music above 500 Hz: a bed of only low notes vanishes on a phone.

## Where a sound is

`scripts/sound_place.py`: `there(x, az, dist, place, hid)` puts a sound at an angle round the listener's head, at a distance, in a hall, a room, a workshop, a staircase or a field, in sight or behind a door. The angle and the distance are taken from the picture: where the thing is, where the head looks. `python3 scripts/sound_place.py` prints how clearly left differs from right in each place; a new place has to pass that too.

- Far ear later and duller. Behind duller still. Far away loses the air, behind a wall loses the edge.
- Room tone lies under everything. Taking it away for a moment is the loudest thing you can do.
- Set every sound by its loudest tenth of a second (`at_dB`), never by its peak: a breath -34, steps -30, a door -24, a voice -20, a scare -10.

## Bodies

- **Steps** are the steps of the picture (`Walk.STEPS`): heel, then ball, a little cloth, never the same one within five, 6 % quicker or slower each. Dull on carpet, hollow on planks. Running adds a third, slower sound: the weight. Walking about -24 dB, running -12.
- **Something large on bare feet:** a foot slowed to .6, a floor hit slowed to .5, then three to five nails, one after the other, now and then a joint. One of its feet always comes down harder.
- **Breath changes with the body.** Walking: hardly there. Running: two steps in, two out, about fifty a minute, the voice breaking through in half of them. Fear: gulped, held, a shivering way out. Relief: the longest sound of the film. One loop for all of it is the first thing people complain about, and it must never lie over the scene.
- **A fall** is six sounds: scuff, knees (-.32 s), hands (-.16), chest (0), the thing that was carried (+.06), dust. Then .36 s in which nothing comes, a torn breath, a cough. For half a second everything else goes dull.
- **A crack** is one break of a thousandth of a second, then 14 to 34 smaller ones within a tenth, and a short low pop.
- **Keys** are three sounds: finger on cap, bottom, and .07 to .1 s later the return. Without the return the ear hears a mouse. A letter always sounds like itself, three takes in turn, force differing by about a tenth; the first of a word firmer, quick ones lighter; the wide keys deeper, and they rattle. Under them the body of the desk: a thump on wood, hardly any on a knee.
- **Breath is a part, not a loop.** Written line by line: through the nose when calm or hiding, the mouth when working or afraid, and **nothing at all where something has been seen**. A held breath is the most frightened sound there is. 13 to 20 dB under everything else; only a fall is as loud as the world.
- **Nothing creaks by itself.** "Weird creaking" was a sound without a cause in the picture.

## Voices of things that never lived

Voices computed from tones failed three times: "a computer", "a motor bike". Real throats worked at once.

- **Why it was an engine:** low, even pulses that slide up and down. A scream is high (400 Hz to 2 kHz) and torn. Measure it: `engine(x)` in `sound_place.py` finds an even beat between 8 and 60 a second. Over .42 it goes back; good ones stay near .2. The same test finds planks and clicks that fall in an even row.
- **A voice is a pitch that moves.** One made of air and tearing alone measures loud, and people say "I hear no voice". Let something that sings lead every cry, let it lose hold only at its top. `sings(x)` in `sound_place.py` says how much of it is pitch: under .4 it is weather.
- **Heard early and often.** A creature that is silent for the first minute has no voice, whatever it does later. Once in every place, each time nearer, once through a wall. Music and room step back for it as they do for a person.
- **On a phone.** `python3 scripts/sound_place.py heard voice.wav rest.wav` holds the voice against everything else, only in what a phone can play. Under 3 dB it is hidden, 6 and more is clear.
- **One voice is a team:** a body for size, a middle that is wet and torn, a top that screams, air. They start and stop at different times, and nobody can name the source.
- **Speed is size:** half speed is a throat twice as long. Below a third one hears the machine.
- **Losing control has no beat.** Torn places of any length, some left out. A steady flutter is the motor again.
- **Tear** is uneven noise between 40 and 95 a second, never an even wobble. The voice breaks over by three to five half tones, about half way.
- **A hill, not a wall:** up in 35 thousandths, a dip before the break, a second top, a fall.
- Longer first, then bent. The other way round it is chopped to pieces.
- **A creature has moods, not a sound.** One small maker for each: a far call, sniffing, a croak, a purr, a warning, a huff on its own steps, a bark, roars (from the floor full of chest, on the wall torn, on the ceiling hissing), the attack, breath in the face, a held roar. Each source rests after it was heard.
- **No human throat in it,** not even far down in the mix. People hear it at once. Humans stay with the humans.
- **Rough means danger, pure means friendly.** Only uneven tearing frightens; an even beat, however fierce, is a motor.
- **Clicks belong to a breath drawn in,** in uneven little groups with gaps.
- **Its size and its pitch are two things.** Move the size of the throat apart from the pitch, or one hears the machine.
- **Look at a recording before you use it:** a row of even bars in its picture is an engine, whatever animal it was.
- **It sounds from where it is** in that second: angle and distance from its skeleton, the answer from the room.
- **When time stops, the sound stops too:** a sixth of a second of the roar standing in the air, fading over two.
- **A crowd** is twelve voices, each with its own size, place and start; behind a closed door the same crowd, low and dull.
- Use only recordings you may use, and keep where they come from in your private notes.

## The mix

- **Measure each layer alone.** In a chase the hunter lies above the runner's breath.
- Breath hides clicks. When teeth must be heard, the breath steps back.
- A question that matters gets its own space: 8 dB over the room between 400 and 3,500 Hz.
- **Who is heard?** Write every layer to its own track and take each step, key and breath against everything else at that moment: 8 to 15 dB over a quiet room, about 3 under in a chase.
- **What the moment is about stands 6 dB over all the rest,** between 300 and 5,000 Hz, where a phone plays. Usually the rest steps back (crowd down 4, music by half) instead of the one getting louder. A scream can be in the mix and still nobody hears *her*.
- **Say loudness in dB, never as a gain.** The same gain gave -18 and -4 dB on two tries of the same call.
- **Mute test:** leave a layer out. If nothing is lost, it goes.
- Never trust one measurement. "Everything is at -27 dB" was the measurement's fault.
- You can measure sound and not hear it. Send voices alone, on a short reel, before they go into the film.

## What sounds cheap

A plucky tune with fast arpeggios. A boom and a riser on every cut. A piano that plays the emotion the picture already has. Shimmer that wavers like sheet metal. Two chords for ninety seconds. The same tune as last time.

## Check what you cannot hear

Say plainly that you cannot hear, then measure:

- `save` prints loudness and true peak: -14 LUFS, at or under -1 dBTP. Encoding raises peaks, so measure the finished film again (`master_check.py`).
- Loudness of every second: the opening quieter than the peak, and one real hole before it.
- Voice against music in every **shot**, not on average.
- A picture of the frequencies (`ffmpeg -i film.wav -lavfi showspectrumpic=s=1200x500:scale=log spec.png`): kicks as posts at the bottom, chords as lines, no wall of noise above.
- The words, heard back by machine from the **finished mix** (`voice.py say` does it for single lines on a Mac).

Then ask the person to listen, and to name the second that is wrong, not the feeling.
