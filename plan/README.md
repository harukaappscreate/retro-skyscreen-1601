# The plan

Shape, light, heat and touch are calculated here. The boards, the firmware and the page are made from the results in [`../data`](../data).

`bash make_data.sh` makes everything in `data/` again and compares it, in about half a minute. After a change in `design.py`: `KEEP=1 bash make_data.sh`, then `hardware/tools/make_all.sh`, `firmware/build.sh`, `web/export.py`, `web/build.sh`.

| [`tools/`](tools) | |
|---|---|
| `design.py` | the numbers that everything else uses |
| `make_globe.py` | map and stars onto 48 petals: outline, gold, holes, touch areas, tongues |
| `parts.py` | LED board, bar, rings, stand. Does everything fit, also through the hole of the ball? |
| `route.cpp`, `route_check.py` | the wires of 25 LEDs in the smallest space |
| `wiring.py`, `bom.py` | connections, pins, parts list |
| `nest.py` | the nine pieces of the stand on one sheet |
| `art.py` | gold and print of the stand |
| `rays.py` | star holes from the drill file, and where they throw their pictures |
| `test_core.mjs` | 720 games, and the test values in `data/test_vectors.json` |
| `figs.py` | the drawings of the README |

| [`calc/`](calc) | |
|---|---|
| `sky.py` | rays through the drill file. How many pictures are on the ceiling, how many can be read |
| `heat_touch.py` | light, current, heat, touch, magnets |
| `pitch.py` | how close the LEDs may stand |
| `countries.py` | which four countries lie at right angles on the earth. `python3 plan/calc/countries.py plan/sources/countries.json` |

Run them from the top folder, for example `python3 plan/calc/sky.py`. Python 3 with numpy, scipy, shapely, ezdxf, Pillow, matplotlib.

## Why these four countries

A square bar has four sides at right angles. So the four places on top must also lie at right angles. Japan and Brazil are nearly opposite, Spain and New Zealand too, and the two pairs cross almost at right angles. The four points are 0 to 2.7 degrees away from their countries. With the United States and Australia it would be 10 degrees.

![Four sides, four countries](../images/faces.png)

![Four players](../images/touch.png)
