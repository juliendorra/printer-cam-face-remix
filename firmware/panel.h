static uint32_t components[259] BANK;
static void init_panel(void){
    for(unsigned index=0;index<259;index++){
        unsigned p=index<256?(index>>3)*2049u+((index>>2)<<5):
            (index==INK?0x44:index==MINT?0xbfe9:0x5fff);
        unsigned r=(p>>11)*255/31,g=((p>>5)&63)*255/63,b=(p&31)*255/31;
        unsigned l=(77*r+150*g+29*b+128)>>8;
        components[index]=l|(r<<10)|(b<<20);
        if(!(p&4095))poll();
    }
}
static void present(void){
    display_idle();
    if(apx_display_status()!=APX_DISPLAY_READY)return;
    for(unsigned y=0;y<240;y+=2){
        for(unsigned x=0;x<320;x+=2){
            const uint16_t *src=rgb+y*320+x;
            uint32_t a=components[src[0]],b=components[src[1]];
            uint32_t c=components[src[320]],d=components[src[321]];
            uint8_t *out=panel_frame+(318-x)*PANEL_PITCH+y;
            out[PANEL_PITCH]=a;out[0]=b;
            out[PANEL_PITCH+1]=c;out[1]=d;
            uint32_t sum=a+b+c+d;
            int lum=sum&1023,red=(sum>>10)&1023,blue=sum>>20;
            unsigned k=PANEL_H*PANEL_PITCH+(159-x/2)*PANEL_PITCH+y;
            panel_frame[k]=128+(red-lum)*182/1024;
            panel_frame[k+1]=128+(blue-lum)*144/1024;
        }
        if(!(y%16))poll();
    }
    apx_display_blit_nv21(0,0,PANEL_W,PANEL_H,panel_frame,panel_frame+PANEL_PITCH*PANEL_H,PANEL_PITCH);
}
static void center(int y,const char *s,int ink){label(rgb,160-6*(int)strlen(s),y,s,ink);}
static void notice(const char *s){
    box(rgb,0,0,320,240,INK);center(112,s,MINT);present();display_idle();
}
