# Made by Seif Hashish.
"""The book of streets: how a street looks in every country, as numbers a builder can use. No Blender needed to read it.

  python3 blender/streetbook.py                 every style, one line each
  python3 blender/streetbook.py EG              one country: its styles, side of the road, lines, curbs
  python3 blender/streetbook.py egypt_old       one style with all its numbers

STYLES[name]: only what differs from BASE. LAND[code]: (name, l or r, middle line, edge line, curb, latitude, styles, the most usual one first).
A style is a type of street, not a whole country. Every country has several, and beside them new roads, malls and towers that look alike everywhere: mix them, and do not make a museum of anybody's home."""
import json, sys

BASE = dict(where='', road=7.0, walk=2.0, curb=.14, ground='asphalt', pave='flags', paint_curb='', line=1, near=0.0, yard='', gap=0.0, lot=(8, 12), deep=10.0, floors=(3, 5), g=3.4, u=3.1,
    wall=(('plaster', 1),), paints=('#d8c7a4',), base=(.6, .72), quoin=0, band=1, frame='', trim='#d9d2c2', wood='#5a4636', bay=2.6, win=(1.1, 1.5), arch=0, grid=(2, 1), shut=0.0, shutc='', bars=0.0, cap=0,
    first=(('door', 1),), sign=.0, awn=.0, cloth=('#8c3b2e', '#d9cdb4'), balc=(('', 1),), rail='#26282a', roof='flat', rooft='clay', pitch=30, eave=.35, top=(), ac=.0, wash=.0, pipes=.3, pots=.0,
    pole='', wires=0, lamp='arm', every=26.0, tree=(), trees=9.0, things=(), dirt=.4, hour=16.0,
    tone=(), upsign=0, side=0, roofc='', upper='', upperc='', lift=0.0, beams=0, panel=0, cornice='', colors=(), tilefoot='', bench=0, ribs=0, rust=0, earthc='')
