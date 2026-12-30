# Voices

Three ways to a narrator: the person's own voice, a voice somebody agreed to, a voice an engine made up. `scripts/voice.py` works with any voice engine on the computer, keeps whose voice it is, times every word and hears each line back.

```
python3 scripts/voice.py read                     a passage to read once, the way the film should sound
python3 scripts/voice.py record me                in the person's own terminal window, or take any recording they have
python3 scripts/voice.py add me voices/me/take.wav --own
python3 scripts/voice.py say voice/voice.json landscape voice/raw
```

`"command"` in `voice.json` is the program that turns words into a sound file, with `{text}`, `{out}`, `{ref}`, `{ref_text}` and `{seed}` where they belong. Ask what is installed before you offer to install: name it, who makes it, how big it is. **Never run a voice engine beside a render,** and never without the person's yes on a small computer. Without an engine a film can still speak: the person records the lines (`take: 1` a line, then `voice.py` times them), or it has words and music only.

## Which voice

Describe a person, not a style: age, temper, what they think of the thing they talk about. *A woman of about forty, low and warm, amused, unhurried* is a person. *Professional female voice* is not. Make three, let the person hear the same two lines from each, and say plainly that you cannot hear.

**Only the person's own voice, or one whose owner said yes in their own words to this use.** `voice.py` refuses a voice without that record. Never a public figure, a colleague "who won't mind", or a voice cut from a video. The texts say when a narration is synthetic.

## Writing for a voice

- Sentences one can say in a breath. Read them aloud yourself, count: about 2.6 words a second for calm, 3.2 for lively.
- Every line has one word that carries it. Put it last.
- Uneven: a long one, a short one, a question. Three sentences of one length sound like a machine whoever reads them.
- Commas where a person would breathe. Figures and units in words. Names the way they are said (`"say_as"`).
- Leave holes: a third of the film without words.

- Contractions, words one would say to a friend. If you would not say it, rewrite it.
- **One thought is read in one breath,** two sentences that belong together as well, and cut at the pause.
- A comma is a breath, a full stop is a landing, a question lifts.
- A figure that will still grow is said round ("more than twelve hundred") and shown exactly.
- Short words that sound like others come out as others. Change the word, not the seed.
- Ask which English, American or British, before the first line, and keep words, spelling and figures in it.

## Recording a person

Ten to twenty-five seconds, once: never the whole script. A soft room with a coat or a curtain near, a hand's width from the microphone, standing, in the mood the film should have, because a copy takes mood, pace and room along. Noise and echo hurt most: record again rather than repair. The recording stays on their computer and is never committed.

## Checking a read

- A stall, a hum, a swallowed last word: another `seed`.
- Every sentence falls the same way: turn one into a question or join two.
- **One line sounds like a robot and every setting is the same:** it was read alone. Read it often (`"end@11"`, `"end@12"`) and let `scripts/voice_tone.py` choose the one nearest to the film, or read it in one breath with its neighbor and cut at the pause.
- A new reading has new moments: run `cut.py` again so that the pictures follow.
- A product's name is often heard as something close. Judge that one by ear.

## A whisper, a crowd

**Whisper:** take a spoken line, keep the shape of the mouth, throw the voice away, blow noise through it, put a larger throat under it and its own echo *before* it. Then it is close to the ear and nobody's.

**One voice from many mouths:** the same line from several speakers, stretched to the same length to the millisecond, different only in height and place. Different lengths blur into mud.
