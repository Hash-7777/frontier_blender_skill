# What is wrong with this picture?

`python3 $SKILL/scripts/game_look.py shot.png marked.png` finds the first five by measuring. The others need eyes. Look at the marked places: a blind has stripes too, and a road seen from a hand's width is speckled in truth.

| Seen in the game | Reason | Cure |
|---|---|---|
| dark even stripes on a road, a ceiling, under a balcony | the shadow map is too coarse and writes on the surface itself | more bias by slope, push the surface along its direction by one dot of the map, first cascade shorter; a ceiling the sun never reaches takes no sun |
| waves of light and dark in curtains and far fences | a pattern finer than a dot of the screen | small copies of the picture on, sharpening by angle at 4 to 8, less contrast in the pattern itself |
| the road is one gray speckle | one size of grain, nothing larger | four sizes, and the picture of its years (`streets.md`) |
| the pattern repeats | something in the tile happens only once | move it to the years; `tiles.py check` |
| squares of slightly different tone on a wall | each panel tinted by chance, or the edge of a tile | tint the whole house, let water make the differences |
| black holes in a tree | a dark shell inside the crown | take it out (`plants.md`) |
| half of the leaves black | directions turned round on the back of the cards | leave them; let light through |
| streaks in the leaves | cards seen from the side | fade them by angle, two or three cards crossed |
| far trees thin and gray | leaves lost in the small copies of the picture | strengthen the cut by `S['cover']`, fewer and larger cards |
| light rim around leaves | white under the empty places of the picture | let the leaf's color run on |
| a bush floats | no stem, no dark at its foot | stems, leaves to the ground, contact shade |
| flowers shine like plastic | full color, one hue | under 80 %, two hues, shade between them |
| a wall looks printed | color without roughness and direction | all three maps; `bake` |
| far houses are boxes | no windows, one roof line | `town()`, `streets.md` |
| everything pale | haze brighter than a sunlit wall, one paint, too much exposure | `streets.md`; `grade.py read` |
| edges like cut with a knife | nothing happens on them | edge decals, `edges.md` |
| water like oil or plastic | only one size of wave, nothing to mirror | waves, ripples and rings; `guides/craft/water.md` |
| trees nod together | one wave for all | gusts that travel, three speeds; `guides/craft/wind.md` |
| indoor light flat and gray | no bounce | kept light: `guides/craft/light.md`, *Ray by ray* |
| everything stands on the ground like toys | no contact shade, no dirt line, no drift | shade in the corner, dust, leaves, grass in the joint |
| a stutter now and then | something is built or loaded in one frame | a little each frame, packed pictures (`running.md`) |

First the light, then the large surfaces, then plants, then things. A new model in bad light is a new bad model.
