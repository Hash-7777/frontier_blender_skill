#!/usr/bin/env python3
# Made by Seif Hashish.
"""A narrator for a film, with any voice engine that is on this computer, and a record of whose voice it is.

  python3 scripts/voice.py read                               a passage to read aloud, about twenty seconds
  python3 scripts/voice.py record me                          records it (in the person's own terminal window)
  python3 scripts/voice.py add me voices/me/take.wav --own    their own voice
  python3 scripts/voice.py add sara clip.wav --person "Sara N." --yes "Yes, use my voice for the launch film" --for "the launch film"
  python3 scripts/voice.py add host clip.wav --made "about forty, low and warm, amused"      a voice an engine made up
  python3 scripts/voice.py list
  python3 scripts/voice.py say voice/voice.json landscape voice/raw          speaks every line, times every word

voice.json:
  {"command": ["my-engine", "--text", "{text}", "--out", "{out}", "--voice", "{ref}", "--seed", "{seed}"],
   "ref": "me", "use": "the launch film", "seed": 7, "takes": 3, "pace": 0.27,
   "say_as": {"Qi": "chee"}, "landscape": {"a1": "The first line."}}

"command" is any program that writes the words into a sound file. {text} what to say, {out} the file to write, {ref} the clip of
the voice, {ref_text} the words in that clip, {seed} another number, another reading. Leave out what the engine does not know.
"takes" readings are made of a line until one has a calm, natural length. Every word gets the moment at which it is really said:
measured from the sound, and on a computer that can listen (scripts/hear.swift) taken from what was heard, so a line that came out
wrong is named. Writes <line>.wav (48 kHz, one channel), <line>.words.json and lengths.json, which scripts/film_clock.py reads.

No voice is used without its record: own, agreed (who, their words, for which use) or made. Never a public figure's voice.
Folders of voices never leave the computer. One line that sounds flat: read it often as "end@11", "end@12" and let
scripts/voice_tone.py choose."""
import datetime, difflib, json, os, re, subprocess, sys, tempfile, wave
import numpy as np
SR, HERE, BANK = 48000, os.path.dirname(os.path.abspath(__file__)), os.environ.get('VOICE_BANK', 'voices')
PASSAGE = ("Okay, so here's what happened. I had one small idea, and I went to make coffee. When I came back, it wasn't small anymore. There was a whole world standing "
           "there, with light in its windows, and it was mine. Was I surprised? Honestly, I laughed. Then I pulled my chair closer, and watched it all again, from the very beginning.")


def load(path): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, '<f4').astype(float)
def store(path, x):
    with wave.open(path, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
def loud(x, hop): k = len(x) // hop; return np.sqrt(np.mean(x[:k * hop].reshape(k, hop) ** 2, 1) + 1e-12)
def trim(x): e = loud(x, 240); on = np.where(e > e.max() * .03)[0]; return x if not len(on) else x[max(0, on[0] * 240 - 960):on[-1] * 240 + 2640]


def hear(path):
    """The words in a clip and when each is said, from the computer's own listening; None where it cannot."""
    exe = os.path.join(HERE, 'hear')
    if sys.platform != 'darwin': return None
    if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime(exe + '.swift'):
        if subprocess.run(['swiftc', '-O', '-o', exe, exe + '.swift'], capture_output=True).returncode: return None
    r = subprocess.run([exe, path], capture_output=True, text=True); return json.loads(r.stdout) if r.returncode == 0 else None


def judge(x):
    """What would spoil a copy of this voice."""
    e = loud(x, 960); T = len(x) / SR; snr = 20 * np.log10(np.percentile(e, 80) / max(np.percentile(e, 4), 1e-6)); S = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR); air = 10 * np.log10(S[(f > 5000) & (f < 9000)].sum() / S[(f > 200) & (f < 4000)].sum() + 1e-12)
    return [m for bad, m in ((not 6 <= T <= 32, f'{T:.0f} s long: 10 to 25 is best'), (snr < 28, f'the room is only {snr:.0f} dB under the voice: a quieter room, a closer microphone'), ((np.abs(x) > .995 * np.abs(x).max()).mean() > 2e-4, 'it clips: turn the input down'), (air < -28, 'it sounds muffled')) if bad]


