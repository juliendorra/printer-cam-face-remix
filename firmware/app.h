/* Cadavre exquis, Vision Print 211646. Two separate exposures. Only a
 * fresh PRINT keypress on the triptych can start the guarded print job. */
#include "lcd.h"
#define LANG(a,b) (fr?(a):(b))
#define BANK __attribute__((section(".jpeg_buffer"),aligned(32)))
#define EX_POLL() poll()
#define EX_MODEL(s) __attribute__((section(s),aligned(32)))
#include "exquis.h"
static ExTrack track;
enum { SLIP_WIDTH=EX_SIZE, INK=256, MINT=257, CYAN=258 };
static uint16_t rgb[320*240] BANK;
static uint16_t greys[256];
static uint8_t portrait[2][224*224] BANK;
static unsigned fr=1,detail,mode,part;
static uint32_t last_frame,deadline;
#include "panel.h"
#include "shutdown.h"
#include "guarded_print.h"

static void game_init(void){
    init_panel();
    for(unsigned i=0;i<256;i++)greys[i]=i;
    printf("EXQUIS RAM %s\n",APX_BUILD_ID);
}
/* Integer ellipse with one thin contour. Keep it inside the preview. */
static void oval(int ready){
    ExEyes e=track.eyes;
    int d=e.confidence?e.rx-e.lx:66;
    int cx=e.confidence?(e.rx+e.lx)/2:160;
    int cy=e.confidence?(e.ry+e.ly)/2+d/3:120;
    int rx=d*11/10,ry=d*7/5;
    int x=rx,y=0;
    int a=rx*rx,b=ry*ry;
    while(y<=ry){
        for(int i=-1;i<=1;i+=2)for(int j=-1;j<=1;j+=2){
            int u=cx+i*x,v=cy+j*y;
            if(u>0&&u<318&&v>=24&&v<215)box(rgb,u,v,2,2,ready?MINT:255);
        }
        if(y==ry&&x==0)break;
        int sum=b*x*x+a*y*y;
        if(x>0 && sum>=a*b)x--;else y++;
    }
}
static int game_frame(const uint8_t *src){
    if(power_step)return 0;
    int b=sensor_index;
    int ready=ex_follow(&track,src);
    for(int y=24;y<216;y++){
        for(int x=0;x<320;x++)rgb[y*320+x]=greys[src[y*320+x]];
        if(!(y&31))poll();
    }
    box(rgb,0,0,320,24,INK);box(rgb,0,216,320,24,INK);
    label(rgb,9,5,b?LANG("B   VOTRE SELFIE","B   YOUR SELFIE"):LANG("A   VOTRE PARTENAIRE","A   YOUR PARTNER"),255);
    label(rgb,274,5,b?"2-2":"1-2",MINT);
    center(222,ready?LANG("PR@T A CAPTURER","READY TO CAPTURE"):
        LANG("RECHERCHE DU VISAGE","LOOKING FOR FACE"),ready?MINT:CYAN);
    oval(ready);
    present();last_frame=ms_now();
    return 0;
}
static void tile(int i,int x,int y,int size){
    for(int row=0;row<size;row++){
        for(int col=0;col<size;col++){
            int u=(2*col+1)*EX_SIZE/(2*size),v=(2*row+1)*EX_SIZE/(2*size);
            rgb[(row+y)*320+col+x]=greys[ex_sample(portrait[0],portrait[1],mode,i,u,v)];
        }
        if(!(row&15))poll();
    }
}
static void review(void){
    box(rgb,0,0,320,240,INK);
    const char *name=mode==0?LANG("BANDES","SLICES"):
                     mode==1?LANG("MOSAIQUE","MOSAIC"):LANG("MOITI@S","HALVES");
    if(detail){
        label(rgb,9,5,name,CYAN);
        char s[16];snprintf(s,sizeof s,"%u-3",detail);
        label(rgb,272,5,s,MINT);
        tile(detail-1,66,24,188);
    }else{
        label(rgb,6,9,LANG("CADAVRE EXQUIS","EXQUISITE CORPSE"),MINT);
        label(rgb,314-12*(int)strlen(name),9,name,255);
        center(34,LANG("ALIGNEMENT AUTO","AUTO ALIGNED"),CYAN);
        for(int i=0;i<3;i++){
            int x=6+i*104;
            box(rgb,x-2,57,104,104,255);
            tile(i,x,59,100);
        }
        center(170,LANG("D@CLENCHEUR   CHANGER","SHUTTER   CHANGE MODE"),CYAN);
        center(193,LANG("RETOUR   REFAIRE B","BACK   RETAKE B"),255);
    }
    label(rgb,6,220,detail?LANG("D@CL.  MODE","SHUTTER MODE"):
                          LANG("HAUT BAS ZOOM","UP DOWN ZOOM"),CYAN);
    label(rgb,180,220,LANG("IMPRIMER","PRINT"),MINT);
    box(rgb,282,225,25,5,MINT);
    for(int i=0;i<10;i++)box(rgb,298+i,217+i,6,21-2*i,MINT);
    present();
}
static void forget_pair(void){
    part=0;memset(portrait,0,sizeof portrait);memset(print_buffer,255,sizeof print_buffer);
    memset(photo_frame,0,sizeof photo_frame);
    track=(ExTrack){0};
}
static void start_side(unsigned side){
    if(state==ABORTED)return;
    track=(ExTrack){0};last_frame=0;restarts=0;
    notice(side?"B   SELFIE":LANG("A   PARTENAIRE","A   PARTNER"));
    sensor_start(side);
}
static void capture_side(void){
    if(track.hits<2)return;
    /* Scratch overlaps the unrendered receipt only during still capture. */
    uint8_t *input=print_buffer;
    unsigned b=sensor_index;
    take_photo();
    if(!photo_ok){last_frame=0;memset(photo_frame,0,sizeof photo_frame);return;}
    notice(LANG("ALIGNEMENT...","ALIGNING..."));
    for(int y=0;y<240;y++){
        const uint8_t *p=photo_frame+1280*y;
        for(int x=0;x<320;x++,p+=2)input[y*320+x]=(p[0]+p[1]+p[640]+p[641]+2)>>2;
        if(!(y&15))poll();
    }
    ExEyes e=ex_find(input);
    if(!e.confidence || !ex_align(input,e,portrait[b])){
        memset(input,0,320*240);memset(photo_frame,0,sizeof photo_frame);
        track=(ExTrack){0};last_frame=0;
        notice(LANG("VISAGE PERDU","FACE LOST"));wait_ms(450);
        live_resume();return;
    }
    printf("EXQUIS side %u auto 1\n",b);
    memset(input,0,320*240);
    memset(photo_frame,0,sizeof photo_frame);
    if(!b){start_side(1);deadline=ms_now()+60000;return;}
    mode=0;part=0;
    detail=0;review();deadline=ms_now()+60000;
    printf("EXQUIS review\n");
}
#ifdef EX_REPORT
#include "print_report.h"
#endif
/* One request, three bounded printer cycles. No capture is armed in
 * review, so reuse the idle still frame to check all three before heating. */
