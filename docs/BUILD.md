# How to build one

Nobody has done this yet. The order below comes from the drawings and the calculations.

## Before you order

- **Measure the ball first.** Lay a strip of paper round its middle, measure it, divide by 3.1416. Clear balls that are sold as 120 mm can be a little smaller or larger. If yours is not 120.0 mm within 0.3 mm, put the number into `BALL` in [`plan/tools/design.py`](../plan/tools/design.py) and make everything again ([plan/README.md](../plan/README.md)). A skin of the wrong size has gaps or folds.
- **Ask the factory the four questions** at the top of [the order notes](../hardware/manufacturing/ORDER_NOTES.txt). The most important one: do the 1,601 plated holes stay open?
- Three boards: skin, LED board (with its parts), stand (with the few parts on the power arm). The rest is in [`data/bom.csv`](../data/bom.csv).

**You need:** soldering iron, file, drill with a 16 mm step drill, two-part glue, a fine black paint marker, side cutters, a caliper.

- The bar must be **mild steel**. The magnets do not pull stainless steel or aluminium.

## Steps

![Everything apart](../images/unfold.jpg)

![Cut from the side](../images/section.png)

1. **Stand.** Break the sheet into its nine pieces and file the edges. Do not breathe in the dust.
2. **Arms.** Glue each outer arm to an inner arm, back to back. The windows of the inner arm leave room for solder. Glue a magnet into the notch of each arm, flush or a little below. **Glue it well: a loose magnet is dangerous for children.**
3. **Base.** Put the arms and the two ribs into the slots of the base. The power arm is the one with the USB socket. Glue.
4. **Spring pins.** Cut off their plastic pegs. Put them into the four long slots of the power arm. Slide them until the tips stand **0.7 mm above the bottom of the notch**, then solder. (The makers' papers give two different lengths, so the slots leave room.)
5. **Bar.** File the four long edges down by 0.3 mm, so that they do not cut the board. Wipe off the oil. A thin clear lacquer against rust.
6. **LED board.** Its back has four steel strips. Stick them onto the four sides of the bar, one after another, beginning with the Japan side. **Bend each fold only once, slowly.** It is meant for one bend.
7. **Try it now.** Lay the bar into the stand and connect USB. Write the program ([firmware/README.md](../firmware/README.md)). Turn the bar by 90 degrees each time: the side that looks up shows one light. **After the next steps the board is inside the ball.**
8. **Ball.** Drill a hole of 16 mm into the middle of each half, slowly, with tape on the plastic. Wipe the inside clean. Put the bar through, close the ball, a little glue.
9. **Skin.** Clear transfer tape on its back; cut the tape away over the holes only if light does not come through it well. Begin with the flower whose tongue goes to J2, at the hole, petal by petal, always the opposite one next. Push the tongue into J2 and close the socket. Then along the joint petal to the other flower, and its tongue into J1.
10. **Rings.** Push them over both ends of the bar and glue them onto the skin. The tongue goes through a notch. They hold the ball on the bar and keep light in.
11. **Paint the gaps** between the petals black, and their ends near the bar. Lines not wider than 0.8 mm. **Not into the star holes.** Look at it in the dark and paint again where light comes out.
12. Drop the globe into the stand. The magnets pull the bar down the last bit. One second later the night sky should be there.

## Use

- **A really dark room.** Give your eyes five minutes.
- Take your hands off the globe after you have put it in. Only then it listens.
- Touch one side: you play alone, and that side is "near". Touch two or more within half a second: family.
- **Both hands** on opposite sides: turn over (in "Stars out").
- After a game the score stays for 4 seconds, then the night sky comes back. Nobody touches it for a minute: night sky.
- Another game: lift, turn, put back.
- A plug-in power supply is better than a battery pack: with a battery pack the hand is felt less.

## If it does not work

| | |
|---|---|
| No light at all | Does the bar lie down to the bottom? Are the spring pins clean? Is another country better? |
| It starts without a hand, or does not feel one | leave it alone in the night sky for 10 seconds. It learns the untouched values and keeps them. The limits are `ON` and `OFF` in [`firmware/src/touch.c`](../firmware/src/touch.c) |
| The picture is blurred everywhere | the LED board is not flat on the bar |
| A computer does not find it | many battery packs and some cables carry no data |
