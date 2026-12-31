#!/usr/bin/env python3
# Made by Seif Hashish.
"""Only what this job needs. Nobody reads the whole skill, no model and no person.

  python3 pick.py ask movie                    the questions for this kind of wish: movie, thing, place, repair
  python3 pick.py                              every topic in one line
  python3 pick.py plan movie creature hall sound        the way for this job: which page at which step, and how long it is
  python3 pick.py read movie/road 5            one part of a page, by its number or a word of its heading
  python3 pick.py calls water wind             how to call these files of the kit, and nothing else"""
import ast, os, re, sys
TOP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# topic: (road, step, what it gives, pages, files of the kit, scripts, a finished scene to read)
TOPICS = dict(
    story=('movie', 1, 'an idea nobody had, a first picture that asks something', ['movie/ideas', 'movie/hook'], [], ['film_memory.py'], ''),
    brand=('movie', 1, 'a product, a mark, true facts', ['movie/brand'], ['trace_mark'], [], ''),
    creature=('movie', 2, 'something alive that nobody has seen', ['movie/creature'], ['sculpt'], [], ''),
    person=('movie', 2, 'eyes behind the lens: walks, breath, frights', ['movie/person'], ['person'], [], ''),
    crowd=('movie', 2, 'people, faces, many of them', ['movie/people'], ['sculpt'], [], ''),
    house=('movie', 2, 'old rooms, wood, wallpaper, lamps', ['craft/real'], ['oldwood', 'lamps'], ['old_pictures.py'], 'lantern'),
    change=('movie', 3, 'one thing becomes another; worlds build themselves', ['movie/changes'], ['change', 'looks'], [], 'paper'),
    doors=('movie', 3, 'through a door into another place, no cut', ['movie/ending'], ['doors'], ['through.py'], ''),
    motion=('both', 3, 'weight, falls, swings, camera moves', ['movie/motion'], ['physics', 'alive'], [], 'watch'),
    fire=('movie', 3, 'blasts, flames, smoke', ['game/effects'], ['fire', 'effect'], ['flipbook.py'], ''),
    letters=('movie', 4, 'titles, end cards, credits', ['movie/ending'], ['matter'], [], 'neon'),
    sound=('movie', 5, 'score, steps, rooms, the mix', ['movie/sound'], [], ['sound_kit.py', 'sound_place.py'], ''),
    score=('movie', 5, 'music for every scene: dread, chase, silence, relief', ['movie/music', 'movie/sound'], [], ['players.py', 'sound_kit.py'], ''),
    voice=('movie', 5, 'a narrator, or something that should not speak', ['movie/voices'], [], ['voice.py'], ''),
    night=('movie', 7, 'the long render, and what to check before it', ['movie/drafts', 'movie/night'], [], ['render_film.py', 'film_bar.py', 'room.py'], ''),
    keeping=('both', 9, 'heroes and places as files of their own, room on the disk', ['movie/road'], ['keep'], ['room.py'], ''),
    posting=('movie', 8, 'title, thumbnail, description', ['movie/release'], [], ['thumb.py', 'post_check.py', 'page_clips.py'], ''),
    prop=('game', 2, 'one thing, light and baked, with a report', ['game/budgets', 'game/mesh', 'game/textures'], ['game'], ['game_asset.py'], 'lantern'),
    far=('game', 4, 'copies for the distance', ['game/lods'], ['game'], [], ''),
    weight=('game', 5, 'what it is bumped by, what it weighs', ['game/physics'], ['game'], [], ''),
    bones=('game', 5, 'skeletons, clips, wind on plants', ['game/rigs'], ['game'], [], ''),
    street=('both', 2, 'a street of any country, 82 kinds, ten of Egypt', ['game/street-styles'], ['streets'], ['tiles.py'], ''),
    world=('game', 2, 'kits, land, how a level is put together', ['game/worlds', 'game/streets'], ['places'], ['tiles.py', 'game_cost.py'], ''),
    plants=('both', 2, 'trees that grow by light, real leaves, flowers', ['game/plants'], ['plants', 'leaves'], [], ''),
    wind=('both', 3, 'leaves, grass and cloth that move', ['craft/wind'], ['breeze'], [], ''),
    water=('both', 2, 'waves by the wind, one that breaks, rain, puddles, a sea', ['craft/water'], ['waves', 'breaker', 'water'], ['water_sound.py'], ''),
    dirt=('both', 3, 'rust, rain marks, mud, moss, worn edges', ['craft/dirt', 'game/edges'], ['dirt', 'edges'], ['tiles.py'], ''),
    light=('both', 3, 'sun of any hour, ray tracing, light kept in a picture', ['craft/light'], ['light', 'daylight', 'lamps'], [], ''),
    color=('both', 6, 'the grade, far and near, pale walls', ['craft/color'], [], ['grade.py', 'steady.py'], ''),
    shapes=('both', 2, 'modeling that holds a close-up', ['craft/shapes', 'craft/things'], ['bl_kit'], [], 'watch'),
    surfaces=('both', 3, 'metal, glass, wood, stone, cloth, skin', ['craft/surfaces'], ['surfaces', 'matter'], [], ''),
    photo=('both', 1, 'match a photograph', ['craft/photo'], [], [], ''),
    effects=('game', 3, 'sparks, hits, spells, as a sheet', ['game/effects'], ['effect'], ['flipbook.py'], ''),
    speed=('game', 7, 'it got slow; what a picture costs', ['game/running', 'game/speed'], [], ['game_cost.py'], ''),
    faults=('game', 1, 'what is wrong with this screenshot', ['game/faults'], [], ['game_look.py'], ''),
    export=('game', 8, 'the file, read back', ['game/export'], ['game'], ['game_asset.py'], ''))
