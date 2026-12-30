#!/usr/bin/env python3
# Made by Seif Hashish.
"""One live bar for the whole job, from the first picture to the finished file. It only looks: how far the whole is, at what hour it
is ready, every step under it, whether the disk is big enough, whether a Mac is hot, and whether nothing has come for a while.

  cd <film folder>; python3 <skill>/scripts/film_bar.py            Ctrl-C closes the bar, never the work
  python3 <skill>/scripts/film_bar.py once                         the same, printed once; so it is wherever there is no window

A film with a cut.json (scripts/render_film.py full) needs nothing more; GPU_MAX is the one the render was started with.
Any other long job, a film in many parts, a row of bakes, a set of game assets, says its steps in bar.json:

  {"title": "The harbor film", "ready": "out/checked.txt", "steps": [
    {"name": "the story",         "count": "frames/story/*",   "of": 2084, "each": 6},
    {"name": "music and voices",  "count": "sound/parts/*.wav", "of": 5,   "each": 12},
    {"name": "joining the film",  "log": "out/join.log",       "of": 4356, "each": 0.12},
    {"name": "checks",            "file": "out/checked.txt",   "each": 300}]}

  count  files that appear, a picture kept as .png and .jpg counts once     log  a text whose newest "123 of 4356" or "123/4356" is read
  file   one file at the end     of  how many     each  seconds for one, your best guess; as soon as some are there, the real time is taken
  ready  a file that is written at the very end. A report that is opened when the last step begins would call the film ready far too early

The percentage follows the time, not the number of files: half of the bar is half of the wait."""
import glob, json, os, re, shutil, subprocess, sys, time
REST = 100 / float(os.environ.get('GPU_MAX', 100)); D = 'frames/full'; PIC = ('.png', '.jpg', '.exr', '.webp'); seen = {}
def files(pattern):
    """{name without ending: (when, size)}; empty files and half-written ones do not count."""
    out = {}
    for p in glob.glob(pattern):
        try: s = os.stat(p)
        except OSError: continue
        if s.st_size and os.path.isfile(p) and not p.endswith(('.tmp', '.part')): out[os.path.splitext(p)[0]] = (s.st_mtime, s.st_size)
    return out
