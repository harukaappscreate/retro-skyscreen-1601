#pragma once
#include "regs.h"
enum{ JP,ES,BR,NZ };                                     // the four faces of the bar, in the order of data/geometry.json
int  board_start(void);                                  // clock ticks, pins, touch, I2C. Gives the face that looks up
int  touch_read(void);                                   // about 6 ms: bit 0 to 7 = P0 to P3, M0 to M3
void touch_quiet(void);                                  // once in a while in the night sky: keep the values of the untouched globe in the flash
int  touch_mask(int face,int areas);                     // touch areas -> sides 0 to 3 of the game
void lamp_show(int face,const double out[25]);           // the picture on the ceiling
void board_alive(void);
void board_wait(uint32_t old);                          // until beat is another one
extern volatile uint32_t beat;                           // 50 a second
