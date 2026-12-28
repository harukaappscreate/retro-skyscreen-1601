#!/bin/bash
# Builds the firmware: door + game.  Needs python3 with numpy and arm-none-eabi-gcc
#   dist/retro-skyscreen-1601.bin       everything, for a new chip (from 0x08000000)
#   dist/retro-skyscreen-1601-game.bin  only the game (from 0x08001000)
set -e; cd "$(dirname "$0")"; mkdir -p build dist; python3 tools/make_tables.py; P=arm-none-eabi-; N=retro-skyscreen-1601
F="-mcpu=cortex-m0 -mthumb -g -std=gnu11 -ffreestanding -ffunction-sections -fdata-sections -fno-strict-aliasing -ffp-contract=off -Wall -Wextra -Wno-misleading-indentation -nostartfiles -nostdlib -Wl,--gc-sections"
${P}gcc $F -Os -T door.ld -o build/door.elf src/door.c src/mem.c -lgcc
${P}gcc $F -Os -T game.ld -o build/game.elf src/start.c src/main.c src/board.c src/touch.c src/core.c src/mem.c -lgcc
${P}objcopy -O binary build/door.elf build/door.bin; ${P}objcopy -O binary build/game.elf dist/$N-game.bin
python3 - <<P
a=open('build/door.bin','rb').read(); assert len(a)<=4096; open('dist/$N.bin','wb').write(a.ljust(4096,b'\xff')+open('dist/$N-game.bin','rb').read())
P
${P}size build/door.elf build/game.elf
