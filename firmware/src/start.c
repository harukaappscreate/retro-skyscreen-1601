// Vector table of the game and its first steps. The door (door.c) passes the interrupts on to this table
#include "regs.h"
extern uint32_t _sidata,_sdata,_edata,_sbss,_ebss,_estack; int main(void); void SysTick_Handler(void);
__attribute__((noreturn)) void Fault_Handler(void){ R(AIRCR)=0x05FA0004; for(;;); }                                                      // starts again, through the door
__attribute__((noreturn)) void Reset_Handler(void){
    if(OPENED!=DOOR_KEY)Fault_Handler();                 // ST's program jumps here after writing: first through the door, please
    for(uint32_t*s=&_sidata,*d=&_sdata;d<&_edata;)*d++=*s++; for(uint32_t*d=&_sbss;d<&_ebss;)*d++=0; main(); for(;;);
}
__attribute__((section(".vectors"),used)) void(*const vectors[48])(void)={ (void(*)(void))&_estack,Reset_Handler,Fault_Handler,Fault_Handler,[11]=Fault_Handler,[14]=Fault_Handler,[15]=SysTick_Handler,[16 ... 47]=Fault_Handler };
