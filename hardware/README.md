# The boards

One circuit, three boards (made with KiCad 7, checked with KiCad 10).

| KiCad file | Size | What |
|---|---|---|
| `retro-skyscreen-1601` | 150.0 x 39.8 mm, flexible, 2 layers | the LED board. Project, schematic, board |
| `retro-skyscreen-1601-skin` | 377.0 x 188.5 mm, flexible, 2 layers | the skin with 1,601 holes |
| `retro-skyscreen-1601-stand` | 259.2 x 139.2 mm, 1.6 mm, 2 layers | the stand, nine pieces on one sheet |

- [`manufacturing/`](manufacturing): Gerber and drill files, positions, parts, [what to write in the order](manufacturing/ORDER_NOTES.txt)
- [`checks/`](checks)
  - `ERC.rpt`, `DRC-*.rpt`: KiCad 10.0.9
  - `boards.txt`: the finished boards compared with the drill file, the drawings and the list of connections
- [`tools/`](tools): the Python programs that make all of this from [`../data`](../data). `bash tools/make_all.sh`, about a minute. The wires are kept in `tools/routes`
- `run_kicad10.sh`: ERC and DRC again (macOS)

![Which part talks to which](../images/wiring.png)

## Good to know

- **Front and back of the skin are the same electrode.** The star holes join them, about 200 in each area. Usually one would lay ground behind a touch area. Here both layers are needed to stop the light.
- At the petal that joins the two flowers, front and back of two areas overlap. So there is no line where light could come through.
- **The holes are plated and open.** The coverlay is open round each of them, on both sides.
- The six lines of a tongue run round the hole of the bar, under the ring. The tongue goes into a socket of 0.5 mm pitch and gets a stiffener, so that it is 0.30 mm thick.
- **The LEDs stand 0.8 mm apart, each turned by 90 degrees to the next.** That leaves 0.35 mm between them, and lines of 0.12 mm bring out all 25.
- The square of LEDs is turned by 45 degrees to the bar. So the picture stands straight for people who sit at the sides of the base.
- **No holes, no parts and no stiffener in the three folds.** Wide ground areas are cut there into bridges, which bend more easily.
- The resistors R5 to R12, which tell the program what is down, are small on purpose (1 k and 1.5 k). The diodes leak a little backwards when they are warm. With large resistors an unused side would look used.
- **VDDIO2 of the chip also needs 3.3 V.** Without it USB does not work.
- The slots of J4 are long, so that the spring pins can be set to the right height before they are soldered.
