#!/usr/bin/env python3
# Made by Seif Hashish.
"""Light moving clips of a film for a web page: silent, looping, a few hundred kilobytes each, with a still beside them for whoever cannot play them.

  python3 page_clips.py film.mp4 assets/teaser 13.7-14.7,30.5-31.8,154.2-156.3 wide=960 still=31.2        moments of the film, in its seconds, one after the other
  python3 page_clips.py film.mp4 assets/water 39.8-40.4,42.2-42.7                                          640 wide, for two in a row
  ... 39.9-40.3@.5                       this moment at half speed, for what is over too soon; @3 three times as fast;  zoom=1.4 the middle only, for a dark or far picture, at=.4,.6 another spot

Every picture of the film is shown once: that is what plays smoothly. play=1.25 plays all of them a quarter faster, still without a gap. A moment with an @ of its own
repeats pictures (@.5) or leaves some out (@3), and that is seen as lag: only for what stands nearly still. rate=20 forces a rate and does the same.

Writes assets/teaser.avif and assets/teaser.webp and prints the lines for the page. most=500 is the size it may have, in kilobytes: it goes down in quality until it fits and says how far.
Choose by what is understood in one second without sound: something is built, opened, changed. Leave out quick turns of the head, they cost the most and show nothing, and flashes. Needs ffmpeg with an AV1 encoder, and Pillow."""
import os, subprocess, sys
def window(zoom, at): return f'crop=iw/{zoom}:ih/{zoom}:min(max(0\\,iw*{at[0]}-ow/2)\\,iw-ow):min(max(0\\,ih*{at[1]}-oh/2)\\,ih-oh)'
def cut(film, parts, wide, rate, zoom=1.0, at=(.5, .5)):
    """The moments as one stream: the grain is taken off first, it would be most of the file; ten bits, or dark floors and skies fall into squares."""
    n = len(parts); join = ''.join(f'[0:v]trim={a}:{b},setpts=(PTS-STARTPTS)/{v}[p{i}];' for i, (a, b, v) in enumerate(parts)) + ''.join(f'[p{i}]' for i in range(n)); return ['-i', film, '-filter_complex', f'{join}concat=n={n}:v=1,fps={rate},{window(zoom, at)},scale={wide}:-2:flags=lanczos,hqdn3d=2.5:2:5:5,format=yuv420p10le[v]', '-map', '[v]', '-an']
def clip(film, out, parts, wide=640, rate=0, most=500, still=None, zoom=1.0, play=1.0, at=(.5, .5)):
    """[kilobytes, seconds, quality number]"""
    from PIL import Image
    a, b = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', film], capture_output=True, text=True).stdout.strip().strip(',').split('/'); parts = [(x, y, v * play) for x, y, v in parts]; rate = rate or round(float(a) / float(b) * play, 3)
    first = min(p[0] for p in parts); lead = max(0.0, first - 1); near = [(round(a - lead, 3), round(b - lead, 3), v) for a, b, v in parts]; tmp = f'{out}.part.png'; os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    for q in (34, 38, 42, 46, 50, 54):
        r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', str(lead), *cut(film, near, wide, rate, zoom, at), '-c:v', 'libsvtav1', '-preset', '4', '-crf', str(q), '-svtav1-params', 'tune=0', '-g', '300', '-loop', '0', '-f', 'avif', out + '.avif'], capture_output=True, text=True)
        if r.returncode: sys.exit('the clip could not be made: ' + r.stderr.strip()[-300:])
        size = os.path.getsize(out + '.avif') / 1000
        if size <= most: break
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', str(parts[0][0] if still is None else still), '-i', film, '-frames:v', '1', '-vf', f'{window(zoom, at)},scale={wide}:-2:flags=lanczos', tmp], check=True); Image.open(tmp).convert('RGB').save(out + '.webp', quality=80, method=6); os.remove(tmp)
    return [round(size), round(sum((b - a) / v for a, b, v in parts), 1), q]
if __name__ == '__main__':
    if len(sys.argv) < 4: sys.exit(__doc__)
    film, out = sys.argv[1:3]; parts = [(*map(float, p.split('@')[0].split('-')), float(p.split('@')[1]) if '@' in p else 1.0) for p in sys.argv[3].split(',')]; o = dict(q.split('=') for q in sys.argv[4:]); size, long, q = clip(film, out, parts, int(o.get('wide', 640)), float(o.get('rate', 0)), float(o.get('most', 500)), float(o['still']) if 'still' in o else None, float(o.get('zoom', 1)), float(o.get('play', 1)), tuple(map(float, o.get('at', '.5,.5').split(','))))
    print(f'{out}.avif  {long} s, {size} KB at quality {q}' + ('' if size <= float(o.get('most', 500)) else '   STILL TOO HEAVY: fewer seconds, or a smaller width')); print(f'<picture><source type="image/avif" srcset="{out}.avif"><img src="{out}.webp" alt="say what is seen" width="100%"></picture>')
