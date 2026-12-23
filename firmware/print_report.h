/* Diagnostic build only. Called after pst_job has powered down and the
 * guard has checked supply, strobe and phases. No driver calls here. */
static const char *report_reason(void){
    switch(last.outcome){
    case PST_DONE: return LANG("CYCLE TERMIN@","CYCLE FINISHED");
    case PST_PAPER_OUT: case PST_REFUSED_NO_PAPER: return LANG("SIGNAL PAPIER","PAPER SENSOR");
    case PST_REFUSED_HOT: case PST_STOPPED_HOT: return LANG("SURCHAUFFE","HEAD TOO HOT");
    case PST_STOPPED_THERM: case PST_REFUSED_THERM: return LANG("SONDE THERMIQUE","THERMAL SENSOR");
    case PST_CAPPED: return last.lines_printed==SLIP_WIDTH?
        LANG("D@LAI AVANCE","FEED TIME LIMIT"):LANG("D@LAI IMPRESSION","PRINT TIME LIMIT");
    case PST_STOPPED_BUDGET: return LANG("LIMITE CHAUFFE","HEAT BUDGET");
    case PST_STOPPED_STROBE: return LANG("IMPULSION REFUS@E","STROBE REFUSED");
    case PST_REFUSED_PINS: return LANG("BROCHES","PIN CHECK");
    case PST_REFUSED_BUFFER: return LANG("IMAGE REFUS@E","IMAGE REFUSED");
    default: return LANG("AUCUN CYCLE","NO CYCLE");
    }
}
static void report_draw(void){
    char s[32];
    box(rgb,0,0,320,240,INK);
    snprintf(s,sizeof s,LANG("PHOTO %u SUR 3","PHOTO %u OF 3"),part+1);
    center(13,s,CYAN);
    center(47,report_reason(),MINT);
    snprintf(s,sizeof s,LANG("LIGNES %u SUR %u","LINES %u OF %u"),last.lines_printed,SLIP_WIDTH);
    center(83,s,255);
    snprintf(s,sizeof s,LANG("AVANCE %u SUR %u","FEED %u OF %u"),last.lines_fed,last.asked_feed);
    center(108,s,255);
    unsigned ms=last.t_print_start?(unsigned)((last.t_print_end-last.t_print_start)*1000u/32768u):0;
    snprintf(s,sizeof s,"%u MS    ADC %u",ms,last.therm_line_last);
    center(140,s,CYAN);
    snprintf(s,sizeof s,"CODE %u",(unsigned)last.outcome);
    center(166,s,CYAN);
    center(211,LANG("POWER 3S   M LANGUE","POWER 3S   M LANGUAGE"),255);
    present();display_idle();
}
/* One attempt per session. A held PRINT can never repeat the job. */
static void print_report(void){
    uint32_t since=ms_now();
    int released=0;
    report_draw();
    for(;;){
        poll();
        struct apx_buttons_info keys;
        apx_buttons_get_info(&keys);
        if(keys.state!=APX_BUTTON_POWER)since=ms_now();
        else if(ms_now()-since>=POWER_OFF_MS)apx_power_off();
        if(!keys.state)released=1;
        else if(released){
            released=0;
            if(keys.state==APX_BUTTON_MODE){fr^=1;report_draw();}
        }
    }
}