enum { SQUARE_BYTES=EX_SIZE*EX_SIZE, REST_TICKS=5*32768 };
_Static_assert(3*SQUARE_BYTES<=sizeof photo_frame,"three portrait rasters");

static int rest_between_photos(void){
    uint32_t start=apx_ticks();
    unsigned previous=0;
    for(;;){
        poll();
        struct apx_buttons_info keys;
        apx_buttons_get_info(&keys);
        if(keys.state==APX_BUTTON_EXIT || keys.state==APX_BUTTON_POWER){
            notice(LANG("SUITE ANNUL@E","REMAINDER CANCELLED"));
            wait_ms(900);
            return 0;
        }
        uint32_t elapsed=apx_ticks()-start;
        if(elapsed>=REST_TICKS)return 1;
        unsigned seconds=5-elapsed/32768;
        if(seconds!=previous){
            char s[26];
            box(rgb,0,0,320,240,INK);
            snprintf(s,sizeof s,LANG("PHOTO %u SUR 3","PHOTO %u OF 3"),part+2);
            center(15,s,MINT);
            tile(part+1,96,39,128);
            snprintf(s,sizeof s,LANG("SUITE DANS %u S","NEXT IN %u S"),seconds);
            center(179,s,255);
            center(211,LANG("RETOUR   ANNULER","BACK   CANCEL"),CYAN);
            present();display_idle();
            previous=seconds;
        }
    }
}

