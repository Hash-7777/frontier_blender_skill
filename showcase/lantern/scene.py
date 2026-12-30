# Made by Seif Hashish.
"""LANTERN: the thing the games road starts with, lit, in the old house. The same model that becomes 1,866 triangles for a game, here with every
screw. Needs the pictures of the old house once: python3 scripts/old_pictures.py wood cache/old, then damask. Draw it: ENGINE=cycles, one still."""
import os, sys; sys.path.insert(0, os.environ['KIT']); sys.path.insert(0, os.path.join(os.path.dirname(os.environ['KIT']), 'template', 'asset'))
from bl_kit import *
import build, lamps, oldwood as W
from surfaces import Surface, N

start('lantern', 60, exposure=.55)
# the room: paper over carved panels, a table that has been used
wall = W.oldpaper('paper', '#7a6a3a', '#1f2114'); box('wall', (4, .05, 3), (0, .62, .55), wall); dark = W.oldwood('wood', 2, .30, '#150b05')
for i in range(5): x = -1.5 + i * .75; W.raised('raised', .56, .46, dark, lambda a, b, d, x=x: (x + a, .582 + d, -.30 + b)); box('stile', (.18, .03, .5), (x + .375, .583, -.30), dark, .002)
box('rail', (4, .032, .11), (0, .582, -.005), dark, .002); box('cap', (4, .055, .03), (0, .57, .062), dark, .008)
for i in range(4): box(f'board {i}', (2.2, .172, .034), (.02 * (i % 2), -.30 + i * .175, -.0172), dark, .0025)
W.grain()
# the lantern, turned a little, and what makes it burn
L = build.high(); top = bpy.data.objects.new('lantern', None); bpy.context.scene.collection.objects.link(top); [setattr(o, 'parent', top) for o in L if not o.parent]; top.rotation_euler.z = math.radians(-24); top.location = (.10, .02, 0)
s = Surface('flame'); g = s.z.step(-.012, .016); s.I['Base Color'].default_value = (0, 0, 0, 1); s.l.new(s.color('#ff6a12', (g, '#ffd58a')), s.I['Emission Color']); s.l.new((g * 26 + 5).sock, s.I['Emission Strength']); F = lathe('flame', [(0, -.013), (.0046, -.009), (.0064, -.002), (.0052, .006), (.0026, .014), (0, .021)], s.m, 32, 60); F.location = (.10, .02, .1215); F.scale.y = .55; F.visible_shadow = False; F.rotation_euler.z = math.radians(-24)
p = bpy.data.lights.new('flame', 'POINT'); p.energy = 3.6; p.color = (1, .56, .22); p.shadow_soft_size = .009; q = bpy.data.objects.new('flame light', p); bpy.context.scene.collection.objects.link(q); q.location = (.10, .02, .132)
# a cold window far to the right, almost nothing else
area((1.1, -.55, .75), (.1, 0, .14), .35, 15, (.50, .68, 1)); area((-.75, -.95, .85), (.05, .05, .12), .5, 4.2, (1, .76, .52)); area((.55, .42, .75), (.1, .02, .2), .12, 3.2, (.55, .72, 1)); area((-.5, -.1, 1.25), (-.35, .6, .38), .3, 4.2, (1, .70, .42)); sky(color=(.0035, .0045, .007)); lamps.dust((-.6, -.35, 0), (.8, .5, .6), 420)
# what somebody left: a box of matches, one burnt match
m = box('matches', (.052, .036, .014), (-.150, .035, .007), mat('card', '#8c7443', .75, bump=((90, .0002, 4),), rough_var=.2), .0008); m.rotation_euler.z = .5; t = box('match', (.042, .0021, .0021), (-.075, -.030, .0011), mat('stick', '#b08a58', .8), .0003); t.rotation_euler.z = -.35; h = ball_ = lathe('head', [(0, .0019), (.0014, .0012), (.0018, 0), (.0014, -.0012), (0, -.0019)], mat('burnt', '#0c0a09', .95), 16); h.location = (-.0945, -.0228, .0018)
camera((-.17, -1.06, .265), (-.035, .02, .155), lens=47, fstop=2.6, focus=(.10, -.03, .13))
go('lantern')
