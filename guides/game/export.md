# The file

`export(objects, path, target)` writes it, `make` reads it back into an empty Blender and compares size and triangles. A file that was never read back is a hope.

| Target | For engines that work in | File | Colliders |
|---|---|---|---|
| `y-up` | meters, Y up, right-handed | `.glb` | `<name>_collider_00` |
| `web` | the same, in a browser | `.glb` with small pictures | the same |
| `y-up-left` | meters, Y up, left-handed | `.fbx` | the same |
| `cm-z-up` | centimeters, Z up | `.fbx`, far copies in one group | `UCX_<name>_00`, found by name |

Not sure which? Ask what one step of the grid is and which axis points up in their engine. When it lies on its back or is a hundred times too large, it is the other one; never repair it by turning it in the engine.

- **Names** stay for ever: `SM_` a still thing, `SK_` one with bones, `M_` a material, `T_` a texture. No spaces.
- **Applied:** size 1, turned 0. In meters. Looking along -Y in Blender.
- **Held** where the game holds it: a lantern at its foot, a module in its corner, a door in its hinge, a sword in its grip (`stand`).
- **Triangles** are cut in Blender, so that baked light and the engine agree about every diagonal.
- **Tangents** go along with the file where the engine takes them; otherwise it works them out, and seams can show.
- Glass and water are a material of their own, after everything else. As little of it as possible.
- **No light, camera or helper** in the file.
- Hand over the folder: the file, `maps/`, `report.json`, `sheet.png`, and two lines on how to bring it in.

First thing after bringing it in: put it beside a person, turn one lamp round it, look at its seams, drop it once.