static void print_strip(int ok){
    last.outcome=PST_NOT_RUN;
    if(!ok){print_rejected(PRINT_UNAVAILABLE,1,EX_GAP);alert_choice(CLOSE_ONLY);return;}
    notice(LANG("PR@PARATION...","PREPARING..."));
    for(unsigned i=0;i<3;i++){
        uint8_t *square=photo_frame+i*SQUARE_BYTES;
        ex_render_square(portrait[0],portrait[1],square,SLIP_WIDTH,mode,i);
        pst_buffer_figures(square,SLIP_WIDTH,&photo_info);
        if(!photo_info.ok){print_rejected(PRINT_DARK,i+1,i==2?PST_POST_FEED_LINES:EX_GAP);alert_choice(CLOSE_ONLY);return;}
    }
    for(part=0;part<3;part++){
        memcpy(print_buffer,photo_frame+part*SQUARE_BYTES,SQUARE_BYTES);
        last.outcome=PST_NOT_RUN;
        print_game(ok);
        handle_print_issue(part==2?PST_POST_FEED_LINES:EX_GAP);
        if(state==ABORTED || print_problem() || part==2)return;
        if(!rest_between_photos()){issue=PRINT_NONE;last.outcome=PST_NOT_RUN;return;}
    }
}

static void game_loop(int ok){
    int released=0;
    for(;;){
        poll();
        if(state==RUNNING)preview_poll();
        struct apx_buttons_info keys;
        apx_buttons_get_info(&keys);
        uint32_t key=keys.state,now=ms_now();
        if(shutdown_hold(key,now,INK,MINT,CYAN)){forget_pair();apx_power_off();}
        if(key==APX_BUTTON_POWER){released=0;continue;}
        if(power_step){
            power_step=0;
            if(state==FROZEN)review();
            else if(state==RUNNING)last_frame=0;
            else if(state==FAILED)screen_show();
            else notice(LANG("ERREUR MAT@RIELLE","CHECK HARDWARE"));
        }
        if(state==ABORTED)continue;
        if(sensor_index&&(int32_t)(now-deadline)>=0){
            released=0;forget_pair();start_side(0);continue;
        }
        if(!key){released=1;continue;}
        if(!released)continue;
        released=0;
        if(key==APX_BUTTON_MODE){
            fr^=1;
            if(state==FROZEN)review();
        }else if(state==FROZEN){
            if(key==APX_BUTTON_PRINT){
                print_strip(ok);
                if(state==ABORTED){forget_pair();continue;}
#ifdef EX_REPORT
                if(print_problem()&&last.outcome!=PST_NOT_RUN){
                    unsigned index=part;
                    forget_pair();part=index;
                    print_report();
                }
#endif
                forget_pair();
                start_side(0);
            }else if(key==APX_BUTTON_EXIT){
                memset(portrait[1],0,sizeof portrait[1]);
                memset(print_buffer,255,sizeof print_buffer);
                track=(ExTrack){0};last_frame=0;live_resume();
                if(state!=RUNNING){
                    state=ABORTED;forget_pair();notice(LANG("ERREUR MAT@RIELLE","CHECK HARDWARE"));
                }
                deadline=ms_now()+60000;
            }else if(key==APX_BUTTON_SHUTTER){
                mode=(mode+1)%3;
                review();
                printf("EXQUIS mode %u\n",mode);
            }else if(key==APX_BUTTON_UP||key==APX_BUTTON_DOWN){
                detail=(detail+(key==APX_BUTTON_UP?1:3))%4;review();
            }
        }else if(key==APX_BUTTON_EXIT&&sensor_index){
            forget_pair();start_side(0);
        }else if(key==APX_BUTTON_SHUTTER){
            if(state==FAILED)start_side(sensor_index);
            else if(state==RUNNING&&frames>=2&&last_frame&&now-last_frame<350)capture_side();
        }
    }
}
