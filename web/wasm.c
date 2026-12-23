#include "exquis.h"
static uint8_t input[2][320*240],aligned[2][224*224],paper[EX_STRIDE*EX_SIZE];
static ExEyes markers[2];
uint8_t *frame(unsigned i){return input[i&1];}
ExEyes *locate(unsigned i){
    i&=1; markers[i]=ex_find(input[i]);return markers+i;
}
uint8_t *compose(unsigned mode){
    for(int i=0;i<2;i++)if(!markers[i].confidence||!ex_align(input[i],markers[i],aligned[i]))return 0;
    for(unsigned i=0;i<sizeof paper;i++)paper[i]=255;
    for(int k=0;k<3;k++)ex_render_square(aligned[0],aligned[1],paper+k*(EX_SIZE+EX_GAP),EX_STRIDE,mode,k);
    return paper;
}
void clear_frames(void){
    for(unsigned i=0;i<sizeof input;i++)((uint8_t*)input)[i]=0;
    for(unsigned i=0;i<sizeof aligned;i++)((uint8_t*)aligned)[i]=0;
    for(unsigned i=0;i<sizeof paper;i++)paper[i]=0;
    for(unsigned i=0;i<2;i++)markers[i]=(ExEyes){0};
}
static ExTrack track;
void reset_track(void){track=(ExTrack){0};}
ExEyes *follow(unsigned i){
    return ex_follow(&track,input[i&1])?&track.eyes:0;
}
uint8_t *portrait(unsigned i){return aligned[i&1];}
