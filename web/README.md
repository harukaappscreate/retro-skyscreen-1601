# The page

`docs/index.html` is one file and asks no server for anything. Nothing in it is a film. Where each star throws its picture, and how large and how soft it is, is calculated from the holes in the drill file. The boards are pictures of the finished KiCad files.

To make it again:

    python3 export.py                        # stars, pieces, pictures of the boards -> src/data.json. Needs KiCad 7, rsvg-convert, opencv
    npm install three@0.186.1 esbuild        # in a folder of your choice
    BUILD_DIR=that/folder ./build.sh         # -> ../docs/index.html
    python3 film.py                          # the moving pictures of the README. Needs playwright and ffmpeg

- `src/core.js` the rules of the games. The chip does the same, step by step (`firmware/src/core.c`). `src/bots.js` plays the demonstration.
- `src/app.js` the picture. `src/text.js` English and Japanese.
- Keys: arrows are the four sides, space is both hands.
- `node ../plan/tools/test_core.mjs` plays 720 games.
