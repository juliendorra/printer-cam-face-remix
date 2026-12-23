#ifndef EX_TRACKER_H
#define EX_TRACKER_H
#include "model.h"
/* Pico v6 decision trees, 468 x 448 bytes. Coordinates are fractions
 * of the face box. Keep the hot path entirely integer on the JT5295. */
typedef struct {int x,y,s,q;} ExBox;
static int ex_get(const uint8_t *g,int x,int y){
    return g[ex_clip(y,0,239)*320+ex_clip(x,0,319)];
}
static int ex_score(const uint8_t *g,int cx,int cy,int scale){
    const uint8_t *base=g+cy*320+cx;
    int acc=0,threshold=0;
    int edge=cx<scale/2 || cy<scale/2 || cx>320-scale/2 || cy>240-scale/2;
    for(const uint8_t *tree=ex_faces+24;tree<ex_faces+sizeof ex_faces;tree+=448){
        unsigned index=1;
        for(int k=0;k<6;k++){
            const int8_t *p=(const int8_t *)tree+4*(index-1);
            int a=((p[0]*scale)>>8)*320+((p[1]*scale)>>8);
            int b=((p[2]*scale)>>8)*320+((p[3]*scale)>>8);
            int diff=edge?ex_get(g,cx+((p[1]*scale)>>8),cy+((p[0]*scale)>>8))
                         -ex_get(g,cx+((p[3]*scale)>>8),cy+((p[2]*scale)>>8)):base[a]-base[b];
            index=2*index+(diff<=(int8_t)tree[252+index]);
        }
        const uint8_t *v=tree+316+2*(index-64);
        acc+=(int16_t)(v[0]|(v[1]<<8));
        threshold=(int32_t)(tree[444]|tree[445]<<8|tree[446]<<16|(uint32_t)tree[447]<<24);
        if(acc<=threshold)return 0;
    }
    return acc-threshold;
}
static ExBox ex_search(const uint8_t *g,ExBox prev){
    ExBox winner={0};
    static const int sizes[]={248,210,178,150,126,104,86};
    for(int i=0;i<7;i++){
        int s=sizes[i],step=s/10;
        if(prev.s && ex_abs(prev.s-s)>prev.s/4)continue;
        int rx=prev.s?s/6:ex_clip(180-s/2,0,85);
        int ry=prev.s?s/6:ex_clip(156-s/2,0,65);
        int x0=prev.s?prev.x:160,y0=prev.s?prev.y:124;
        for(int y=y0-ry/step*step;y<=y0+ry;y+=step){
            if(y<42||y>198)continue;
            for(int x=x0-rx/step*step;x<=x0+rx;x+=step){
                if(x<50||x>270)continue;
                int q=ex_score(g,x,y,s);
                if(q>winner.q)winner=(ExBox){x,y,s,q};
            }
        }
        EX_POLL();
    }
    return winner;
}
static int ex_square(int x){return x*ex_abs(x);}
/* Pigo puploc, 5 stages of 20 trees with signed companded leaves. */
static void ex_eye_loc(const uint8_t *g,int *x,int *y,int s){
    const int8_t *tree=(const int8_t *)ex_pupils;
    int u=*x*256,v=*y*256;
    for(int stage=0;stage<5;stage++){
        int du=0,dv=0;
        for(int i=0;i<20;i++,tree+=6140){
            int node=0;
            for(int j=0;j<10;j++){
                const int8_t *p=tree+4*node;
                int a=ex_get(g,(u+p[1]*s)>>8,(v+p[0]*s)>>8);
                int b=ex_get(g,(u+p[3]*s)>>8,(v+p[2]*s)>>8);
                node=2*node+1+(a>b);
            }
            const int8_t *leaf=tree+4092+(node-1023)*2;
            dv+=ex_square(leaf[0]);du+=ex_square(leaf[1]);
        }
        u+=du*s/128;v+=dv*s/128;s=(4*s+2)/5;
    }
    *x=(u+128)>>8;*y=(v+128)>>8;
}
static int ex_median(int *p,int n){
    for(int i=1;i<n;i++){
        int v=p[i],j=i;
        while(j && v<p[j-1]){p[j]=p[j-1];j--;}
        p[j]=v;
    }
    return p[n/2];
}
static ExEyes ex_localize(const uint8_t *g,ExBox f,int n){
    if(!f.s)return (ExEyes){0};
    int u[2],v[2];
    for(int k=0;k<2;k++){
        int x[9],y[9];
        for(int i=0;i<n;i++){
            static const int ox[]={0,1,-1,0,0,1,-1,1,-1},oy[]={0,0,0,1,-1,1,1,-1,-1};
            x[i]=f.x+(k?1:-1)*f.s*18/100+ox[i]*f.s/24;
            y[i]=f.y-f.s*14/100+oy[i]*f.s/24;
            ex_eye_loc(g,x+i,y+i,f.s*35/100);
        }
        u[k]=ex_median(x,n);v[k]=ex_median(y,n);
        EX_POLL();
    }
    return (ExEyes){u[0],v[0],u[1],v[1],f.q};
}
typedef struct {ExBox box;ExEyes eyes;int hits;} ExTrack;
static int ex_valid(ExEyes e,ExBox f){
    int d=e.rx-e.lx;
    if(f.q<8200 || d<30 || d>126 || d*100<f.s*25 || d*100>f.s*52 ||
       2*ex_abs(e.ry-e.ly)>d || e.lx<8 || e.rx>311 || e.ly<18 || e.ry<18 ||
       e.ly>196 || e.ry>196)return 0;
    int dy=f.y-(e.ly+e.ry)/2;
    return dy>=0 && dy*100<=f.s*24 && ex_abs(f.x-(e.lx+e.rx)/2)*100<=f.s*13;
}
static ExEyes ex_detect(const uint8_t *g,ExBox *box,int samples){
    ExBox f=ex_search(g,*box);
    if(f.q<8200 && box->s)f=ex_search(g,(ExBox){0});
    *box=f;
    if(f.q<8200)return (ExEyes){0};
    ExEyes e=ex_localize(g,f,samples);
    return ex_valid(e,f)?e:(ExEyes){0};
}
static ExEyes ex_find(const uint8_t *g){
    ExBox box={0};return ex_detect(g,&box,9);
}
static int ex_follow(ExTrack *t,const uint8_t *g){
    ExEyes old=t->eyes,e=ex_detect(g,&t->box,5);
    if(!e.confidence){*t=(ExTrack){0};return 0;}
    int delta=ex_abs(old.lx-e.lx)+ex_abs(old.ly-e.ly)+ex_abs(old.rx-e.rx)+ex_abs(old.ry-e.ry);
    if(t->hits && delta<=e.rx-e.lx){
        e.lx=(old.lx+e.lx+1)/2;e.ly=(old.ly+e.ly+1)/2;
        e.rx=(old.rx+e.rx+1)/2;e.ry=(old.ry+e.ry+1)/2;
        t->hits=2;
    }else t->hits=1;
    t->eyes=e;
    return t->hits==2;
}
#endif
