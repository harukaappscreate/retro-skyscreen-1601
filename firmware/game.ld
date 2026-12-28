/* A game: from 4 KB to 31 KB. The last page keeps the values of the untouched globe, the first 128 bytes of the memory belong to the door */
MEMORY { FLASH (rx) : ORIGIN = 0x08001000, LENGTH = 27K  RAM (rwx) : ORIGIN = 0x20000080, LENGTH = 6K - 128 }
ENTRY(Reset_Handler)
_estack = ORIGIN(RAM) + LENGTH(RAM);
SECTIONS {
  .text : { KEEP(*(.vectors)) *(.text*) *(.rodata*) . = ALIGN(4); } > FLASH
  _sidata = LOADADDR(.data);
  .data : { _sdata = .; *(.data*) . = ALIGN(4); _edata = .; } > RAM AT > FLASH
  .bss (NOLOAD) : { _sbss = .; *(.bss*) *(COMMON) . = ALIGN(4); _ebss = .; } > RAM
  /DISCARD/ : { *(.ARM.exidx*) *(.comment*) }
}
