#include "job.h"
static void print_game(int ok){
    if(!ok){print_rejected(PRINT_UNAVAILABLE,part+1,part==2?PST_POST_FEED_LINES:EX_GAP);return;}
    char status[26];
    snprintf(status,sizeof status,LANG("IMPRESSION %u SUR 3","PRINTING %u OF 3"),part+1);
    notice(status);

    if(!pc_job(part+1,pc_gap(part,3,EX_GAP)))return;
    printf("PD1000 print %s lines %u feed %u strobes %u heat %u%%\n",pst_outcome_name[last.outcome],
        last.lines_printed,last.lines_fed,last.strobes,photo_info.heated_percent);
    printf("PD1000 continuous ticks %lu supply %lu therm %u paper %u\n",
        (unsigned long)(last.t_print_end-last.t_print_start),(unsigned long)(last.t_off-last.t_on),
        last.therm_line_reads,last.paper_halflines_checked);

}
