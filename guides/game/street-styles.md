# Streets of every country

A street is known in half a second, before anybody reads a sign: by how wide the sky is, where the ground floor opens, what hangs on the walls, and what people left outside. All of that is numbers. `blender/streetbook.py` holds them for 200 countries and territories in 82 kinds; `blender/streets.py` builds from them.

```
python3 blender/streetbook.py            the 82 kinds          python3 blender/streetbook.py EG          Egypt: its ten, side it drives on, lines, curbs
python3 scripts/tiles.py world cache/tiles          every surface, once, twenty seconds
```
```python
from streets import Street
S = Street('egypt_old', long=44, tiles='cache/tiles', seed=3)          # or Street('PE', k=1): the second kind of street in Peru
S.mesh(); S.plant('cache/plants'); S.light(h=8.5)          # one object, its trees, the sun of that country at that hour
where, toward, lens = S.eye()          # somebody who walks there
S.price()          # 50,000 to 240,000 triangles and 10 to 16 draw calls for the whole street
```

`change=dict(floors=(2, 3), wash=0, paints=('#c9b48a', '#a8794a'))` bends any number for this one street. Another `seed` is another street of the same town.

## Ask which street

Not "which country" alone: a country has an old town, a street from its rich years, a street built by the people who live in it, a village. Show the list of that country, let them choose, or take the one that fits what happens there. Never one country for a whole continent, never only its postcard.

## What makes it read, in this order

| | Look at | Numbers |
|---|---|---|
| 1 | **Height against width** | as high as wide holds you like a room; half as high is comfortable; a third needs trees. A lane three times higher than wide is dark at the foot and only its top is lit |
| 2 | **The ground floor** | open shops, glass, a bare wall with one door, a front yard, steps, an arcade. One sees this from the pavement; the rest is only sky line |
| 3 | **Rhythm** | how wide one house is: 5 m, 8 m or 25 m. Narrow plots make a street lively without any ornament |
| 4 | **What sticks out** | lattice bays, iron balconies, wooden galleries, laundry, air conditioners, wires. It throws the shadows |
| 5 | **The roof line** | flat with tanks and dishes, steps, gables, eaves, bare columns that wait for the next floor |
| 6 | **The ground** | paving that belongs there, curbs in the colors of that country, the line in the middle yellow or white |
| 7 | **Things** | in small groups, beside doors, where somebody uses them |

## Egypt, ten streets

| Kind | What one must not forget |
|---|---|
| `egypt_old` | lanes 3 to 5 m wide; the house grows outward above the ground floor; lattice bays nearly touch; striped stone at the grand doors; cloth across the lane against the sun |
| `egypt_downtown` | built around 1900: stone color, tall shutters, iron balconies, a rounded or cut corner, shops below, black and white curbs |
| `egypt_brick` | concrete frame filled with bare brick, painted only around the windows; iron rods stand out of the roof because one more floor will come; 3 to 5 m between houses of six floors |
| `egypt_district` | apartment blocks of the sixties to eighties: each family has closed its balcony in another way, cars sleep under cloth |
| `egypt_village` | mud brick and whitewash, benches along the wall, palm trunks as beams, straw on the roofs, a dovecote |
| `egypt_nubia` | low, very bright, white patterns around doors and along the roof, vaults and small domes, wide sand between |
| `egypt_oasis` | walls of salt and mud that grow narrower upward, few and small openings, everything one color |
| `egypt_port` | wooden galleries on tall posts over three to five floors, shutters behind them |
| `egypt_sea` | tall fronts toward the sea, salt has eaten the paint and the iron |
| `egypt_new` | villas behind low walls, clipped green, wide empty roads |

## Make it a place and not a set

- **Every house has its own year.** Another height, another paint, one shop closed, one house repaired badly. `streets.py` never gives two neighbors the same paint.
- **Wear has a cause.** Rain runs below ledges and sills and leaves the wall under a balcony clean. The foot of a wall is dark from splashing. A road is polished where wheels run, patched where somebody dug, dusty at the curb.
- **Sun along the street, not across it:** one row lit, one in shade, long shadows on the ground. `S.light()` turns the street so. A deep lane is lit from its far end.
- **Close the end.** A street that runs out into nothing is a set. Another street crosses it, or it bends.
- **Life without people:** a cart, stools around a low table, washing, a lamp left on, a door that stands open.
- **Quiet colors.** Paint in the sun loses strength in two summers. One loud house in a row of tired ones is a street; ten loud ones are toys.

## Care

- A kind of street is what many towns have in common. It is not one famous place, and it is not everything a country is. Say so when somebody shows it as "the" street of a country.
- **Never build after one photograph of somebody else.** Learn what is true in many, then build your own.
- The strokes on signs look like writing and say nothing. Real words come from somebody who reads them, and are read by a second person.
- No holy place as a backdrop for a fight, no poverty as decoration.

## For a game

Everything lies in one mesh with one material for each surface: a whole street in 10 to 16 draw calls. Cut it every 40 m so that what is behind the player is not drawn. Edge decals along curbs and wall feet (`edges.md`) cost one more draw call for a whole quarter. Trees come from `plants.py` with their far copies. Weigh it: `python3 scripts/game_cost.py`.
