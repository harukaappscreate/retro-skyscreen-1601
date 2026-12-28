# Firmware of RETRO SKYSCREEN 1601

For the STM32F042K6U6 (Cortex-M0, 48 MHz, 32 KB flash, 6 KB memory). C without libraries.

**The board has not been manufactured, so this program has never run on it.**

| | |
|---|---|
| The rules (`src/core.c`) against the page (`web/src/core.js`) | 120 games, 720,000 steps: the same light to the last bit (`test/compare.sh`) |
| The finished file (`dist`) in an emulated chip (`test/run_emulator.py`) | 26 checks: the four countries, eight games played by calculated hands on the touch areas, hands on while it is put down, a driver that forgets its settings, a crash, USB |
| Time | the slowest beat takes 48,292 instructions. There are 960,000 clocks for it |
| Registers | 121 addresses and bits compared with ST's own header (`test/check_regs.sh`) |
| Real hands, real light, a real computer at the USB plug | **not tested**. Written from data sheets and manuals |

This is an unofficial project, not affiliated with STMicroelectronics or Texas Instruments. No warranty.

## Put it on the board

Over USB, through the stand, with [dfu-util](https://dfu-util.sourceforge.net).

**The first time** (a new chip is empty and should wait for a program by itself):

    dfu-util -a 0 -s 0x08000000:leave -D dist/retro-skyscreen-1601.bin

**Later,** while the globe stands in the stand:

    dfu-util -d 1209:0001,0483:df11 -a 0 -s 0x08001000:leave -D dist/retro-skyscreen-1601-game.bin

- Write only the `-game` file later. It begins at 0x08001000 and leaves the door alone.
- If the old game hangs: add `-w`, start the command, then drop the globe into the stand.
- If nothing helps: the pads TP1 on the LED board (SWDIO, SWCLK, NRST, BOOT0, 3V3, GND). They are inside the ball.
- 1209:0001 is a number that [pid.codes](https://pid.codes) keeps for private tests. Get your own before you give a globe to others.

## How it works

- **The door** (`src/door.c`, the first 4 KB). It starts first, listens to USB for one second, then starts the game. After that it stays awake beside it. When dfu-util knocks, it goes into ST's program, which is fixed in the chip and writes the flash.
- **The game** (`src/main.c`), 50 times a second: read the hands, think, show the picture.
- **Hands** (`src/touch.c`). The chip fills a capacitor of 10 nF with small portions from a touch area and counts them. More hand, fewer portions. Neighbours are never read at the same time. 12 pF more than untouched is a hand, less than 8 pF is none. The untouched values are learned and kept in the last page of the flash, at most once after each start.
- **Light** (`src/board.c`). Only the driver of the side that looks up is awake. A bright picture for more than 4 seconds goes down to 60 %, because of the heat.
- **Which country?** One of four lines is high. Five equal readings, then it is decided.

## Your own game

A game is an ordinary program for this chip that begins at 0x08001000 with a vector table, uses the memory from 0x20000080 on, and leaves USB alone. `game.ld` and `src/start.c` show how. The door passes on all interrupts except USB. The clock is already set to 48 MHz.

## Build and test

    ./build.sh                                   # needs arm-none-eabi-gcc, Python with numpy
    bash test/compare.sh                         # needs gcc and Node
    python3 test/run_emulator.py                 # needs unicorn (pip install unicorn)
    bash test/check_regs.sh <folder>             # needs stm32f042x6.h from cmsis-device-f0

`src/tables.h` is made from [`../data`](../data) by `tools/make_tables.py`. It calculates which touch area is at which side from the places on the globe, and stops when the picture and the sides do not fit together.