# wall: tile and share. first: what the ground floor is: door, shop, arcade, garage, stoop, gate, blind. balc: '', iron, slab, long, closed, wood, box (lattice), bay, french, veranda.
# roof: flat, open (columns wait for the next floor), side, front, hip, mansard, step, bell, dome, mudtop. lines: 1 one lane a way, 0 none.
STYLES = dict(
    # ---- Egypt
    egypt_old=dict(where='old Cairo: a lane between markets', road=4.2, walk=.0, curb=0, ground='flags', line=0, lot=(5, 9), floors=(2, 4), g=4.2, u=3.4, wall=(('ashlar', .55), ('striped', .3), ('plaster', .15)), paints=('#c9b083', '#bfa67c', '#d2bd94'), base=(0, 1), bay=2.7, win=(1.0, 1.7), arch=.35, grid=(2, 3), bars=.5, first=(('shop', .75), ('gate', .25)), sign=.25, awn=.6, cloth=('#8a3a2b', '#c8a24a', '#2f5d50', '#d8cbb0'), balc=(('box', .5), ('', .5)), wood='#5b3d26', trim='#c8b48c', top=('dish', 'tank', 'stairs'), ac=.12, wash=.2, wires=5, lamp='lantern', every=9, things=('jars', 'crates', 'stools', 'cart', 'sacks', 'pots'), dirt=.6, hour=15),
    egypt_downtown=dict(where='downtown Cairo: built around 1900 after Paris and Vienna', road=13, walk=3.4, pave='flags', paint_curb='bw', line=1, lot=(18, 26), deep=16, floors=(5, 7), g=5.0, u=3.9, paints=('#cdb78f', '#c4ab84', '#d6c6a4', '#bfa98a', '#c9b7a0'), base=(1.2, .8), quoin=1, frame='stone', cap=1, bay=3.1, win=(1.25, 2.4), shut=.6, shutc='#6d6a55', first=(('shop', 1),), sign=1, awn=.25, balc=(('iron', .55), ('', .3), ('long', .15)), top=('dish', 'tank', 'stairs'), ac=.45, wash=.08, lamp='double', every=24, tree=(('broad', 1),), trees=14, things=('kiosk', 'covered_car', 'bins', 'stools'), dirt=.7),
    egypt_brick=dict(where='a self-built quarter: concrete frame, red brick, one more floor when there is money', road=4.0, walk=.0, curb=0, ground='earth', line=0, lot=(8, 11), deep=11, floors=(5, 9), g=3.6, u=3.0, wall=(('brick', .85), ('plaster', .15)), paints=('#d9cba6', '#b9c9c4', '#d6b89a'), frame='', base=(0, 1), band=2, bay=2.9, win=(1.1, 1.3), shut=.35, shutc='#6b5236', bars=.6, first=(('shop', .5), ('door', .5)), sign=.6, awn=.3, balc=(('slab', .5), ('', .5)), roof='open', top=('dish', 'dish', 'dish', 'tank'), ac=.18, wash=.6, pipes=1, wires=7, lamp='', things=('sacks', 'bricks', 'tuktuk', 'stools', 'crates'), dirt=.8, hour=14.5),
    egypt_district=dict(where='a district of the sixties to eighties: apartment blocks, trees, cars under cloth', road=9, walk=2.4, pave='flags', paint_curb='bw', line=0, near=1.2, yard='wall', gap=2.0, lot=(15, 20), deep=16, floors=(4, 7), paints=('#d3c19b', '#c8b48f', '#d9cdb5', '#c2ab8a', '#cbb9a4'), bay=3.2, win=(1.5, 1.4), shut=.4, shutc='#8b7a5c', bars=.8, balc=(('slab', .5), ('closed', .3), ('', .2)), top=('dish', 'dish', 'tank', 'stairs'), ac=.6, wash=.25, wires=2, tree=(('broad', .7), ('feather', .3)), trees=10, things=('covered_car', 'covered_car', 'bins'), dirt=.7),
    egypt_village=dict(where='a village in Upper Egypt: mud brick, whitewash, a pilgrim house, palms', road=4.5, walk=0, curb=0, ground='earth', line=0, lot=(7, 12), floors=(1, 2), g=3.3, u=3.0, wall=(('mud', .7), ('plaster', .3)), paints=('#e6e0d0', '#9fc3cf', '#e2c98f'), base=(.9, .9), band=0, bay=3.2, win=(.75, .9), grid=(1, 1), bars=.4, first=(('door', 1),), wood='#3f7387', balc=(('', 1),), roof='mudtop', top=('straw', 'pigeon'), wires=2, pole='wood', lamp='', every=30, tree=(('palm', .8), ('broad', .2)), trees=11, things=('jars', 'bench', 'sacks', 'cart'), dirt=.6),
    egypt_nubia=dict(where='a Nubian village by the river: vaults and domes, blue, ocher, white', road=4.5, walk=0, curb=0, ground='earth', line=0, lot=(8, 13), floors=(1, 1), g=3.6, paints=('#3f8fb8', '#e8b93f', '#f0ead8', '#d9763f', '#6fb7a6', '#e9e2cc'), base=(.7, .62), band=1, trim='#f2ecdc', bay=3.4, win=(.7, .9), arch=1, grid=(1, 1), wood='#2d6fa0', first=(('door', 1),), roof='dome', tree=(('palm', 1),), trees=14, things=('jars', 'bench', 'pots'), lamp='', dirt=.35, hour=16.6),
    egypt_oasis=dict(where='a desert oasis: walls of salt and earth, small openings', road=3.4, walk=0, curb=0, ground='earth', line=0, lot=(5, 9), floors=(1, 3), g=2.9, u=2.6, wall=(('mud', 1),), base=(0, 1), band=0, bay=3.0, win=(.45, .5), grid=(1, 1), first=(('door', 1),), wood='#7a5a38', roof='mudtop', top=('straw',), tree=(('palm', 1),), trees=16, things=('jars', 'sacks'), lamp='', dirt=.35),
    egypt_port=dict(where='a canal town: five floors of wooden galleries', road=9, walk=2.6, paint_curb='bw', line=0, lot=(14, 20), deep=14, floors=(3, 5), g=4.4, u=3.7, paints=('#d4c49b', '#b7c3b5', '#d9b99a', '#c9c2ae'), bay=2.8, win=(1.1, 2.3), grid=(2, 3), shut=.7, shutc='#5f7a68', first=(('shop', .8), ('door', .2)), sign=.5, awn=.2, balc=(('wood', .85), ('iron', .15)), wood='#7c6a4c', top=('dish', 'stairs'), ac=.15, wash=.35, wires=2, every=22, tree=(('broad', 1),), trees=16, things=('stools', 'covered_car', 'crates'), dirt=.7),
    egypt_sea=dict(where='Alexandria: Italian fronts, salt air, plaster that lets go', road=11, walk=3.0, paint_curb='bw', line=1, lot=(14, 20), deep=15, floors=(4, 7), g=4.6, u=3.7, paints=('#d8c08c', '#d9ccb0', '#c7b49a', '#dcb893', '#c3c0b0'), quoin=1, frame='stone', cap=2, bay=2.9, win=(1.15, 2.2), arch=.25, shut=.85, shutc='#56715f', first=(('shop', 1),), sign=.8, awn=.3, balc=(('iron', .6), ('closed', .15), ('', .25)), top=('dish', 'tank', 'stairs'), ac=.35, wash=.3, wires=3, lamp='double', every=22, things=('stools', 'covered_car', 'kiosk'), dirt=.85, hour=17),
    egypt_new=dict(where='a new town in the desert: villas and low blocks behind hedges', road=9, walk=2.4, pave='paving', paint_curb='yb', line=0, near=4.5, yard='fence', gap=5, lot=(16, 20), deep=15, floors=(3, 4), paints=('#dcc9a3', '#e5d9bf', '#cfae86', '#d8bf9b'), base=(1.1, .8), frame='stone', bay=3.4, win=(1.6, 1.9), arch=.3, balc=(('iron', .5), ('slab', .3), ('', .2)), roof='flat', top=('dish', 'stairs'), ac=.3, lamp='arm', tree=(('palm', .4), ('broad', .6)), trees=9, things=('covered_car', 'bins'), dirt=.3),
    # ---- North Africa, Middle East
    medina_white=dict(where='a white town by the sea: blue doors, studded, and blue window cages', road=3.4, walk=0, curb=0, ground='setts', line=0, lot=(6, 11), floors=(1, 2), g=3.8, u=3.2, paints=('#eeeae0', '#e8e4d8', '#f1ede4'), base=(.0, 1), band=0, bay=3.2, win=(.9, 1.2), bars=1, rail='#2f6ea5', wood='#2f6ea5', first=(('gate', .8), ('shop', .2)), balc=(('', .8), ('box', .2)), awn=.2, cloth=('#2f6ea5', '#eeeae0'), top=('stairs',), lamp='lantern', every=12, pots=.6, tree=(('vine', 1),), trees=14, things=('pots', 'jars', 'stools'), dirt=.25, hour=15.5),
    medina_ocher=dict(where='a red medina: windowless walls, deep gates, cedar', road=3.2, walk=0, curb=0, ground='flags', line=0, lot=(6, 12), floors=(2, 3), g=3.6, u=3.1, wall=(('plaster', .7), ('mud', .3)), paints=('#b97a55', '#c0825c', '#ad6f4e', '#c68e69'), base=(.8, .8), band=0, bay=4.0, win=(.6, .8), arch=.6, bars=1, wood='#5c3d28', first=(('gate', .5), ('shop', .5)), awn=.7, cloth=('#7d3b2a', '#c39a55', '#345a4d', '#8d6b9a'), roof='flat', top=('dish', 'dish'), wires=3, lamp='lantern', every=11, things=('jars', 'sacks', 'crates', 'cart', 'pots'), dirt=.55, hour=14.5),
    medina_blue=dict(where='a blue mountain town: the wash climbs from the lane up the walls', road=2.8, walk=0, curb=0, ground='flags', line=0, lot=(5, 8), floors=(2, 3), g=3.1, u=2.8, paints=('#7fb0d6', '#5f9ccc', '#a9cbe2', '#d9e4e8'), base=(1.4, .66), band=0, bay=3.0, win=(.7, .9), arch=.5, bars=.8, wood='#2b5f96', first=(('door', .7), ('shop', .3)), awn=.3, roof='side', rooft='clay', eave=.5, lamp='lantern', every=12, pots=1, things=('pots', 'pots', 'jars'), dirt=.35, hour=13),
    french_white=dict(where='a white port of the nineteenth century: blue shutters, iron, arcades by the sea', road=9, walk=2.6, line=1, lot=(14, 20), deep=14, floors=(4, 6), g=4.6, u=3.6, paints=('#ebe7dc', '#e3dfd2', '#efece4'), quoin=1, frame='stone', cap=1, bay=2.5, win=(1.1, 2.2), shut=.9, shutc='#4f86ad', first=(('arcade', .5), ('shop', .5)), sign=.4, awn=.2, balc=(('iron', .8), ('long', .2)), top=('dish', 'dish', 'stairs'), ac=.25, wash=.35, lamp='classic', every=20, tree=(('broad', 1),), trees=12, things=('bins', 'stools'), dirt=.5),
    levant_stone=dict(where='a hill town of pale cut stone: every house, by law or by habit', road=6.5, walk=1.6, line=0, lot=(12, 18), deep=14, gap=2, floors=(3, 5), g=3.5, u=3.2, wall=(('ashlar', 1),), base=(0, 1), frame='stone', trim='#cdbf9f', bay=3.0, win=(1.2, 1.6), arch=.25, shut=.4, shutc='#59705f', bars=.6, first=(('door', .5), ('shop', .5)), sign=.5, awn=.2, balc=(('iron', .5), ('slab', .3), ('', .2)), top=('tank', 'tank', 'dish', 'stairs'), ac=.3, wash=.2, wires=4, pole='wood', tree=(('small', 1),), trees=13, things=('bins', 'pots'), dirt=.45),
    levant_city=dict(where='a coast city: long balconies with curtains, tangled wires, old arches between towers', road=8, walk=2.0, line=0, lot=(14, 20), deep=15, floors=(4, 8), g=4.2, u=3.2, paints=('#d8caa8', '#cfb892', '#c9c3b2', '#dcc6a6'), bay=3.1, win=(1.6, 2.1), arch=.15, first=(('shop', 1),), sign=.9, awn=.4, balc=(('long', .7), ('slab', .3)), cloth=('#4f6f86', '#c9b58c', '#7d8c6a'), top=('tank', 'dish', 'stairs'), ac=.5, wash=.3, wires=8, tree=(('broad', 1),), trees=15, things=('scooter', 'bins', 'stools'), dirt=.7),
    red_sea_coral=dict(where='an old Red Sea port: coral stone, painted wooden bays as tall as the house', road=4.5, walk=0, curb=0, ground='flags', line=0, lot=(9, 13), floors=(3, 5), g=4.2, u=3.7, paints=('#e6dfcd', '#ddd3bc', '#e9e4d6'), base=(.6, .8), bay=3.1, win=(1.1, 2.0), first=(('gate', .6), ('shop', .4)), balc=(('box', .85), ('', .15)), wood='#6f8a6a', trim='#d9cfb9', top=('dish', 'stairs'), ac=.2, wires=2, lamp='lantern', every=12, things=('sacks', 'jars', 'crates'), dirt=.55),
    gulf_villa=dict(where='a villa street in the Gulf: high walls, large gates, sand at the curb', road=9, walk=2.0, pave='paving', paint_curb='yb', line=0, near=6, yard='high', gap=4, lot=(20, 26), deep=17, floors=(2, 3), g=3.8, u=3.6, paints=('#ddceb0', '#e6dcc6', '#d3bd98', '#e2d4bb'), frame='stone', bay=3.6, win=(1.3, 2.0), arch=.3, balc=(('slab', .3), ('', .7)), top=('tank', 'dish', 'stairs'), ac=.4, lamp='arm', tree=(('palm', .8), ('broad', .2)), trees=11, things=('covered_car', 'bins'), dirt=.35, hour=16.5),
    yemen_tower=dict(where='tower houses: stone below, burnt brick above, every edge drawn in white', road=4.5, walk=0, curb=0, ground='flags', line=0, lot=(8, 11), floors=(5, 7), g=3.4, u=2.9, wall=(('brick', 1),), base=(3.4, .82), frame='white', band=3, trim='#ece6d8', bay=2.4, win=(.85, 1.2), arch=.75, grid=(2, 2), wood='#5b4028', first=(('gate', .7), ('shop', .3)), roof='flat', top=('stairs',), wires=2, things=('sacks', 'jars', 'crates'), lamp='', dirt=.5),
    iran_lane=dict(where='a desert town of Iran: smooth earth walls, arches over the lane, a door with two knockers', road=3.2, walk=0, curb=0, ground='flags', line=0, lot=(9, 14), floors=(1, 1), g=5.0, wall=(('mud', .85), ('brick', .15)), base=(0, 1), band=0, bay=6.0, win=(.6, .6), arch=1, wood='#6a4a30', first=(('gate', 1),), roof='mudtop', top=('windcatcher',), lamp='lantern', every=16, wires=1, tree=(('small', 1),), trees=20, things=('jars', 'bench'), dirt=.4),
    iran_city=dict(where='an Iranian city: thin yellow brick, plane trees over an open water channel', road=9, walk=2.6, line=0, lot=(10, 14), deep=14, floors=(4, 6), g=3.2, wall=(('ashlar', .5), ('plaster', .5)), paints=('#cdb288', '#c9b797', '#d6c6a6'), base=(.6, .9), bay=3.4, win=(2.2, 1.7), first=(('garage', .7), ('shop', .3)), sign=.4, balc=(('slab', .4), ('', .6)), top=('tank', 'tank', 'dish'), ac=.1, wires=3, pole='concrete', tree=(('lobed', 1),), trees=6, things=('bins', 'scooter'), dirt=.4),
    istanbul_row=dict(where='an old Istanbul slope: narrow houses, each with a bay over the street', road=5, walk=1.2, ground='setts', line=0, lot=(5, 7), floors=(3, 4), g=3.3, u=3.0, wall=(('plaster', .7), ('boards', .3)), paints=('#c65b48', '#e0b153', '#7fa0a8', '#b9755e', '#d9cbb0', '#7d9a78'), bay=1.9, win=(.9, 1.6), frame='white', trim='#e9e3d6', first=(('door', .7), ('shop', .3)), sign=.3, awn=.2, balc=(('bay', .8), ('', .2)), roof='side', rooft='clay', pitch=22, top=('dish',), ac=.25, wash=.5, wires=5, pole='wood', lamp='classic', things=('pots', 'stools', 'cat_bowl'), pots=.4, dirt=.5),
    turkey_block=dict(where='a Turkish apartment street: closed fronts jut out over the walk', road=8, walk=2, pave='paving', line=0, lot=(12, 17), deep=13, floors=(5, 7), g=3.6, u=2.9, paints=('#d9c7a2', '#c98f74', '#b9c2b0', '#e0d5bf', '#c7a8a0'), bay=2.9, win=(1.5, 1.4), first=(('shop', .8), ('door', .2)), sign=1, awn=.5, balc=(('slab', .5), ('closed', .3), ('', .2)), roof='hip', rooft='clay', pitch=18, eave=.7, top=('dish', 'dish'), ac=.4, wash=.3, wires=1, tree=(('broad', 1),), trees=12, things=('stools', 'bins', 'crates'), dirt=.5),
    iraq_brick=dict(where='yellow brick, long verandas, one bundle of wires over all', road=7, walk=1.8, paint_curb='yb', line=0, lot=(9, 14), floors=(2, 3), g=3.7, u=3.4, wall=(('ashlar', .45), ('plaster', .55)), paints=('#cdb081', '#d6c39c', '#c4a77c'), bay=3.0, win=(1.3, 1.6), bars=1, first=(('shop', .5), ('garage', .5)), sign=.7, awn=.4, balc=(('bay', .4), ('slab', .3), ('', .3)), top=('tank', 'tank', 'dish'), ac=.8, wires=12, pole='steel', tree=(('palm', 1),), trees=16, things=('crates', 'sacks', 'covered_car'), dirt=.7),
    # ---- Europe
    paris=dict(where='Paris: one stone, one cornice, a slate roof at 45 degrees; long balconies on the second and the fifth floor', road=11, walk=3.6, pave='flags', line=1, lot=(15, 20), deep=13, floors=(6, 6), g=4.4, u=3.1, wall=(('ashlar', 1),), paints=('#d3c8ae',), base=(0, 1), trim='#cfc4aa', frame='stone', cap=1, bay=2.3, win=(1.15, 2.2), grid=(2, 3), first=(('shop', .8), ('door', .2)), sign=.7, awn=.5, cloth=('#7c2a2a', '#7c2a2a'), balc=(('paris', 1),), roof='mansard', rooft='slate', top=('chimneys',), lamp='classic', every=22, tree=(('lobed', 1),), trees=8, things=('tables', 'bins', 'bollards'), dirt=.25),
    london_white=dict(where='a London terrace: gray brown brick, white ground floor, steps over an area', road=8, walk=2.6, line=0, near=1.8, lot=(6, 7), floors=(4, 4), g=3.5, u=3.2, wall=(('brick', 1),), paints=('#b8a488',), base=(3.6, 'white'), trim='#ece9e0', frame='', bay=2.1, win=(1.05, 2.0), grid=(2, 4), first=(('stoop', 1),), balc=(('french', .4), ('', .6)), roof='flat', top=('chimneys',), wood='#1f3b33', lamp='classic', every=25, tree=(('lobed', 1),), trees=12, things=('bins', 'pillar'), pots=.3, dirt=.3, hour=15),
    uk_brick=dict(where='a British terrace: red brick, two floors, a bay window, a gray sky', road=6.5, walk=1.8, line=0, near=1.0, yard='low', lot=(4.8, 5.4), floors=(2, 2), g=3.0, u=2.7, wall=(('brick', 1),), base=(0, 1), frame='white', trim='#e4dfd2', bay=2.3, win=(1.3, 1.5), grid=(2, 2), first=(('door', 1),), balc=(('', 1),), roof='side', rooft='slate', pitch=36, top=('chimneys',), wood='#7a2a2a', lamp='arm', pole='wood', wires=2, things=('bins', 'bins'), dirt=.4, hour=14),
    dutch_canal=dict(where='a Dutch canal street: narrow houses with stepped and bell gables, tall windows, a beam to hoist by', road=5, walk=1.6, ground='setts', pave='paving', line=0, lot=(5, 7.5), floors=(4, 4), g=3.8, u=3.0, wall=(('brick', .85), ('plaster', .15)), paints=('#5b4a42', '#d9d2c0', '#3f4746'), tone=('#8d6a58', '#6d5248', '#a07a64'), base=(.8, .55), frame='white', trim='#ece8dc', bay=1.75, win=(1.15, 2.1), grid=(2, 3), first=(('stoop', .5), ('shop', .5)), balc=(('', 1),), roof='step', rooft='clay', top=('hoist',), wood='#22352c', lamp='classic', every=18, tree=(('toothed', 1),), trees=8, things=('bikes', 'bikes', 'pots', 'bollards'), pots=.4, dirt=.25),
    german_half=dict(where='a half-timbered town: dark beams, white fields, floors that step forward', road=5.5, walk=1.4, ground='setts', pave='setts', line=0, lot=(7, 10), floors=(3, 4), g=3.0, u=2.7, paints=('#e9e1cc', '#e6d3a8', '#dfe0d3', '#e2c3a8'), base=(.6, .6), band=0, beams=1, bay=1.9, win=(.95, 1.15), grid=(2, 2), shut=.4, shutc='#4f6b52', first=(('door', .5), ('shop', .5)), balc=(('', 1),), roof='front', rooft='clay', pitch=54, wood='#4a3223', pots=1, lamp='classic', every=18, things=('pots', 'bench', 'tables'), dirt=.25),
    berlin_block=dict(where='a tenement street around 1890: 22 meters to the eaves, a wide walk of large slabs', road=10, walk=4.6, pave='flags', line=0, lot=(18, 22), deep=13, floors=(5, 5), g=4.2, u=3.8, paints=('#d2bd95', '#b9a68a', '#c98f74', '#cfc8b8', '#a9ad9a'), quoin=1, frame='stone', cap=2, bay=2.7, win=(1.2, 2.1), grid=(2, 3), first=(('shop', .6), ('door', .4)), sign=.4, awn=.3, balc=(('slab', .5), ('', .5)), roof='side', rooft='clay', pitch=32, lamp='classic', every=24, tree=(('lobed', 1),), trees=9, things=('bikes', 'tables', 'bins'), dirt=.35),
    pastel_square=dict(where='a town of central Europe: pastel fronts, white stucco, arcades round the square', road=7, walk=2.2, ground='setts', pave='setts', line=0, lot=(9, 13), floors=(3, 4), g=4.0, u=3.4, paints=('#e8d49a', '#dfb7a0', '#bcd0b8', '#ecdcc0', '#c9d3dc', '#e3c48b'), frame='white', trim='#f0ebdd', quoin=1, cap=2, bay=2.4, win=(1.1, 1.8), grid=(2, 3), first=(('arcade', .5), ('shop', .3), ('door', .2)), awn=.2, balc=(('', 1),), roof='side', rooft='clay', pitch=40, lamp='classic', every=18, things=('tables', 'bench', 'pots'), dirt=.2),
    italy_old=dict(where='an Italian old town: ocher and rose, green shutters, flags of dark stone, laundry', road=4.5, walk=0, curb=0, ground='flags', line=0, lot=(7, 11), floors=(4, 5), g=4.0, u=3.3, paints=('#d2914f', '#d9a766', '#c67b56', '#dcb98a', '#cf9a78', '#d8c39a'), base=(.8, .74), frame='stone', bay=2.7, win=(1.05, 1.7), shut=1, shutc='#4a6350', first=(('shop', .5), ('gate', .5)), awn=.3, balc=(('iron', .25), ('', .75)), roof='side', rooft='clay', pitch=20, eave=.6, wash=.5, pots=.5, lamp='lantern', every=13, things=('tables', 'scooter', 'pots'), dirt=.55, hour=16.5),
    spain_white=dict(where='a white village of the south: iron window cages, flower pots on the wall, tiles', road=3.8, walk=.7, curb=.10, ground='setts', line=0, lot=(6, 9), floors=(2, 2), g=3.3, u=2.9, paints=('#f1eee6', '#eeeae0'), base=(.9, 'gray'), band=0, bay=2.9, win=(1.0, 1.4), bars=1, frame='', first=(('door', 1),), balc=(('iron', .4), ('', .6)), roof='side', rooft='clay', pitch=20, eave=.4, wood='#5d3b26', pots=1, lamp='lantern', every=13, things=('pots', 'pots', 'chairs'), dirt=.2, hour=13.5),
    spain_city=dict(where='a Spanish city street: glazed bays, iron balconies, blinds', road=9, walk=3.2, pave='flags', line=1, lot=(12, 17), deep=14, floors=(5, 6), g=4.4, u=3.3, paints=('#dcc79c', '#d6ab82', '#c9b89c', '#e2d6bd'), frame='stone', cap=1, bay=2.7, win=(1.1, 2.2), shut=.3, shutc='#5c5140', first=(('shop', 1),), sign=.7, awn=.4, balc=(('iron', .6), ('closed', .4)), roof='flat', top=('stairs', 'dish'), ac=.2, lamp='classic', tree=(('lobed', 1),), trees=8, things=('scooter', 'tables', 'bins'), dirt=.35),
    portugal_tile=dict(where='a Portuguese slope: glazed tiles, iron balconies, a walk of small black and white stones', road=6, walk=1.6, pave='mosaic', ground='setts', line=0, lot=(6, 10), floors=(3, 5), g=3.7, u=3.1, wall=(('glazed', .45), ('plaster', .55)), paints=('#e5c15e', '#e6b6a0', '#efe9da', '#b7cfd8', '#c8d3b4'), frame='stone', trim='#d6cfbe', bay=2.1, win=(1.0, 2.0), grid=(2, 3), first=(('door', .6), ('shop', .4)), balc=(('iron', .6), ('', .4)), roof='side', rooft='clay', pitch=24, wood='#375a45', wash=.4, wires=2, lamp='lantern', every=16, things=('tables', 'pots'), dirt=.4),
    greek_island=dict(where='an island lane: white cubes, blue doors, joints of the ground drawn in white', road=2.8, walk=0, curb=0, ground='flags', line=0, lot=(5, 8), floors=(1, 2), g=3.1, u=2.8, paints=('#f4f2ec',), base=(0, 1), band=0, bay=2.8, win=(.8, 1.1), shut=.7, shutc='#2d68a8', wood='#2d68a8', first=(('door', 1),), balc=(('slab', .3), ('', .7)), roof='flat', pots=1, tree=(('vine', 1),), trees=10, lamp='', things=('pots', 'chairs', 'cat_bowl'), dirt=.12, hour=11.5),
    greek_city=dict(where='a Greek city: every floor a balcony, every balcony an awning', road=7, walk=1.8, line=0, lot=(12, 17), deep=14, floors=(5, 7), g=4.2, u=3.0, paints=('#dcd3be', '#d3c5a4', '#c9c5b8', '#e2dac8'), bay=3.2, win=(1.8, 2.1), first=(('shop', .7), ('door', .3)), sign=.7, awn=.3, balc=(('long', 1),), cloth=('#c9b48a', '#6f8a72', '#b86b4a'), top=('tank', 'dish', 'stairs'), ac=.6, wires=2, tree=(('small', 1),), trees=7, things=('scooter', 'scooter', 'bins'), dirt=.45),
    nordic_wood=dict(where='a wooden town of the north: painted boards, white corners, light nights', road=4.5, walk=1.0, ground='setts', pave='flags', line=0, lot=(8, 13), floors=(2, 2), g=2.9, u=2.7, wall=(('boards', 1),), paints=('#8f3528', '#e2dcc8', '#c99a3f', '#5f7480', '#e8e3d4'), base=(.45, 'gray'), frame='white', trim='#efebe0', quoin=2, bay=2.2, win=(1.0, 1.3), grid=(2, 3), first=(('door', 1),), balc=(('', 1),), roof='side', rooft='clay', pitch=42, lamp='classic', every=20, tree=(('small', 1),), trees=14, things=('bikes', 'pots', 'bench'), dirt=.2, hour=18),
    nordic_harbor=dict(where='a harbor row: tall narrow houses, strong colors, many small windows', road=6, walk=2.2, ground='setts', pave='flags', line=0, lot=(6, 8), floors=(4, 5), g=3.4, u=2.9, paints=('#c8553d', '#e0a93e', '#5f86a0', '#d9d0bc', '#9c3f33', '#6d8c72'), frame='white', trim='#efe9dc', bay=1.8, win=(1.0, 1.5), grid=(2, 3), first=(('shop', .6), ('door', .4)), awn=.4, balc=(('', 1),), roof='side', rooft='clay', pitch=46, lamp='classic', every=20, things=('tables', 'bikes', 'bench'), dirt=.25),
    alpine=dict(where='a mountain village: white below, dark wood above, wide eaves, flowers on every rail', road=6, walk=1.4, line=0, gap=4, lot=(10, 13), deep=12, floors=(3, 3), g=3.0, u=2.7, paints=('#ece6d6', '#e8dfc8'), upper='boards', upperc='#5f3f28', base=(.6, .7), bay=2.3, win=(1.1, 1.2), grid=(2, 2), shut=.8, shutc='#6e3b2a', first=(('door', 1),), balc=(('wood', 1),), roof='front', rooft='slate', pitch=24, eave=1.3, wood='#6a4527', pots=1, lamp='arm', things=('bench', 'pots', 'logs'), dirt=.15),
    panel_block=dict(where='rows of panel houses: five or nine floors, wide yards, birches, glazed balconies', road=7, walk=1.8, line=0, near=7, yard='grass', gap=9, lot=(40, 54), deep=12, floors=(5, 5), g=2.9, u=2.8, wall=(('concrete', .6), ('plaster', .4)), paints=('#cfc8b8', '#c9bd9c', '#b7bdb8', '#d3b9a2'), panel=1, bay=3.2, win=(1.5, 1.4), first=(('door', 1),), balc=(('closed', .35), ('slab', .3), ('', .35)), roof='flat', ac=.12, wires=1, pole='concrete', tree=(('small', .6), ('toothed', .4)), trees=7, things=('bench', 'bins', 'swing'), dirt=.55),
    balkan=dict(where='a Balkan bazaar street: stone below, white above, broad eaves, small wooden shops', road=5, walk=1.0, ground='setts', pave='setts', line=0, lot=(6, 9), floors=(2, 2), g=3.1, u=2.9, paints=('#eee8d8', '#e6ddc6'), base=(1.0, .7), bay=1.9, win=(.95, 1.4), grid=(2, 2), frame='wood', first=(('shop', .8), ('door', .2)), awn=.1, balc=(('bay', .6), ('', .4)), roof='hip', rooft='clay', pitch=24, eave=.9, wood='#4f3524', lamp='classic', every=20, things=('stools', 'crates', 'pots'), dirt=.35),
    russia_old=dict(where='an old northern street: pale yellow and white plaster, low houses, broad snow gutters', road=9, walk=2.6, line=0, lot=(14, 22), floors=(2, 4), g=3.8, u=3.5, paints=('#e3c98d', '#d9b9a0', '#c5cfb8', '#e0dccf', '#b9c8d3'), frame='white', trim='#efebdf', cap=2, quoin=1, bay=2.3, win=(1.05, 1.9), grid=(2, 3), first=(('shop', .4), ('door', .6)), balc=(('', 1),), roof='hip', rooft='sheet', pitch=20, pipes=1, lamp='classic', things=('bench', 'bins'), dirt=.45),
    irish_shops=dict(where='a small town of Ireland: every house another color, wooden shop fronts with painted names', road=9, walk=2.2, line=1, lot=(6, 9), floors=(2, 3), g=3.4, u=2.9, paints=('#c8533f', '#e2bb4f', '#4f7f8c', '#dfd7c4', '#6d8f5a', '#b98aa0', '#e8e2d2'), frame='white', trim='#efeadd', quoin=1, bay=2.4, win=(1.1, 1.6), grid=(2, 2), first=(('shop', .8), ('door', .2)), sign=1, balc=(('', 1),), roof='side', rooft='slate', pitch=38, top=('chimneys',), lamp='classic', pots=.6, wires=2, pole='wood', things=('bench', 'pots', 'bins'), dirt=.35, hour=14),
    # ---- Americas
    us_main=dict(where='an American main street: brick blocks, big shop windows, a cornice, cars at an angle', road=15, walk=3.6, pave='flags', line=1, lot=(8, 14), deep=18, floors=(2, 3), g=4.8, u=4.0, wall=(('brick', .85), ('plaster', .15)), paints=('#cbbfa4', '#8f9a92'), base=(0, 1), trim='#d3c8b0', frame='stone', cap=2, bay=2.1, win=(1.0, 2.0), arch=.4, grid=(1, 2), first=(('shop', 1),), sign=1, awn=.6, cloth=('#2f4f3f', '#2f4f3f'), balc=(('', 1),), roof='flat', lamp='classic', every=18, tree=(('toothed', 1),), trees=12, things=('hydrant', 'bench', 'bins'), dirt=.3),
    us_brownstone=dict(where='a New York side street: brown stone, high stoops, iron, trees that touch', road=9, walk=4, pave='flags', line=0, near=2.0, lot=(6, 6.6), floors=(4, 4), g=3.6, u=3.3, wall=(('ashlar', .6), ('brick', .4)), tone=('#8a6250', '#7d5748', '#96705c'), base=(1.0, .8), trim='#7a5646', frame='stone', cap=2, bay=2.0, win=(1.05, 2.0), grid=(1, 2), first=(('stoop', 1),), balc=(('', 1),), roof='flat', wood='#3a2318', cornice='#4a352a', ac=.3, lamp='classic', every=26, tree=(('toothed', 1),), trees=8, things=('bags', 'bins', 'hydrant', 'pots'), dirt=.4),
    us_suburb=dict(where='an American suburb: lawns without fences, porches, garages, one tree a house', road=8.5, walk=1.4, pave='concrete', line=0, near=7.5, yard='lawn', gap=6, lot=(14, 17), deep=10, floors=(1, 2), g=2.8, u=2.7, wall=(('boards', .8), ('brick', .2)), paints=('#dcd8ca', '#b9c3c4', '#cdbf9f', '#9fae9a', '#e6e2d6'), base=(.4, 'gray'), frame='white', trim='#eeebe2', quoin=2, bay=2.6, win=(1.2, 1.4), grid=(2, 2), shut=.3, shutc='#2f3d46', first=(('garage', 1),), balc=(('', .5), ('veranda', .5)), roof='side', rooft='slate', pitch=30, eave=.5, lamp='arm', pole='wood', wires=3, every=38, tree=(('lobed', .6), ('toothed', .4)), trees=16, things=('hydrant', 'mailbox', 'bins'), dirt=.15),
    mexico_color=dict(where='a Mexican colonial town: one floor, strong colors, a darker foot, iron cages', road=6.5, walk=1.4, curb=.2, ground='setts', line=0, lot=(8, 13), floors=(1, 2), g=4.2, u=3.4, paints=('#c8503a', '#e2a83c', '#3f7f9c', '#d98a5c', '#b8475f', '#e9e0c8', '#6b9a78'), base=(1.0, .55), band=1, frame='paint', trim='#efe6d0', bay=2.9, win=(1.1, 2.1), bars=1, first=(('door', .7), ('shop', .3)), sign=.2, balc=(('', .7), ('french', .3)), roof='flat', wires=4, pole='wood', lamp='lantern', every=16, wood='#5a3823', things=('cart', 'pots', 'bench'), dirt=.4, hour=16.5),
    caribbean_wood=dict(where='a Caribbean town: wooden houses in pastel, verandas with fretwork, iron roofs', road=6, walk=1.3, line=0, near=1.0, gap=1.6, lot=(7, 10), deep=9, floors=(1, 2), g=3.1, u=2.9, wall=(('boards', 1),), paints=('#8cc3b8', '#f0c96a', '#e99a86', '#a9c8e0', '#f0ead8', '#c9a7c9'), base=(.4, 'gray'), frame='white', trim='#f3efe4', bay=2.1, win=(.95, 1.6), shut=.9, shutc='#e9e4d6', first=(('door', 1),), balc=(('veranda', .8), ('', .2)), roof='hip', rooft='sheet', pitch=32, eave=.4, wires=4, pole='wood', tree=(('palm', .7), ('broad', .3)), trees=13, things=('chairs', 'crates', 'pots'), dirt=.35),
    cartagena=dict(where='a walled Caribbean port: long wooden balconies full of flowers', road=4.8, walk=1.2, line=0, lot=(9, 14), floors=(2, 2), g=4.4, u=3.8, paints=('#e3a53b', '#c9604a', '#3f7fa3', '#efe8d6', '#d98f79', '#dcbf6a'), base=(.9, .7), trim='#f0e9d8', frame='white', bay=2.6, win=(1.1, 2.3), grid=(2, 3), first=(('gate', .6), ('door', .4)), bars=.8, balc=(('wood', .9), ('', .1)), roof='side', rooft='clay', pitch=24, eave=.7, wood='#5a3a24', pots=1, tree=(('vine', 1),), trees=9, lamp='lantern', every=13, things=('cart', 'pots'), dirt=.35),
    andes_white=dict(where='a town in the Andes: white walls on old stone, blue balconies, thick tiles', road=4.2, walk=.8, curb=.12, ground='setts', line=0, lot=(8, 13), floors=(2, 2), g=3.6, u=3.1, paints=('#ece6d8', '#e7dfcc'), base=(1.5, 'stone'), bay=2.8, win=(1.0, 1.6), first=(('gate', .5), ('shop', .5)), balc=(('box', .4), ('french', .3), ('', .3)), wood='#2f5f8c', roof='side', rooft='clay', pitch=28, eave=.8, lamp='lantern', every=15, wires=1, things=('sacks', 'pots', 'bench'), dirt=.4),
    brazil_colonial=dict(where='a gold town of Brazil: white walls, window frames each in its color, big stones', road=5, walk=1.0, ground='setts', pave='flags', line=0, lot=(7, 10), floors=(1, 2), g=3.7, u=3.3, paints=('#f0ebde', '#efe9da'), base=(.7, .7), frame='color', colors=('#2f6ea0', '#c39a2f', '#8a3b30', '#3f7a55'), bay=2.2, win=(1.0, 1.9), arch=.3, grid=(2, 4), first=(('door', .8), ('shop', .2)), balc=(('french', .4), ('', .6)), roof='side', rooft='clay', pitch=26, eave=.7, lamp='lantern', every=15, tree=(('palm', 1),), trees=20, things=('pots', 'bench'), dirt=.35),
    hill_brick=dict(where='a self-built hill quarter of Latin America: hollow brick, blue tanks, stairs, wires', road=3.0, walk=0, curb=0, ground='concrete', line=0, lot=(5, 7), deep=8, floors=(2, 4), g=2.9, u=2.7, wall=(('brick', .6), ('plaster', .4)), paints=('#e0a24a', '#6fa8b8', '#c96a54', '#9dbb7f', '#d9cfba'), band=2, base=(0, 1), bay=2.4, win=(1.1, 1.1), bars=.7, first=(('door', .7), ('shop', .3)), sign=.3, balc=(('slab', .5), ('', .5)), roof='open', top=('bluetank', 'bluetank', 'dish'), ac=.15, wash=.7, wires=10, pole='concrete', lamp='', pots=.3, things=('bricks', 'chairs', 'crates', 'bags'), dirt=.65),
    plata=dict(where='a city of the Rio de la Plata: French fronts beside modern ones, plane trees meeting overhead', road=9, walk=3.0, pave='flags', line=0, lot=(9, 14), deep=14, floors=(3, 9), g=4.2, u=3.2, paints=('#d8ccb0', '#cfc3ab', '#c7b28c', '#dcd6c6'), frame='stone', cap=1, bay=2.7, win=(1.3, 2.2), shut=.4, shutc='#6a5a42', first=(('shop', .5), ('door', .3), ('garage', .2)), sign=.5, awn=.2, balc=(('iron', .5), ('slab', .3), ('', .2)), top=('tank', 'stairs'), ac=.4, lamp='arm', wires=3, tree=(('lobed', 1),), trees=7, things=('bins', 'tables', 'kiosk'), dirt=.4),
    latin_block=dict(where='an everyday street of a Latin city: two floors, a grille on everything, a shop in the garage', road=7.5, walk=1.6, pave='concrete', paint_curb='y', line=0, lot=(7, 11), floors=(2, 3), g=3.2, u=2.9, paints=('#d9a05c', '#8fb0a8', '#d3c6a8', '#c4705a', '#e0d8c4', '#9a8fb0'), bay=2.8, win=(1.5, 1.3), bars=1, first=(('garage', .5), ('shop', .5)), sign=.7, awn=.2, balc=(('slab', .4), ('', .6)), roof='open', top=('tank', 'bluetank', 'dish'), wash=.2, wires=9, pole='concrete', tree=(('broad', 1),), trees=16, things=('crates', 'cart', 'bags', 'covered_car'), dirt=.6),
    # ---- Asia
    japan_lane=dict(where='a lane between Japanese houses: no walk, a white line, block walls, poles, plants in pots', road=4.4, walk=0, curb=0, line=0, side=1, near=1.2, yard='block', gap=.7, lot=(7, 10), deep=9, floors=(2, 2), g=2.8, u=2.7, wall=(('plaster', .6), ('boards', .4)), paints=('#d9d3c4', '#c4baa4', '#a99f90', '#e3dfd4', '#8f8a80'), base=(.35, 'gray'), bay=2.6, win=(1.6, 1.1), first=(('garage', .35), ('door', .65)), balc=(('slab', .4), ('', .6)), roof='hip', rooft='slate', pitch=26, eave=.6, ac=.6, wash=.35, wires=8, pole='concrete', lamp='pole', every=26, pots=.8, tree=(('small', 1),), trees=10, things=('vending', 'pots', 'bikes', 'pots'), dirt=.2, hour=15.5),
    japan_shops=dict(where='a Japanese shopping lane: signs one above the other, lanterns, half curtains', road=5, walk=0, curb=0, line=0, side=1, lot=(4.5, 7), floors=(2, 4), g=3.1, u=2.8, wall=(('plaster', .7), ('boards', .3)), paints=('#cfc7b4', '#8a7f70', '#b9b2a2', '#5f554a'), bay=2.2, win=(1.5, 1.1), first=(('shop', 1),), sign=1, upsign=1, awn=.6, cloth=('#2f3f63', '#8c2f2a', '#d9cdb4', '#3f5a45'), balc=(('', 1),), roof='flat', ac=.7, wires=8, pole='concrete', lamp='pole', every=22, things=('vending', 'bikes', 'crates', 'lanterns'), dirt=.35, hour=17),
    korea_alley=dict(where='a Korean alley: red brick houses of three floors, green roofs, outside stairs', road=5, walk=0, curb=0, line=0, side=1, near=.6, yard='wall', gap=.8, lot=(9, 13), deep=11, floors=(3, 4), g=2.8, u=2.8, wall=(('brick', .8), ('ashlar', .2)), tone=('#a8634e', '#9a5a48', '#b57a62'), base=(.8, .8), bay=2.8, win=(1.7, 1.3), first=(('door', .6), ('garage', .4)), balc=(('closed', .3), ('slab', .3), ('', .4)), roof='flat', roofc='#4f8a63', top=('tank', 'bluetank', 'stairs'), ac=.5, wires=9, pole='concrete', lamp='pole', every=28, things=('pots', 'scooter', 'bags', 'jars'), dirt=.35),
    china_hutong=dict(where='a gray lane of Beijing: courtyards behind blind walls, red gates, gray tiles, scholar trees', road=5.5, walk=0, curb=0, line=0, lot=(10, 16), floors=(1, 1), g=3.6, wall=(('brick', 1),), tone=('#77746f', '#6d6a66', '#827e78'), base=(0, 1), band=0, bay=5.0, win=(1.1, .8), first=(('gate', 1),), wood='#8a2f26', roof='side', rooft='clay', roofc='#5c5e60', pitch=30, eave=.45, ac=.4, wires=4, pole='wood', lamp='pole', every=30, tree=(('feather', 1),), trees=11, things=('bikes', 'stools', 'lanterns', 'pots'), dirt=.4, hour=16),
    south_arcade=dict(where='a South China street of arcades: shops under columns, three floors above, washed colors', road=10, walk=.6, line=1, lot=(4.2, 6), deep=14, floors=(3, 4), g=4.3, u=3.5, paints=('#d8c69e', '#c7a98c', '#c9cdb8', '#e0d6c0', '#b9b2a0'), frame='stone', cap=2, bay=1.7, win=(.95, 1.8), grid=(2, 3), arch=.3, first=(('arcade', 1),), sign=1, balc=(('', .8), ('iron', .2)), roof='flat', ac=.4, wash=.3, wires=3, things=('scooter', 'crates', 'stools', 'sacks'), dirt=.6),
    hongkong=dict(where='a dense tropical city: signs over the road, window machines, bamboo, towers behind', road=9, walk=2.4, pave='paving', line=1, lot=(9, 14), deep=14, floors=(8, 12), g=4.6, u=3.0, paints=('#c9bfa6', '#b7c0b4', '#d3b7a0', '#a9aca8', '#d6cdb8'), bay=2.2, win=(1.5, 1.4), first=(('shop', 1),), sign=1, upsign=2, awn=.3, balc=(('closed', .4), ('', .6)), roof='flat', top=('stairs', 'tank'), ac=1.0, wash=.4, lamp='arm', things=('crates', 'bags', 'bins', 'cart'), dirt=.6, hour=13),
    vietnam_tube=dict(where='tube houses: four meters wide, five floors high, every balcony a garden', road=7, walk=2.4, pave='paving', paint_curb='', line=0, lot=(3.8, 4.8), deep=15, floors=(3, 6), g=3.7, u=3.2, paints=('#e6cf8c', '#d9b25a', '#cfd8c4', '#e3b9a0', '#b9cdd4', '#ece4d0'), frame='white', trim='#efe9da', cap=1, bay=4.0, win=(2.3, 2.1), grid=(4, 2), first=(('shop', 1),), sign=1, awn=.7, balc=(('iron', .7), ('slab', .3)), roof='flat', top=('bluetank', 'steeltank'), ac=.4, wash=.3, pots=1, wires=14, pole='concrete', tree=(('broad', 1),), trees=9, things=('stools', 'scooter', 'scooter', 'crates', 'pots'), dirt=.45),
    shophouse=dict(where='a straits street: covered walks, louvered shutters in threes, stucco and glazed tiles', road=8, walk=.5, line=0, lot=(4.8, 6), deep=16, floors=(2, 3), g=4.0, u=3.8, paints=('#7fb5b0', '#e6b9a8', '#e8cf8a', '#a9c4a0', '#dfe0d6', '#b7a6cc', '#d98f7a'), frame='white', trim='#f1ecdf', cap=2, bay=1.65, win=(.95, 2.3), arch=.35, shut=1, shutc='#3f7a70', first=(('arcade', 1),), sign=.4, tilefoot='glazed', balc=(('', 1),), roof='side', rooft='clay', pitch=28, eave=.3, ac=.15, tree=(('palm', .5), ('broad', .5)), trees=15, things=('bikes', 'pots', 'scooter', 'jars'), dirt=.3),
    thai_row=dict(where='a Thai shop row: concrete, folding iron gates, wires as thick as an arm', road=9, walk=2.2, pave='paving', paint_curb='bw', line=1, lot=(4, 4.4), deep=13, floors=(3, 4), g=4.0, u=3.3, paints=('#d6d0c2', '#c9c4b4', '#dcc9a4', '#b9c3c0'), bay=2.0, win=(1.6, 1.6), bars=.8, first=(('shop', 1),), sign=1, awn=.7, cloth=('#3f6f9c', '#d9d4c6', '#c98a3c'), balc=(('slab', .5), ('', .5)), roof='flat', top=('steeltank', 'dish'), ac=.8, wash=.2, wires=20, pole='concrete', tree=(('broad', 1),), trees=14, things=('cart', 'stools', 'scooter', 'crates', 'pots'), dirt=.6),
    kampung=dict(where='a village street of the islands: tiled hip roofs, porches, painted low walls, banana and palm', road=5, walk=.8, paint_curb='bw', line=0, near=3, yard='low', gap=3, lot=(8, 11), deep=9, floors=(1, 1), g=3.1, paints=('#e8dcc0', '#8fc0ae', '#e3b48c', '#d9d9cc', '#a9bfd6'), base=(.6, .6), frame='white', bay=2.6, win=(1.3, 1.4), grid=(2, 2), bars=.3, first=(('door', 1),), balc=(('veranda', 1),), roof='hip', rooft='clay', pitch=34, eave=.8, wires=5, pole='concrete', tree=(('palm', .6), ('broad', .4)), trees=8, things=('scooter', 'pots', 'pots', 'chairs'), dirt=.45),
    philippines=dict(where='a town street of the Philippines: concrete below, wood above, a small shop behind a grille', road=6.5, walk=1.0, paint_curb='', line=0, lot=(6, 9), floors=(2, 2), g=3.1, u=2.8, paints=('#d8cfb8', '#9fb9b0', '#d9a987', '#c9c9bd'), upper='boards', upperc='#8a7355', bay=2.4, win=(1.6, 1.2), grid=(3, 2), bars=.9, first=(('shop', .5), ('door', .5)), sign=.7, awn=.4, balc=(('', 1),), roof='hip', rooft='sheet', pitch=24, eave=.7, ac=.2, wash=.6, wires=12, pole='concrete', tree=(('palm', .5), ('broad', .5)), trees=12, things=('trike', 'crates', 'chairs', 'pots', 'bags'), dirt=.6),
    india_bazaar=dict(where='an Indian bazaar: old carved fronts behind signs, cables, sheets of shade', road=5.5, walk=.8, curb=.16, paint_curb='yb', line=0, lot=(4, 7), floors=(2, 4), g=3.4, u=3.0, paints=('#d9b45c', '#8fb8b0', '#d98f6a', '#cfc6ae', '#7fa0c0', '#e0c0a8'), base=(.8, .66), frame='paint', bay=1.9, win=(.9, 1.6), arch=.35, shut=.5, shutc='#3f7a6a', first=(('shop', 1),), sign=1, upsign=1, awn=.9, cloth=('#2f5f8c', '#c9702f', '#d9cdb4', '#8c2f3a'), balc=(('iron', .35), ('slab', .25), ('', .4)), roof='flat', top=('blacktank', 'blacktank', 'dish'), ac=.35, wash=.4, wires=18, pole='steel', things=('cart', 'sacks', 'scooter', 'crates', 'stools', 'jars'), dirt=.85, hour=15),
    india_haveli=dict(where='a desert town of Rajasthan: one color for a whole town, carved bays, high steps', road=4.2, walk=0, curb=0, ground='flags', line=0, lot=(5, 9), floors=(2, 4), g=3.6, u=3.1, wall=(('plaster', .7), ('ashlar', .3)), paints=('#6f9fd0', '#8fb4d9', '#d98a72', '#a9c4de'), base=(.6, .8), frame='white', trim='#e9e2d0', bay=2.2, win=(.9, 1.5), arch=.8, first=(('stoop', .7), ('shop', .3)), balc=(('jharokha', .6), ('', .4)), roof='flat', top=('blacktank', 'stairs'), wires=6, wood='#4a3a5a', lamp='', things=('scooter', 'jars', 'pots', 'sacks'), dirt=.5),
    india_colony=dict(where='an Indian city colony: three floors, a gate, a car port, tanks, a neem tree', road=7, walk=1.4, pave='paving', paint_curb='yb', line=0, near=1.8, yard='low', gap=1, lot=(9, 13), deep=13, floors=(3, 4), g=3.0, u=3.0, paints=('#e2d4b4', '#d9b98f', '#c9c4b4', '#d6a890', '#b9c4b0'), bay=3.0, win=(1.5, 1.4), bars=.9, first=(('garage', .7), ('door', .3)), balc=(('iron', .3), ('slab', .6), ('', .1)), roof='flat', top=('blacktank', 'blacktank', 'stairs'), ac=.5, wash=.35, wires=8, pole='steel', tree=(('feather', .5), ('broad', .5)), trees=9, things=('scooter', 'covered_car', 'pots', 'cart'), dirt=.6),
    kerala=dict(where='the green south of India: tiled roofs, red floors, laterite walls, palms over everything', road=5.5, walk=0, curb=0, line=0, near=3, yard='low', gap=4, lot=(9, 13), deep=10, floors=(1, 2), g=3.1, u=2.8, paints=('#e9e2cd', '#d9e0c8', '#e6c9a0'), base=(.5, .55), bay=2.5, win=(1.2, 1.3), grid=(3, 1), bars=.6, first=(('door', 1),), balc=(('veranda', 1),), roof='hip', rooft='clay', pitch=34, eave=.9, wood='#5f3b24', wires=4, pole='concrete', tree=(('palm', .8), ('broad', .2)), trees=6, things=('pots', 'scooter', 'jars'), dirt=.5),
    nepal=dict(where='a town of the Kathmandu valley: dark red brick, carved windows, struts under deep eaves', road=4.5, walk=0, curb=0, ground='flags', line=0, lot=(5, 8), floors=(3, 4), g=2.8, u=2.5, wall=(('brick', 1),), tone=('#96543f', '#8a4c3a', '#a0604a'), base=(0, 1), band=0, bay=2.1, win=(1.0, 1.2), frame='wood', first=(('shop', .7), ('door', .3)), balc=(('box', .35), ('', .65)), roof='side', rooft='clay', roofc='#7d6a58', pitch=30, eave=1.1, wood='#3f2a1c', wires=8, pole='steel', lamp='', things=('jars', 'sacks', 'scooter', 'pots'), dirt=.6),
    pakistan=dict(where='an old Punjabi street: brick, wooden bays, painted shutters, motor carts', road=6, walk=.8, paint_curb='yb', line=0, lot=(5, 8), floors=(3, 4), g=3.5, u=3.1, wall=(('brick', .5), ('plaster', .5)), paints=('#d8c08c', '#a9bfae', '#d9a88c', '#cfc6b2'), base=(.6, .8), bay=2.2, win=(1.0, 1.7), arch=.4, shut=.6, shutc='#3f6f66', first=(('shop', .9), ('gate', .1)), sign=1, upsign=1, awn=.7, balc=(('bay', .4), ('iron', .3), ('', .3)), roof='flat', top=('tank', 'dish', 'stairs'), ac=.4, wash=.4, wires=16, pole='steel', wood='#5a4030', things=('tuktuk', 'cart', 'sacks', 'crates', 'stools'), dirt=.85),
    central_asia=dict(where='an old town of the silk road: straw and mud, carved poplar doors, mulberry trees', road=5, walk=0, curb=0, ground='earth', line=0, lot=(9, 15), floors=(1, 2), g=3.6, u=3.0, wall=(('mud', .8), ('brick', .2)), base=(.4, .85), band=0, bay=3.6, win=(.9, 1.2), grid=(2, 3), first=(('gate', 1),), wood='#7a5a3c', balc=(('', 1),), roof='mudtop', wires=2, pole='wood', tree=(('broad', 1),), trees=11, things=('jars', 'bench', 'sacks'), lamp='', dirt=.45),
    himalaya=dict(where='a mountain town: white battered walls, black window frames, prayer flags, painted beams', road=5, walk=.8, ground='flags', line=0, lot=(8, 12), floors=(2, 3), g=3.0, u=2.8, paints=('#ebe6da', '#e5dece'), base=(.8, 'stone'), frame='black', bay=2.4, win=(1.1, 1.4), grid=(3, 2), first=(('shop', .6), ('door', .4)), balc=(('bay', .4), ('', .6)), roof='flat', top=('flags', 'straw'), wood='#7a3a24', wires=3, pole='wood', lamp='', things=('sacks', 'logs', 'jars'), dirt=.35, hour=11),
    # ---- Africa south of the Sahara
    swahili_stone=dict(where='a stone town on the Indian Ocean: coral walls, benches along them, great carved doors', road=3.0, walk=0, curb=0, ground='concrete', line=0, lot=(7, 12), floors=(2, 4), g=3.8, u=3.5, paints=('#e3dcc8', '#d9cfb6', '#cfc8b4', '#e6d3b0'), base=(.0, 1), band=0, bench=1, bay=2.9, win=(1.0, 1.7), shut=.7, shutc='#6f8f86', first=(('gate', .7), ('shop', .3)), balc=(('wood', .3), ('', .7)), wood='#4f3320', roof='hip', rooft='sheet', pitch=22, top=('dish',), wires=5, lamp='', things=('jars', 'sacks', 'scooter', 'crates'), dirt=.8, hour=14),
    sahel_mud=dict(where='a town at the edge of the desert: smooth earth, buttresses, beams that stick out', road=5, walk=0, curb=0, ground='earth', line=0, lot=(8, 13), floors=(1, 2), g=3.4, u=3.0, wall=(('mud', 1),), base=(0, 1), band=0, bay=3.4, win=(.6, .8), grid=(1, 1), first=(('door', 1),), wood='#5f4a34', ribs=1, roof='mudtop', top=('beams',), pole='', things=('jars', 'sacks', 'cart', 'bench'), lamp='', tree=(('feather', 1),), trees=20, dirt=.35),
    west_africa=dict(where='a town on the Gulf of Guinea: block houses, rust red iron roofs, open drains, umbrellas', road=6.5, walk=1.2, curb=.1, ground='asphalt', pave='earth', line=0, near=1.6, gap=1.5, lot=(9, 13), deep=11, floors=(1, 2), g=3.2, u=3.0, paints=('#d9c79c', '#e0b05c', '#9fb9a4', '#d79a78', '#dcd8ca'), base=(.8, .55), bay=2.8, win=(1.3, 1.2), grid=(2, 1), bars=.9, first=(('shop', .6), ('door', .4)), sign=.8, awn=.6, cloth=('#c9702f', '#2f6f8c', '#d9b53c', '#3f7a4a'), balc=(('veranda', .5), ('', .5)), roof='hip', rooft='sheet', rust=1, pitch=20, eave=.7, top=('blacktank',), wires=7, pole='wood', tree=(('palm', .5), ('broad', .5)), trees=14, things=('umbrella', 'crates', 'jars', 'stools', 'sacks', 'cart'), dirt=.75, hour=15),
    east_africa=dict(where='a town of the East African highlands: red earth beside the tar, painted shop walls, iron roofs', road=6.5, walk=2.0, curb=0, pave='earth', earthc='#a8603f', line=0, gap=.6, lot=(6, 10), deep=9, floors=(1, 2), g=3.2, u=3.0, paints=('#3f8f5a', '#c9483a', '#e0b84c', '#4f86b0', '#ddd6c4', '#d98f5c'), base=(.7, .6), bay=2.4, win=(1.1, 1.2), bars=1, first=(('shop', .9), ('door', .1)), sign=1, balc=(('veranda', .6), ('', .4)), roof='side', rooft='sheet', pitch=14, eave=.5, wires=4, pole='wood', tree=(('feather', .5), ('broad', .5)), trees=16, things=('crates', 'sacks', 'bikes', 'stools', 'umbrella', 'jars'), lamp='', dirt=.6),
    cape_color=dict(where='a row of the Cape: low flat fronts, each in another strong color, a raised stoop', road=6, walk=1.6, ground='setts', line=0, lot=(6, 9), floors=(1, 2), g=3.7, u=3.2, paints=('#e2583f', '#3f9fb0', '#e6b43c', '#7fb35a', '#d977a0', '#f0ead9', '#7a6fb0'), base=(.5, 'white'), trim='#f2ede1', frame='white', cap=1, bay=2.5, win=(1.1, 1.6), grid=(2, 4), first=(('door', 1),), lift=.35, balc=(('', 1),), roof='flat', wires=2, pole='wood', lamp='arm', things=('bench', 'pots'), dirt=.2, hour=15.5),
    highland_brick=dict(where='a highland town of Madagascar: tall thin brick houses, steep roofs, wooden galleries', road=5.5, walk=1.0, ground='setts', line=0, gap=.8, lot=(6, 9), deep=8, floors=(2, 3), g=3.0, u=2.8, wall=(('brick', .7), ('plaster', .3)), paints=('#d9a877', '#c98a6a', '#e3cfa4'), bay=2.3, win=(.95, 1.4), shut=.7, shutc='#5a6f7a', first=(('door', .5), ('shop', .5)), balc=(('wood', .6), ('', .4)), roof='side', rooft='clay', pitch=46, eave=.6, wood='#5f4630', wires=4, pole='wood', things=('sacks', 'crates', 'cart'), lamp='', dirt=.6),
    # ---- Oceania
    aus_terrace=dict(where='an Australian terrace: iron lace on two floors, a party wall with an urn', road=9, walk=2.4, line=0, near=2.2, yard='fence', lot=(5, 6), floors=(2, 2), g=3.7, u=3.4, paints=('#d9cba8', '#c7b39a', '#8fa0a4', '#e6dfce', '#b98a78'), frame='white', trim='#efe9da', cap=1, bay=2.3, win=(1.0, 2.1), grid=(2, 2), first=(('door', 1),), balc=(('lace', 1),), rail='#e9e4d8', roof='side', rooft='sheet', pitch=28, top=('chimneys',), lamp='arm', pole='wood', wires=4, tree=(('lobed', .6), ('feather', .4)), trees=10, things=('bins', 'pots', 'bikes'), dirt=.25),
    tropic_stilts=dict(where='the warm north of Australia and the islands: boards on posts, verandas all round, iron roofs', road=8, walk=1.6, pave='concrete', line=0, near=6, yard='lawn', gap=6, lot=(10, 13), deep=11, floors=(1, 1), g=3.1, lift=1.6, wall=(('boards', 1),), paints=('#e9e5d8', '#b9ccc4', '#dcc79c', '#a9b9c4'), base=(0, 1), frame='white', trim='#f0ece2', bay=2.2, win=(1.0, 1.6), grid=(2, 2), first=(('door', 1),), balc=(('veranda', 1),), roof='hip', rooft='sheet', pitch=30, eave=.7, lamp='arm', pole='wood', wires=4, tree=(('palm', .6), ('feather', .4)), trees=9, things=('mailbox', 'bins'), dirt=.2),
)
# code name side middle edge curb latitude styles. r, l: they drive on the right, on the left. y, w: yellow, white. bw, yb, rw, y: curbs often painted black and white, yellow and black, red and white, yellow.
LAND = {q[0]: dict(name=q[1].replace('_', ' '), side=q[2], middle=q[3], edge=q[4], curb=q[5].replace('-', ''), lat=int(q[6]), styles=tuple(q[7:])) for q in map(str.split, '''
EG Egypt r w w bw 30 egypt_old egypt_downtown egypt_brick egypt_district egypt_village egypt_nubia egypt_oasis egypt_port egypt_sea egypt_new
DZ Algeria r w w rw 36 french_white medina_white latin_block medina_ocher
LY Libya r w w bw 32 medina_white egypt_district gulf_villa
MA Morocco r w w rw 32 medina_ocher medina_blue french_white medina_white
TN Tunisia r w w rw 36 medina_white french_white egypt_oasis
SD Sudan r w w bw 15 sahel_mud egypt_village east_africa egypt_nubia
MR Mauritania r w w - 18 sahel_mud west_africa
SA Saudi_Arabia r w y yb 23 red_sea_coral gulf_villa egypt_village
AE United_Arab_Emirates r w y yb 25 gulf_villa hongkong
QA Qatar r w y yb 25 gulf_villa
KW Kuwait r w y yb 29 gulf_villa iraq_brick
BH Bahrain r w y yb 26 gulf_villa red_sea_coral
OM Oman r w y yb 23 gulf_villa egypt_village
YE Yemen r w w yb 15 yemen_tower egypt_village
IQ Iraq r w w yb 33 iraq_brick gulf_villa
IR Iran r w w yb 34 iran_lane iran_city
JO Jordan r w y bw 32 levant_stone
LB Lebanon r w w bw 34 levant_city levant_stone
SY Syria r w w bw 34 levant_stone levant_city istanbul_row
PS Palestine r w y rw 32 levant_stone medina_white
IL Israel r w y rw 32 levant_stone levant_city
TR Turkey r w w - 40 istanbul_row turkey_block balkan
CY Cyprus l w w - 35 greek_city spain_white levant_stone
FR France r w w - 47 paris german_half italy_old french_white
BE Belgium r w w - 51 dutch_canal pastel_square uk_brick
NL Netherlands r w w - 52 dutch_canal uk_brick
LU Luxembourg r w w - 50 pastel_square paris
DE Germany r w w - 51 german_half berlin_block pastel_square panel_block
AT Austria r w w - 48 pastel_square alpine berlin_block
CH Switzerland r w w - 47 alpine pastel_square german_half
LI Liechtenstein r w w - 47 alpine
GB United_Kingdom l w w - 52 uk_brick london_white irish_shops
IE Ireland l w y - 53 irish_shops uk_brick london_white
ES Spain r w w - 40 spain_city spain_white italy_old
PT Portugal r w w - 39 portugal_tile spain_white
AD Andorra r w w - 42 alpine spain_city
IT Italy r w w - 42 italy_old egypt_sea spain_white alpine
SM San_Marino r w w - 44 italy_old
VA Vatican_City r w w - 42 italy_old
MT Malta l w w bw 36 levant_stone italy_old
MC Monaco r w w - 44 french_white italy_old
GR Greece r w w - 38 greek_island greek_city balkan
AL Albania r w w - 41 balkan greek_city latin_block
MK North_Macedonia r w w - 42 balkan turkey_block
XK Kosovo r w w - 42 balkan turkey_block
BA Bosnia_and_Herzegovina r w w - 44 balkan pastel_square panel_block
ME Montenegro r w w - 42 italy_old balkan panel_block
HR Croatia r w w - 45 italy_old pastel_square
SI Slovenia r w w - 46 pastel_square alpine
RS Serbia r w w - 44 pastel_square turkey_block panel_block
BG Bulgaria r w w - 43 balkan panel_block pastel_square
RO Romania r w w - 45 pastel_square balkan panel_block
MD Moldova r w w - 47 russia_old panel_block
HU Hungary r w w - 47 berlin_block pastel_square panel_block
CZ Czechia r w w - 50 pastel_square berlin_block panel_block
SK Slovakia r w w - 48 pastel_square panel_block
PL Poland r w w - 52 pastel_square berlin_block panel_block
UA Ukraine r w w - 49 russia_old pastel_square panel_block
BY Belarus r w w - 53 panel_block russia_old
LT Lithuania r w w - 55 pastel_square nordic_wood panel_block
LV Latvia r w w - 57 berlin_block nordic_wood pastel_square panel_block
EE Estonia r w w - 59 pastel_square nordic_wood panel_block
RU Russia r w w - 56 russia_old panel_block berlin_block
FI Finland r y w - 61 nordic_wood berlin_block panel_block
SE Sweden r w w - 59 pastel_square nordic_wood nordic_harbor
NO Norway r y w - 60 nordic_wood nordic_harbor
DK Denmark r w w - 56 nordic_harbor german_half
IS Iceland r w w - 64 nordic_wood nordic_harbor
GE Georgia r w w - 42 balkan panel_block levant_city
AM Armenia r w w - 40 levant_stone panel_block
AZ Azerbaijan r w w - 40 levant_stone french_white panel_block
KZ Kazakhstan r w w - 43 panel_block russia_old
UZ Uzbekistan r w w bw 40 central_asia panel_block
TM Turkmenistan r w w bw 38 central_asia panel_block
KG Kyrgyzstan r w w - 42 panel_block central_asia
TJ Tajikistan r w w bw 38 central_asia panel_block
AF Afghanistan r w w yb 34 central_asia pakistan iran_lane
PK Pakistan l w y yb 31 pakistan india_colony central_asia
IN India l w w yb 24 india_bazaar india_haveli india_colony kerala
BD Bangladesh l w w yb 24 india_bazaar india_colony
LK Sri_Lanka l w w - 7 kerala shophouse
NP Nepal l w w yb 28 nepal himalaya india_colony
BT Bhutan l w w - 27 himalaya
MV Maldives l w w - 4 kampung vietnam_tube
CN China r y w - 35 china_hutong south_arcade hongkong panel_block
TW Taiwan r y w - 24 south_arcade korea_alley thai_row
HK Hong_Kong l w y - 22 hongkong south_arcade
MO Macau l w y - 22 south_arcade portugal_tile
MN Mongolia r w w - 48 panel_block himalaya
JP Japan l w w - 35 japan_lane japan_shops
KR South_Korea r y w - 37 korea_alley japan_shops
KP North_Korea r w w - 39 panel_block
VN Vietnam r y w - 16 vietnam_tube south_arcade french_white
LA Laos r y w rw 18 shophouse thai_row kampung
KH Cambodia r y w rw 12 shophouse vietnam_tube kampung
TH Thailand l y w bw 14 thai_row shophouse kampung
MM Myanmar r w w yb 20 shophouse french_white kampung
MY Malaysia l w w yb 3 shophouse kampung
SG Singapore l w y - 1 shophouse hongkong
BN Brunei l w w yb 5 kampung shophouse
ID Indonesia l w w bw 7 kampung shophouse
TL Timor_Leste l w w bw 9 kampung west_africa
PH Philippines r y w - 13 philippines cartagena latin_block
SN Senegal r w w rw 15 west_africa sahel_mud cartagena
GM Gambia r w w bw 13 west_africa
GW Guinea_Bissau r w w - 12 west_africa brazil_colonial
GN Guinea r w w rw 10 west_africa
SL Sierra_Leone r w w - 8 west_africa caribbean_wood
LR Liberia r y w - 6 west_africa caribbean_wood
CI Ivory_Coast r w w rw 7 west_africa latin_block
GH Ghana r w w bw 6 west_africa
TG Togo r w w rw 7 west_africa
BJ Benin r w w rw 7 west_africa vietnam_tube
NG Nigeria r w y bw 8 west_africa sahel_mud latin_block
NE Niger r w w rw 14 sahel_mud west_africa
ML Mali r w w rw 14 sahel_mud west_africa
BF Burkina_Faso r w w rw 12 sahel_mud west_africa
TD Chad r w w rw 12 sahel_mud west_africa
CM Cameroon r w w rw 5 west_africa east_africa
CF Central_African_Republic r w w - 5 east_africa west_africa
GA Gabon r w w - 1 west_africa
GQ Equatorial_Guinea r w w - 3 west_africa cartagena
CG Republic_of_the_Congo r w w rw 3 west_africa
CD Democratic_Republic_of_the_Congo r w w rw 3 west_africa east_africa
AO Angola r w w - 10 west_africa brazil_colonial latin_block
ST Sao_Tome_and_Principe r w w - 1 caribbean_wood brazil_colonial
CV Cabo_Verde r w w - 16 brazil_colonial cape_color
KE Kenya l w y yb 1 east_africa swahili_stone
TZ Tanzania l w w - 6 swahili_stone east_africa
UG Uganda l w w bw 1 east_africa
RW Rwanda r w w yb 2 east_africa
BI Burundi r w w - 3 east_africa
ET Ethiopia r w w yb 9 east_africa egypt_oasis
ER Eritrea r w w - 15 egypt_sea red_sea_coral
DJ Djibouti r w w rw 12 red_sea_coral french_white
SO Somalia r w w - 3 swahili_stone west_africa
SS South_Sudan r w w - 5 east_africa
MZ Mozambique l w y - 20 east_africa brazil_colonial swahili_stone
MW Malawi l w w - 14 east_africa
ZM Zambia l w y - 14 east_africa
ZW Zimbabwe l w y - 18 east_africa us_main
BW Botswana l w y - 23 east_africa
NA Namibia l w y - 22 cape_color german_half east_africa
ZA South_Africa l w y - 31 cape_color aus_terrace us_suburb east_africa
LS Lesotho l w y - 29 east_africa
SZ Eswatini l w y - 26 east_africa
MG Madagascar r w w - 19 highland_brick west_africa
MU Mauritius l w w yb 20 caribbean_wood india_colony
SC Seychelles l w w - 5 caribbean_wood
KM Comoros r w w - 12 swahili_stone
US United_States r y w - 38 us_main us_brownstone us_suburb
CA Canada r y w - 46 us_suburb us_main us_brownstone nordic_wood
MX Mexico r y w y 20 mexico_color latin_block spain_city
GT Guatemala r y w y 15 mexico_color latin_block
BZ Belize r w w - 17 caribbean_wood
SV El_Salvador r y w y 14 mexico_color latin_block
HN Honduras r y w y 14 mexico_color latin_block hill_brick
NI Nicaragua r y w y 12 mexico_color latin_block
CR Costa_Rica r y w y 10 latin_block caribbean_wood
PA Panama r y w y 9 cartagena hongkong latin_block
CU Cuba r y w - 22 cartagena caribbean_wood
JM Jamaica l w w - 18 caribbean_wood latin_block
HT Haiti r y w - 19 caribbean_wood hill_brick
DO Dominican_Republic r y w y 19 cartagena caribbean_wood latin_block
PR Puerto_Rico r y w - 18 cartagena caribbean_wood
BS Bahamas l w w - 25 caribbean_wood
BB Barbados l w w - 13 caribbean_wood
TT Trinidad_and_Tobago l w w - 10 caribbean_wood latin_block
AG Antigua_and_Barbuda l w w - 17 caribbean_wood
DM Dominica l w w - 15 caribbean_wood
GD Grenada l w w - 12 caribbean_wood
KN Saint_Kitts_and_Nevis l w w - 17 caribbean_wood
LC Saint_Lucia l w w - 14 caribbean_wood
VC Saint_Vincent_and_the_Grenadines l w w - 13 caribbean_wood
CO Colombia r y w y 5 cartagena andes_white hill_brick latin_block
VE Venezuela r y w y 10 cartagena hill_brick latin_block
GY Guyana l w w - 6 caribbean_wood
SR Suriname l w w - 6 caribbean_wood nordic_wood
EC Ecuador r y w y 1 andes_white latin_block
PE Peru r y w y 12 andes_white latin_block hill_brick
BO Bolivia r y w y 17 andes_white hill_brick
BR Brazil r y w - 20 brazil_colonial hill_brick latin_block
PY Paraguay r y w y 25 latin_block mexico_color
CL Chile r w w - 33 latin_block caribbean_wood plata
AR Argentina r y w y 35 plata latin_block
UY Uruguay r y w - 35 plata spain_city
AU Australia l w w - 34 aus_terrace us_suburb tropic_stilts
NZ New_Zealand l w w - 41 aus_terrace us_suburb tropic_stilts
PG Papua_New_Guinea l w w - 6 tropic_stilts kampung
FJ Fiji l w w - 18 tropic_stilts india_colony
SB Solomon_Islands l w w - 9 tropic_stilts
VU Vanuatu r w w - 17 tropic_stilts
WS Samoa l w w - 14 tropic_stilts
TO Tonga l w w - 21 tropic_stilts
KI Kiribati l w w - 1 tropic_stilts
TV Tuvalu l w w - 8 tropic_stilts
NR Nauru l w w - 1 tropic_stilts
FM Micronesia r y w - 7 tropic_stilts
MH Marshall_Islands r y w - 7 tropic_stilts
PW Palau r y w - 7 tropic_stilts
'''.strip().split('\n'))}
SOUTH = 'AO AR AU BO BR BW BI CD CL CG EC FJ ID KM LS MG MU MW MZ NA NR NZ PE PG PY RW SB SC SZ TL TO TV TZ UY VU WS ZA ZM ZW'.split()