SAME = dict(moon='light', portal='doors', door='doors', film='movie', video='movie', teaser='movie', asset='game', model='prop', object='prop', monster='creature', animal='creature', tree='plants', trees='plants', leaves='plants', flowers='plants', grass='plants', sea='water', rain='water', ocean='water', river='water', city='street', town='street', egypt='street', house='house', room='house', hall='house', title='letters', credits='letters', text='letters', music='score', horror='score', suspense='score', orchestra='score', bar='night', progress='night', disk='night', slow='speed', fps='speed', performance='speed', ugly='faults', smoke='fire', explosion='fire', sun='light', fog='light', rays='light', grade='color', rust='dirt', decals='dirt', edges='dirt', car='shapes', product='brand', logo='brand', walk='person', level='world', kit='world', map='world', character='bones', animation='motion')
words = lambda t: len(re.findall(r'\S+', t))
def page(p):
    p = p.replace('.md', ''); p = p.split('guides/')[-1]; q = [os.path.join(TOP, 'guides', p + '.md')] + [os.path.join(TOP, 'guides', d, p + '.md') for d in ('craft', 'movie', 'game')]; f = next((x for x in q if os.path.exists(x)), None); f or sys.exit(f'no page "{p}"'); return f, open(f).read()
def parts(t):
    """A page cut at its headings: [(heading, text)]."""
    c = re.split(r'(?m)^(?=#{1,3} )', re.sub(r'(?ms)^```.*?^```', lambda m: m.group(0).replace('\n#', '\n\x00#'), t)); return [(q.split('\n', 1)[0].lstrip('# ').strip(), q.replace('\x00', '')) for q in c if q.strip()]
def ask(kind):
    kind = dict(film='Movie', movie='Movie', game='Game thing', thing='Game thing', prop='Game thing', place='Place', street='Place', world='Place', repair='Repair', slow='Repair', fix='Repair').get(kind, 'Movie'); P = parts(page('ask')[1]); print(P[0][1].strip() + '\n\n' + next(t for h, t in P if h.startswith(kind)).strip())
def plan(want):
    want = [w for q in want for w in re.split(r'[\s,]+', q) if w]; want = [SAME.get(w.lower(), w.lower()) for w in want]; road = next((w for w in want if w in ('movie', 'game')), None); T = list(dict.fromkeys(w for w in want if w in TOPICS)); odd = [w for w in want if w not in TOPICS and w not in ('movie', 'game')]; road = road or ('game' if any(TOPICS[t][0] == 'game' for t in T) else 'movie'); odd and print('no topic called ' + ', '.join(odd) + '; "pick.py" alone lists them\n'); seen, tot = set(), 0
    print(f'The {road} road. Read each page when its step comes, not before.\n'); rows = [(0, 'the way', [f'{road}/road'], [], [], '')] + sorted([(TOPICS[t][1], t, *TOPICS[t][3:]) for t in T], key=lambda r: r[0]) + [(9, 'the critic, at every picture', ['craft/critic'], [], ['look.py'], '')]
    for step, name, pages, kit, scripts, show in rows:
        for p in pages:
            if p in seen: continue
            seen.add(p); f, t = page(p); n = words(t); big = n > 1000; tot += min(n, 350) if big else n; print(f'  {name:28} guides/{p}.md   {n} words' + ('   long: "pick.py read %s <part>" gives one part' % p if big else ''))
        kit = [k for k in kit if k not in seen]; seen.update(kit); kit and print(f'  {"":28} pick.py calls {" ".join(kit)}'); [print(f'  {"":28} scripts/{s}') for s in scripts if s not in seen and not seen.add(s)]; show and print(f'  {"":28} only if you do not see how: showcase/{show}/')
    print(f'\nAbout {round(tot * 1.45, -2):,.0f} tokens in all, spread over the work.' + ('  That is a lot at once: which of these does the person really need?' if len(T) > 7 else ''))
def main(a):
    if not a: print(__doc__.split('\n')[0] + '\n'); [print(f'  {t:9} {v[2]}') for t, v in TOPICS.items()]; return
    if a[0] == 'ask': return ask(a[1] if len(a) > 1 else 'movie')
    if a[0] == 'plan': return plan(a[1:])
    if a[0] == 'read':
        f, t = page(a[1]); P = parts(t)
        if len(a) < 3: return print(t if words(t) < 1000 else P[0][1] + '\nIts parts:\n' + '\n'.join(f'  {i}  {h}' for i, (h, _) in enumerate(P) if i))
        k = ' '.join(a[2:]).lower(); hit = [q for h, q in P if h.lower().startswith(k + '.')] or [q for h, q in P[1:] if k in h.lower()] or ([P[int(k)][1]] if k.isdigit() and int(k) < len(P) else []); return print('\n'.join(hit) if hit else 'no such part; its parts:\n' + '\n'.join(f'  {i}  {h}' for i, (h, _) in enumerate(P)))
    if a[0] == 'calls':
        for k in a[1:]:
            f = os.path.join(TOP, 'blender', k.replace('.py', '') + '.py')
            if not os.path.exists(f): print(f'no file blender/{k}.py; there are: ' + ' '.join(sorted(q[:-3] for q in os.listdir(os.path.dirname(f)) if q.endswith('.py')))); continue
            print(f'# blender/{k}.py\n{ast.get_docstring(ast.parse(open(f).read())) or ""}\n')
        return
    sys.exit(__doc__)
if __name__ == '__main__': main(sys.argv[1:])