def allowed(name, use):
    p = os.path.join(BANK, name, 'voice.json')
    if not os.path.exists(p): sys.exit(f'{name}: no record of whose voice this is. Add it first: scripts/voice.py add')
    v = json.load(open(p, encoding='utf-8'))
    if v['kind'] == 'agreed' and v['for'].strip().lower() != (use or '').strip().lower(): sys.exit(f'{name}: agreed for "{v["for"]}", not for "{use}". Ask {v["person"]} again.')
    return os.path.abspath(os.path.join(BANK, name, 'clip.wav')), v.get('text', '')


def syllables(w):
    s = re.sub(r'[^a-z]', '', w.lower()); n = len(re.findall(r'[aeiouy]+', s)) - (s.endswith('e') and not s.endswith('le') and len(s) > 2) if s else 0
    return max(1, n) + len(re.sub(r'\D', '', w))


def time_words(x, words):
    """Words by their syllables, pulled to the nearest quiet moment."""
    e = np.convolve(loud(x, 240), np.ones(5) / 5, 'same'); dips = [k / 200 for k in range(2, len(e) - 2) if e[k] <= e[k - 1] and e[k] <= e[k + 1] and e[k] < e.max() * .25]; T = len(x) / SR; wt = [.5 + syllables(w) + .8 * (w[-1:] in ',;:.?!') for w in words]; t, B = 0.0, [0.0]
    for w in wt[:-1]: t += T * w / sum(wt); near = [d for d in dips if abs(d - t) < .14 and B[-1] + .08 < d < T - .08]; B.append(min(near, key=lambda d: abs(d - t)) if near else max(t, B[-1] + .04))
    B.append(T); return [[w, round(a, 3), round(b, 3)] for w, a, b in zip(words, B, B[1:])]


def say(path, layout, out):
    spec = json.load(open(path, encoding='utf-8')); cmd = spec.get('command') or sys.exit('voice.json names no "command": which program speaks? See guides/movie/voices.md'); os.makedirs(out, exist_ok=True)
    clip, clip_text = allowed(spec['ref'], spec.get('use')) if spec.get('ref') else ('', ''); only = set(os.environ.get('ONLY', '').split(',')) - {''}; lengths = {}; can = True
    for key, text in spec[layout].items():
        f = os.path.join(out, key + '.wav')
        if not only or key in only:
            said = text
            for w, s in sorted(spec.get('say_as', {}).items(), key=lambda q: -len(q[0])): said = re.sub(r'(?<!\w)' + re.escape(w) + r'(?!\w)', s, said)
            shown = re.sub(r'\s*\[[A-Za-z-]+\]\s*', ' ', text).split(); want = spec.get('pace', .27) * sum(map(syllables, shown)) + .2; best = None; first = int(key.split('@')[1]) if '@' in key else spec.get('seed', 7)
            for take in range(1 if '@' in key else spec.get('takes', 3)):
                with tempfile.TemporaryDirectory() as d:
                    t = os.path.join(d, 'x.wav'); r = subprocess.run([c.format(text=said, out=t, ref=clip, ref_text=clip_text, seed=first + 101 * take) for c in cmd], capture_output=True, text=True)
                    if r.returncode or not os.path.exists(t): sys.exit(f'{key}: the voice program failed\n{(r.stderr or r.stdout)[-600:]}')
                    y = trim(load(t))
                off = abs(len(y) / SR - want) / want
                if best is None or off < best[0]: best = off, y
                if off < .18: break
            y = best[1] / max(1e-6, np.abs(best[1]).max()) * .89; store(f, y); W = time_words(y, shown); h = hear(f) if can else None; note = ''
            if h:
                n = lambda w: re.sub(r'[^a-z0-9]', '', w.lower()); a, b = [n(w[0]) for w in W], [n(w[0]) for w in h['words']]
                for i, j, k in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
                    for q in range(k): W[i + q][1:] = h['words'][j + q][1:]
                for i in range(1, len(W)): W[i][1] = max(W[i][1], W[i - 1][1]); W[i][2] = max(W[i][1], W[i][2])
                note = '  said as written' if difflib.SequenceMatcher(None, ''.join(a), ''.join(b), autojunk=False).ratio() > .93 else f'  CHECK, heard: {h["text"]}'
            else: can = False
            json.dump(W, open(os.path.join(out, key + '.words.json'), 'w')); print(f'{key}: {len(y) / SR:.2f} s{note}', flush=True)
        if os.path.exists(f):
            with wave.open(f) as w: lengths[key] = round(w.getnframes() / w.getframerate(), 3)
    json.dump(lengths, open(os.path.join(out, 'lengths.json'), 'w'), indent=1); can or print('this computer cannot listen: ask the person to hear every line once')