def get(what, k=0):
    """The full numbers of a style by its name, or of the k-th street of a country by its code."""
    c = LAND.get(what.upper()) if len(what) == 2 else None; name = c['styles'][k % len(c['styles'])] if c else what
    if name not in STYLES: near = [n for n in STYLES if name.split('_')[0] in n]; raise SystemExit(f'no street named {what}. ' + (f'Perhaps {", ".join(near)}?' if near else 'python3 blender/streetbook.py lists them all.'))
    S = {**BASE, **STYLES[name], 'name': name}; home = c or next((v for v in LAND.values() if v['styles'][0] == name), next((v for v in LAND.values() if name in v['styles']), None)); code = what.upper() if c else next((q for q, v in LAND.items() if v is home), ''); S.update(country=home['name'], drive=home['side'], middle=home['middle'], edge=home['edge'], lat=-home['lat'] if code in SOUTH else home['lat'])
    if c and S['curb'] > .05 and c['curb'] and not S['paint_curb']: S['paint_curb'] = c['curb']
    return S
def price(): return len(STYLES), len(LAND)

if __name__ == '__main__':
    q = sys.argv[1] if len(sys.argv) > 1 else ''
    if len(q) == 2 and q.upper() in LAND: c = LAND[q.upper()]; w = dict(w='white', y='yellow'); print(f"{c['name']}: drives on the {dict(l='left', r='right')[c['side']]}, {w[c['middle']]} middle line, {w[c['edge']]} edge" + (f", curbs often {dict(bw='black and white', yb='yellow and black', rw='red and white', y='yellow')[c['curb']]}" if c['curb'] else '')); [print(f'  {n:16s} {STYLES[n]["where"]}') for n in c['styles']]
    elif q in STYLES: print(json.dumps(get(q), indent=1))
    elif q: get(q)
    else: [print(f'{n:16s} {v["where"]}') for n, v in STYLES.items()]; print(f'\n{len(STYLES)} styles, {len(LAND)} countries and places. A country: python3 blender/streetbook.py EG')