def pace(times):
    """Seconds between two of them, from the newest sixty. A long gap is a pause, not a pace."""
    t = sorted(times)[-61:]; g = sorted(b - a for a, b in zip(t, t[1:]))
    if len(g) < 5: return None
    g = [q for q in g if q <= 6 * max(g[len(g) // 2], .05)]; return sum(g) / len(g)
def load(p):
    try: return json.load(open(p))
    except (OSError, ValueError): return {}
def plan():
    """(title, the file that says it is ready, steps)"""
    if os.path.exists('bar.json'): b = json.load(open('bar.json')); return b.get('title', 'The whole job'), b.get('ready', ''), b['steps']
    c = load(D + '/cost.json'); m = sorted(c.values())[len(c) // 2] if c else 6.0; shots = json.load(open('cut.json'))['shots']
    return 'The whole film', D + '.done', [dict(name=s['name'], count=f"{D}/{s['name']}/[0-9]*", of=s['frames'], each=c.get(s['name'], m) * REST, first=s['name'] not in c) for s in shots] + [dict(name='joining and checks', file=D + '.done', each=420)]
def look(now=None):
    now = now or time.time(); title, ready, S = plan(); rows, last, size, open_ = [], 0, [], 0
    for q in S:
        of = int(q.get('of', 1)); each = float(q.get('each', 6)); real = None
        if 'count' in q: f = files(q['count']); have = min(of, len(f)); real = pace([a for a, _ in f.values()]); last = max([last] + [a for a, _ in f.values()]); pic = [z for p, (_, z) in f.items()] if q['count'].endswith(('*', *PIC)) else []; size += pic; open_ += (of - have) if pic else 0
        elif 'log' in q:
            try: t = open(q['log'], errors='replace').read()[-6000:]; n = re.findall(r'(\d+) ?(?:of|/) ?\d+', t); have = min(of, int(n[-1])) if n else 0; last = max(last, os.path.getmtime(q['log']))
            except OSError: have = 0
            a = seen.setdefault(q['name'], (now, have)); real = (now - a[0]) / (have - a[1]) if have > a[1] and now - a[0] > 20 else None
        else: have = int(os.path.exists(q['file']))
        rows.append(dict(name=q['name'], have=have, of=of, each=real or each, known=bool(real) or have >= of or 'each' in q))
    whole = sum(r['of'] * r['each'] for r in rows); left = sum((r['of'] - r['have']) * r['each'] for r in rows); done = bool(ready and os.path.exists(ready)) or left <= 0; act = next((r for r in rows if r['have'] < r['of']), None)
    mean = sum(size) / len(size) if size else 0; return dict(title=title, rows=rows, part=1.0 if done else min(.999, 1 - left / max(whole, 1e-9)), left=left, done=done, act=act, known=act is None or act['known'], idle=now - last if last else 0, free=shutil.disk_usage('.').free / 1e9, need=open_ * mean / 1e9 + 1.5, now=now)
def heat():
    if sys.platform != 'darwin': return None
    try: k = int(subprocess.run(['notifyutil', '-g', 'com.apple.system.thermalpressurelevel'], capture_output=True, text=True, timeout=5).stdout.split()[-1])
    except Exception: return None
    return (None, 'warm', 'hot', 'very hot')[min(k, 3)]
FULL, HOLLOW = ('█', '░') if (sys.stdout.encoding or '').lower().startswith('utf') else ('#', '.')
def bar(part, w): k = int(round(max(0, min(1, part)) * w)); return FULL * k + HOLLOW * (w - k)
def clock(at, now): return time.strftime('%H:%M' if time.strftime('%j', time.localtime(at)) == time.strftime('%j', time.localtime(now)) else '%A %H:%M', time.localtime(at))
def text(q):
    wide = shutil.get_terminal_size((78, 24)).columns; w = max(16, min(46, wide - 14)); R = q['rows']; n = max(14, min(30, wide - 44)); L = ['', q['title'], '', f"{bar(q['part'], w)}  {100 * q['part']:4.1f} %"]; m = int(q['left'] // 60)
    L += ['ready'] if q['done'] else [f"ready about {clock(q['now'] + q['left'], q['now'])}, in {m // 60} h {m % 60:02d} min" if q['known'] else 'measuring the speed ...']; L.append('')
    if len(R) > 12: d = [r for r in R if r['have'] >= r['of']]; w_ = [r for r in R if not r['have']]; d and L.append(f"done     {len(d)} steps, {sum(r['of'] for r in d)} pieces"); R = [r for r in R if 0 < r['have'] < r['of']] + w_[:6]; more = len(w_) - 6
    else: more = 0
    L += [f"{'done   ' if r['have'] >= r['of'] else 'now    ' if r is q['act'] else 'begun  ' if r['have'] else 'waiting'}  {r['name'][:n]:<{n}} {bar(r['have'] / max(1, r['of']), 12)}  {r['have']} of {r['of']}" for r in R] + ([f'waiting  and {more} more'] if more > 0 else [])
    if not q['done']:
        L += [''] + ([f"storage: {q['free']:.0f} GB free, about {q['need']:.0f} needed. TIGHT: make room before a picture cannot be saved"] if q['free'] < q['need'] + 1 else []); h = heat(); L += ['heat: ' + h] if h else []
        if q['act'] and q['idle'] > max(600, 20 * q['act']['each']): L.append(f"nothing new for {int(q['idle'] // 60)} minutes: is it still at work?")
    return L
if __name__ == '__main__':
    if not os.path.exists('cut.json') and not os.path.exists('bar.json'): sys.exit(__doc__)
    if sys.argv[1:] == ['once'] or not sys.stdout.isatty(): print('\n'.join(' ' + l for l in text(look()))); sys.exit()
    os.name == 'nt' and os.system(''); print('\033[2J', end='')
    try:
        while True:
            q = look(); print('\033[H' + '\n'.join('  ' + l + '\033[K' for l in text(q)) + '\033[J', end='', flush=True)
            if q['done']: print('\n\n  READY\n'); break
            time.sleep(3)
    except KeyboardInterrupt: print('\n\nthe bar is closed; the work goes on')
