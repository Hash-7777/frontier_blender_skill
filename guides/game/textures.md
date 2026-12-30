# Net and textures

## The net

`unfold(o, size)`: cuts where the shape turns sharply, opens closed shapes along their shortest line, measures the stretch, cuts finer only where it is too much, lays bent strips straight and packs. It returns how much of the texture is used.

- **Even fineness.** `facts()['texels_per_meter']` and `density_spread`: over 2.2 something is blurred beside something sharp. Usual: 512 dots a meter for a world seen by a third person, 1024 for one's own eyes, 2048 and more for a thing in the hand. One number for the whole game.
- **Room between islands:** 4 dots at 512, 8 at 1024, 16 at 2048. The texture is halved again and again for the distance, and neighbors run into each other.
- **Straight borders lie straight.** A slanted edge is a staircase.
- **Half the texture for the same thing twice:** left and right may lie on each other, but never where words, or baked light, would show it.
- Wires and long thin parts waste a net. Under half used is normal for a lantern, poor for a crate.

## Baking

`bake(high, low, folder, size)` draws at twice the size and halves it.

| Map | Holds | Color space |
|---|---|---|
| `_color` | color without light or shade | sRGB |
| `_normal` | the small shapes, as directions | plain numbers |
| `_orm` | red: shade in hollows, green: roughness, blue: metal | plain numbers |
| `_glow` | only if something glows | sRGB |

Three pictures instead of five, and every engine reads them. The green of a normal map points up for some and down for others: `TARGET` knows it, and `make` turns it.

**When a bake is wrong**

| Seen | Reason | Fix |
|---|---|---|
| another part's picture on this one | the search reaches too far | smaller `out`, or bake parts apart |
| holes, black spots | it does not reach far enough | larger `out`: a little more than the two stand apart |
| a rainbow along edges | a hard edge inside an island | `borders(o)` |
| waves on flat faces | the light model bends where the full one is flat | one more row of points, or flatter points |
| seams in the distance | too little room | wider gap, more margin |

## One picture for many things

- **Strips:** a kit of walls takes rows from one picture: skirting, panel, pipe, bolts, plain. The mesh is laid on the strips, not the picture on the mesh. A whole street, one material.
- **A sheet for small things:** twelve cups share 1024 dots.
- **Repeating surfaces** for ground and walls, 2 m to a side, broken by a second, larger pattern in the vertex colors: grass here, mud there. They cost nothing and nobody sees the repeat.
- Numbers of the surface kit are worked out in Blender only. For a game they are baked, always.

## Size and packing

Sides are powers of two. Halve until somebody notices, then go back one. Roughness and shade can be half the size of the color. Let the engine pack them: four or eight bits a dot instead of 32. For the web a `web` export stores them small as well.
