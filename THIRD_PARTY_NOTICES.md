# Third-party notices

## Stars and map

- **Stars:** [d3-celestial](https://github.com/ofrohn/d3-celestial), Copyright (c) 2015, Olaf Frohn, BSD 3-Clause: [license](plan/sources/licenses/d3-celestial_LICENSE.txt). The file is `plan/sources/stars.6.json`. Made from it: `data/stars.drl`, `data/star-holes.csv`, the holes in the skin, and the stars of the page.
- **Land, lakes and countries:** [Natural Earth](https://www.naturalearthdata.com/) 1:50m, public domain: [terms](plan/sources/licenses/natural-earth_LICENSE.md). The files in `plan/sources` were cut down to what is needed.
- The places of the holes and the way to unroll the globe come from [RETRO GLOBE 1601](https://github.com/harukaappscreate/retro-globe-1601), MIT, by haruka_apps.

## Hardware

- Most symbols and footprints come from the KiCad libraries (CC-BY-SA 4.0 with the KiCad library exception, https://www.kicad.org/libraries/license/). `hardware/lib` holds copies of them, some of them changed, and some made for these boards.
- The letters on the boards and in the title of the page are [haruka_apps_8](https://github.com/harukaappscreate/haruka-apps-font), MIT, by haruka_apps.
- The letters in the drawings: [Inter Display](https://github.com/rsms/inter), Copyright 2016-2023 The Inter Project Authors, SIL Open Font License 1.1: `plan/fonts/OFL.txt`.

## Firmware

- The files in `firmware/dist` contain the arithmetic of GCC's libgcc (GPL 3 with the GCC Runtime Library Exception 3.1, which allows it in programs of any license). Nothing else by others is in them. `firmware/src` is written from the manuals of the makers. That the pin BOOT0 must be held high on the way into ST's program was learned from [candleLight_fw](https://github.com/candle-usb/candleLight_fw); no code was copied.

## Page

- [three.js](https://github.com/mrdoob/three.js), MIT, Copyright 2010-2026 three.js authors: `web/licenses/three.txt`.
