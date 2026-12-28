// STM32F042K6: the registers that are used. Addresses from ST's header stm32f042x6.h (cmsis-device-f0); test/check_regs.sh compares every address and bit with it
#pragma once
#include <stdint.h>
#define R(a) (*(volatile uint32_t*)(a))
#define H(a) (*(volatile uint16_t*)(a))
enum{ I2C1=0x40005400,USB=0x40005C00,USB_PMA=0x40006000,CRS=0x40006C00,SYSCFG=0x40010000,RCC=0x40021000,FLASH=0x40022000,TSC=0x40024000,IWDG=0x40003000,GPIOA=0x48000000,GPIOB=0x48000400,GPIOF=0x48001400,STK=0xE000E010,NVIC=0xE000E100,AIRCR=0xE000ED0C };
enum{ MODER=0,OTYPER=4,OSPEEDR=8,PUPDR=0xC,IDR=0x10,BSRR=0x18,AFRL=0x20,AFRH=0x24 };
// the first two words of the memory: how the door and the rest talk to each other
#define TO_ROM  R(0x20000000)                            // ROM_KEY: after the next start go into ST's program that writes the flash over USB
#define OPENED  R(0x20000004)                            // DOOR_KEY: the door has set up clock and USB and has started the game
#define ROM_KEY  0x5B00710Eu
#define DOOR_KEY 0xD0040BE2u
#define GAME 0x08001000u                                 // the game begins here, with a usual vector table