def microphone():
    if sys.platform == 'darwin': return ['-f', 'avfoundation', '-i', ':default']
    if os.name != 'nt': return ['-f', 'pulse', '-i', 'default']
    m = re.findall(r'"([^"@]+)" \(audio\)', subprocess.run(['ffmpeg', '-hide_banner', '-list_devices', 'true', '-f', 'dshow', '-i', 'dummy'], capture_output=True, text=True).stderr); return ['-f', 'dshow', '-i', 'audio=' + m[0]] if m else sys.exit('no microphone found: record with any program and use add')


def main(a):
    o = {a[i][2:]: a[i + 1] if i + 1 < len(a) and not a[i + 1].startswith('--') else True for i in range(len(a)) if a[i].startswith('--')}; what = a[0] if a else ''
    if what == 'read': print(PASSAGE)
    elif what == 'say' and len(a) == 4: say(*a[1:])
    elif what == 'list': [print(f'{n:<16}{v["kind"]:<8}{v.get("person") or v.get("made") or ""}') for n in sorted(os.listdir(BANK) if os.path.isdir(BANK) else []) if os.path.exists(f'{BANK}/{n}/voice.json') for v in [json.load(open(f'{BANK}/{n}/voice.json'))]]
    elif what == 'record' and len(a) > 1:
        d = os.path.join(BANK, a[1]); os.makedirs(d, exist_ok=True); print(f'\nRead this as you would tell a friend. Thirty seconds, starting now.\n\n{PASSAGE}\n', flush=True); subprocess.run(['ffmpeg', '-v', 'error', '-y', *microphone(), '-t', '30', '-ac', '1', '-ar', str(SR), d + '/take.wav'], check=True); print(f'Listen to {d}/take.wav, then: scripts/voice.py add {a[1]} {d}/take.wav --own')
    elif what == 'add' and len(a) > 2 and re.fullmatch(r'[a-z0-9-]+', a[1]):
        about = {'kind': 'own'} if 'own' in o else {'kind': 'made', 'made': o['made']} if 'made' in o else {'kind': 'agreed', 'person': o['person'], 'yes': o['yes'], 'for': o['for']} if {'person', 'yes', 'for'} <= set(o) else sys.exit('Whose voice is it? --own, or --made "what it is", or --person, --yes (their words) and --for (the use)')
        x = trim(load(a[2])); x = x / np.abs(x).max() * .7; d = os.path.join(BANK, a[1]); os.makedirs(d, exist_ok=True); store(d + '/clip.wav', x); h = hear(d + '/clip.wav'); text = o.get('text') or (h and h['text']) or sys.exit('the words in the clip could not be heard: pass them with --text')
        json.dump({**about, 'text': text, 'added': str(datetime.date.today())}, open(d + '/voice.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False); print(f'{a[1]} is in the bank'); [print('  better if:', b) for b in judge(x)]
    else: sys.exit(__doc__)


if __name__ == '__main__': main(sys.argv[1:])
