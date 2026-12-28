# RETRO SKYSCREEN 1601 (rev 0.1)

**Touch the globe, and every star on your ceiling becomes the same little game.**

[![A black and gold globe is dropped into its stand. The ceiling fills with stars. A touch, and every star turns into the same game of snake](images/play.gif)](https://harukaappscreate.github.io/retro-skyscreen-1601/)

A globe of 12 cm, made of circuit boards. It has 1,601 tiny holes, one for each star. Inside sit 25 small LEDs, and every hole throws their picture onto the ceiling. One LED: a night sky. Several: the sky plays snake.

### ▶ [Play it in the browser](https://harukaappscreate.github.io/retro-skyscreen-1601/)

> **It has not been built.** Nothing has been manufactured or tested. Everything here is calculated, and all pictures are drawings, not photos. Use at your own risk. No warranty.
> **It needs a really dark room.** A star is about as bright as the ground under a full moon. The pictures here are much brighter than the real ones would be.
> **1,601 screens, but not all at once.** Half of the holes look down. On the ceiling there are 260 to 310 pictures at a time, and in the Milky Way they overlap.

**INSERT PLANET TO START.** 1,601 screens. 1 to 4 players. 0 TVs.

An entry for **Retro Board Jam 2026** (fabPlane) by haruka_apps. An unofficial project by one person, not affiliated with fabPlane or with any company named here.

## The planet is the cartridge

Lift the globe, turn another country up, and drop it back into the stand. The country on top is the game.

| On top | Game | Alone | Family |
|---|---|---|---|
| Japan | **Snake** | touch a side: it turns | it comes to the side that is touched |
| Spain | **Stars out** | move, and turn five lights over with both hands. Put them all out | two opposite players together turn them over |
| Brazil | **Ping-pong** | move the bar | when the ball comes to your side, touch it |
| New Zealand | **Dodge** | flee to the left or right | your star flees to the side that is touched |

![The four games](images/games.png)

There are no buttons: **the skin of the globe feels the hand.** Four people sit round it, one at each side. The side that is touched first is "near", so nobody sees the game upside down. The score is the number of lit cells. All 25: full bloom. In a family game nobody loses against another.

![Four players round the globe](images/family.jpg)

Nothing blinks. The light always changes slowly.

## How it works

**1. A small hole is a lens.** The spots of light under a tree are round because the sun is round. In the same way each star hole draws the shape of the light inside: 25 LEDs in a square, 25 cells on the ceiling. The holes turn the picture round, so the program sends it upside down.

![The bar with its LEDs inside the globe. Rays go from the LEDs through the holes](images/inside.jpg)

**2. The light sits on a square steel bar.** It has four sides with 25 LEDs each, for four countries. Only the side that looks up is lit. So the light always lies flat, and the pictures are not squeezed.

![Cut through globe and stand](images/section.png)

**3. The copper that stops the light also feels the hand.** The copper of the skin is cut into eight areas. Four of them are at the sides, whichever country is up.

![The areas of the skin](images/skin.png)

**4. Which country is up?** The stand has four spring pins. They touch only the side of the bar that looks down. Where the 5 V come in, there is down. No sensor is needed.

**5. New games go in through the stand,** with the same USB plug. A small program at the start of the memory, the door, always answers the computer first. So a game with a mistake can be replaced without opening the globe.

![Which part talks to which](images/wiring.png)

## Three boards

![The skin opens like a flower, the LED board unrolls from the bar, the stand comes apart](images/unfold.gif)

| Board | | |
|---|---|---|
| **Skin** | flexible, 377 x 188.5 mm, 0.11 mm thin | the map in gold, 1,601 plated holes, eight touch areas |
| **LED board** | flexible, 150 x 39.8 mm, steel stiffeners | wound round the bar. 100 LEDs, 4 drivers, an STM32F042 |
| **Stand** | 1.6 mm, one sheet, nine pieces | USB-C, fuse, spring pins, two magnets |

![The skin](images/skin_board.jpg)

![The LED board](images/lamp_board.jpg)

![The stand](images/stand_board.jpg)

Not made of board: a clear plastic ball, a steel bar, two magnets, tape. [Parts list](data/bom.csv). [Schematic as PDF](hardware/retro-skyscreen-1601-schematic.pdf).

## Build one

[docs/BUILD.md](docs/BUILD.md) tells it step by step. The files for the factory are in [`hardware/manufacturing`](hardware/manufacturing), with [what to write in the order](hardware/manufacturing/ORDER_NOTES.txt). Two boards are flexible, so it will not be cheap. I have no price.

- **Two strong magnets are glued into the stand. Magnets are dangerous when swallowed:** glue them in well, and keep it away from small children if one comes loose. If it happens, get medical help at once.
- There are 5 V on the spring pins. Put nothing of metal on them. A fuse protects them.
- Do not look into the holes from close by.

## What was checked, and what was not

| Checked | How, and the result |
|---|---|
| Circuit and boards | KiCad 10.0.9: 0 errors, 0 warnings, nothing unconnected, on all three boards ([reports](hardware/checks)) |
| Finished boards, read again | all 1,601 holes in place, every one in its own touch area. No other way for light through the skin but the cuts, which are painted black. 100 LEDs the right way round. The bar meets the right spring pins in all 8 ways of putting it in ([report](hardware/checks/boards.txt)) |
| The pictures on the ceiling | the formula of the page against rays through the drill file: 32 stars, the same places to 0.0001 mm |
| The games | 720 played to the end by a program, alone and with two or four players. A light goes dark and bright at most 1.2 times a second |
| The program of the chip | 720,000 steps give the same light as the page, to the last bit. The finished file runs in an emulated chip, with calculated hands on the globe: the same light at the drivers. Writing a new game over USB works there too, also when the old game hangs |
| The page | tried at computer and phone size. It asks no other server for anything |

| Calculated | |
|---|---|
| One cell of a picture | 0.09 to 0.30 lx straight above, 2 to 5 cm large. The ceiling is 1.7 m above the globe |
| A picture | 11 cm straight above, 18 cm at 50 degrees to the side |
| Easy to read | about 120 to 130 of the 260 to 310 pictures |
| Power | 45 mA for the night sky, 400 mA with all lights on. After 4 seconds of much light it goes down to 60 % |
| Heat | the outside gets at most 5 °C warmer than the room |

![What holes of different size draw](images/optics.png)

**Not checked:** everything that needs the real thing.

- **Whether a factory leaves 1,601 plated holes open.** I found no promise. The order notes ask first.
- How well the skin feels a hand. The limits in the program are guesses (12 pF on, 8 pF off).
- Whether LEDs of 0.6 x 0.3 mm can be placed 0.8 mm apart, and how bright they are at 14.7 mA. The data sheet gives a curve, no promise.
- Whether the skin lies flat on the ball, and whether the LED board survives its bend of 1.1 mm. That is just the limit of the material.
- How strong the springs in the stand are. If they are too strong, they lift the bar off the magnets.
- USB with a real computer.

## Others who did something like it

- **[RETRO GLOBE 1601](https://github.com/harukaappscreate/retro-globe-1601)**, my own earlier entry in this jam. The map and the 1,601 holes come from there. It has one point of light and no game. 36 holes were larger than 1.0 mm; here they are 1.0 mm, because larger ones blur the picture. The poles of the flower are at other places, so the skin is a new one.
- **[Armand Spitz](https://en.wikipedia.org/wiki/Armand_Spitz)** built the planetarium Model A (1947): a lamp and holes, no lens.
- **[Holes in a Wall](https://annex.exploratorium.edu/xref/exhibits/holes_in_a_wall.html)**, an exhibit of the Exploratorium: each hole makes its own image.
- **Night lights** with LEDs and small holes throw stars or logos, for example the patents [US 8,002,456](https://patents.google.com/patent/US8002456B2/en) and US 8,231,260. There the shape of the hole is the picture.

In what I searched, I found nothing where every star is a small screen that changes. That does not mean that there is none. I did not check whether a patent is touched.

A ceiling screen and a projection for shopping malls also use the name "sky screen". They have nothing to do with this.

## In this repository

| | |
|---|---|
| [`hardware`](hardware) | the KiCad project, factory files, reports, and the Python tools that made them |
| [`plan`](plan), [`data`](data) | optics, heat, touch and shapes as programs, and all tables |
| [`firmware`](firmware) | door and games for the chip, in C, with the tests |
| [`web`](web), [`docs`](docs) | the page and the guide |

`bash check.sh` repeats the checks.

## License, and how it was made

MIT, see [LICENSE](LICENSE). Other people's work is listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md): the stars come from d3-celestial, the land from Natural Earth.

The idea, the choices and the name are by haruka_apps. The calculations, the boards, the programs, the pictures and this text were made together with AI (Claude by Anthropic).
