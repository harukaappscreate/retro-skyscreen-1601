/* The door: the first 4 KB of the flash */
MEMORY { FLASH (rx) : ORIGIN = 0x08000000, LENGTH = 4K  RAM (rwx) : ORIGIN = 0x20000008, LENGTH = 120 }
ENTRY(Reset_Handler)
SECTIONS { .text : { KEEP(*(.vectors)) *(.text*) *(.rodata*) . = ALIGN(4); } > FLASH  .data : { *(.data*) } > RAM AT > FLASH  .bss (NOLOAD) : { *(.bss*) *(COMMON) } > RAM  /DISCARD/ : { *(.ARM.exidx*) *(.comment*) } }
ASSERT(SIZEOF(.data) == 0, "the door has no copied data")
