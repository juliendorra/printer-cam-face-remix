#ifndef PD_LCD_H
#define PD_LCD_H
/* The panel is rotated in the case. HUD, trace and photograph share the
 * same pixel grid. Planes are separate so none of this reaches the paper. */
enum { LCD_W=320,LCD_H=240 };
#include "glyphs.h"
static void box(uint16_t *d,int x,int y,int w,int h,uint16_t ink){
    for(int j=y;j<y+h;j++)for(int i=x;i<x+w;i++)
        if((unsigned)i<320&&(unsigned)j<240)d[j*320+i]=ink;
}
static void label(uint16_t *d,int x,int y,const char *s,uint16_t ink){
    for(;*s;s++,x+=12){
        int c=*s;
        if(c=='@'){ /* E acute */
            box(d,x+4,y-2,4,1,ink);box(d,x+6,y-3,4,1,ink);c='E';
        }
        if(c<32||c>90)continue;
        for(int i=0;i<5;i++)for(int j=0;j<7;j++)
            if((glyphs[c-32][i]>>j)&1)box(d,x+2*i,y+2*j,2,2,ink);
    }
}
#endif
