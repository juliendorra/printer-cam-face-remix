#ifndef PD_EXQUIS_H
#define PD_EXQUIS_H
/* Frontal, single-subject portraits. Shared by the 211646, host and WASM.
 * Grayscale, row major. All coordinates refer to the displayed orientation. */
#include <stdint.h>
enum { EX_SIZE=384, EX_GAP=8, EX_STRIDE=3*EX_SIZE+2*EX_GAP };
#ifndef EX_POLL
#define EX_POLL() ((void)0)
#endif
typedef struct { int lx,ly,rx,ry,confidence; } ExEyes;
static int ex_abs(int v){return v<0?-v:v;}
static int ex_clip(int v,int a,int b){return v<a?a:v>b?b:v;}
#include "tracker.h"
/* Inverse similarity transform. Eye centres map to (72,86) and (152,86).
 * Fixed point Q8 steps enable bilinear interpolation without an FPU. */
static int ex_align(const uint8_t *src,ExEyes e,uint8_t *dst){
    if((unsigned)e.lx>=320||(unsigned)e.rx>=320||(unsigned)e.ly>=240||(unsigned)e.ry>=240)return 0;
    int dx=e.rx-e.lx,dy=e.ry-e.ly;
    if(dx<30||dx>150||ex_abs(dy)*2>dx)return 0;
    int u=dx*256/80,v=dy*256/80;
    for(int y=0;y<224;y++){
        int a=e.lx*256-72*u-(y-86)*v,b=e.ly*256-72*v+(y-86)*u;
        for(int x=0;x<224;x++,a+=u,b+=v){
            int xx=ex_clip(a,0,319*256-1),yy=ex_clip(b,0,239*256-1);
            const uint8_t *p=src+(yy>>8)*320+(xx>>8);
            int i=xx&255,j=yy&255;
            int top=p[0]*(256-i)+p[1]*i,bot=p[320]*(256-i)+p[321]*i;
            *dst++=(uint8_t)((top*(256-j)+bot*j+32768)>>16);
        }
        if(!(y&7))EX_POLL();
    }
    return 1;
}

/* Map the entire original 224-dot square to the head, edge to edge.
 * Interpolate each face independently so a seam never blends two people. */
static uint8_t ex_sample(const uint8_t *a,const uint8_t *b,int mode,int k,int X,int Y){
    int x=(2*X+1)*7/24,y=(2*Y+1)*7/24;
    int m0=y-117-(x-112)/18,m1=y-61+(x-112)/24,m2=y-112,m3=y-152-(x-112)/16;
    int m4=x-112+(y-112)/10;
    int use_b;
    if(mode==1){
        int cell=56>>k;
        use_b=(x/cell+y/cell+k)&1;
    }else if(mode==2){
        use_b=(x>=112)^(k==1);
        if(k==2)X=EX_SIZE-1-X;
    }else{
        if(k==0?m0==0:k==1?(m1==0||m2==0||m3==0):m4==0)return 255;
        use_b=k==0?m0>=0:k==1?(m1<0||(m2>=0&&m3<0)):m4<0;
    }
    /* 224 / 384 = 7 / 12. Clamp the two outer half-pixels only. */
    int u=ex_clip((2*X+1)*7-12,0,223*24);
    int v=ex_clip((2*Y+1)*7-12,0,223*24);
    int ix=ex_clip(u/24,0,222),iy=ex_clip(v/24,0,222);
    int i=u-ix*24,j=v-iy*24;
    const uint8_t *p=(use_b?b:a)+iy*224+ix;
    int top=p[0]*(24-i)+p[1]*i,bot=p[224]*(24-i)+p[225]*i;
    int tone=(top*(24-j)+bot*j+288)/576;
    int l=ex_clip((tone-128)*9/8+128,0,255);
    return 10+(l*200>>8);
}
static void ex_render_square(const uint8_t *a,const uint8_t *b,uint8_t *out,int stride,int mode,int k){
    for(int y=0;y<EX_SIZE;y++){
        for(int x=0;x<EX_SIZE;x++)out[y*stride+x]=ex_sample(a,b,mode,k,x,y);
        if(!(y&7))EX_POLL();
    }
}
#endif
