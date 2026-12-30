# Wind

A tree that nods in time with its neighbor is a machine. Wind comes from one side, in gusts, and each thing answers at its own speed.

```python
import breeze as B
wind = B.Wind(speed=6.5, way=(1, .22), gusts=.65, loop=4)
wind.blow([tree, bush, vine, grass]);  wind.adrift(S, 12, (-6, 6, .3), (13, 17, 5.6), 4)
print(wind.shader())          # the same wind, the same numbers, for the game
```

| Meters a second | What moves |
|---|---|
| 1 | nothing but the outermost leaves, 1 cm |
| 4 | leaves all over, twigs, 5 cm |
| 6 to 7 | small branches, washing, flags; waves of 6 cm on a canal |
| 9 | whole branches, 25 cm; grass lies down in runs |
| 14 | trees lean half a meter, nobody walks upright |

1. **The gust travels.** It reaches the left tree first. In a field one sees it run.
2. **Three speeds in one plant:** the trunk leans and stays leaned, branches swing about twice a second, leaves flutter at their rim. Stiff things shake quickly and a little, soft ones slowly and far.
3. **The foot does not move.** Red in the `wind` color is nothing at the ground.
4. **One wind for everything:** waves, trees, smoke, cloth, hair, clouds. Give them all the same `way`.
5. **Calm between gusts.** Without it, movement is wallpaper.
6. Leaves in the air turn about their own rib, swing, glide, and fall about a meter a second. Twelve are a windy day, a hundred are confetti.

In a game it costs a dozen lines in the corner shader and no memory: no bones, no clips. Far copies keep their color and move the same. Beyond 60 m only the lean is left; the flutter there is a flicker.
