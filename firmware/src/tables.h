// Written by tools/make_tables.py from data/. Do not change by hand
#pragma once
#include <stdint.h>
static const uint8_t LIGHT[25]={3,4,9,8,0,14,13,2,19,6,7,24,18,12,23,1,11,22,17,16,21,5,20,15,10};           // driver output OUT5 + n shows this cell of the picture
static const int8_t SIDE[4][8]={{-1,3,-1,0,-1,2,-1,1},{0,-1,3,-1,1,-1,2,-1},{-1,0,-1,3,-1,1,-1,2},{3,-1,0,-1,2,-1,1,-1}};      // [country that is up][P0 to P3, M0 to M3] -> side 0 to 3, -1 = on top or unused
#define TSC_CAPS 0x888                                   // the three pins with a 10 nF capacitor
#define TSC_SET (1u|2u<<5|4u<<12|7u<<24|7u<<28)          // on, unused pins to ground, at most 1023 portions, 3 MHz, 2.7 us in and 2.7 us out
static const struct{ uint16_t channels; uint8_t groups; int8_t area[3]; } ROUND[4]={{0x412,7,{4,6,3}},{0x221,7,{7,2,0}},{0x004,1,{5,-1,-1}},{0x040,2,{-1,1,-1}}};       // areas that are read together. Never two neighbours
enum{ ON_NZ_A=10,ON_ES_A=15,ON_BR_A=9,ON_JP_B=3 };
