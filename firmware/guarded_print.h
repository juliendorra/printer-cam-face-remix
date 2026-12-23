#include "print_alert.h"
static void print_game(int ok){
    if(!ok){print_rejected(PRINT_UNAVAILABLE,part+1,part==2?PST_POST_FEED_LINES:EX_GAP);return;}
    char status[26];
    snprintf(status,sizeof status,LANG("IMPRESSION %u SUR 3","PRINTING %u OF 3"),part+1);
    notice(status);

    // The full raster already has the stride the print loop expects.
    _Static_assert(SLIP_WIDTH<=PST_PRINT_LINES_MAX && !(SLIP_WIDTH%2),"unsupported receipt");
    pst_buffer_figures(print_buffer,SLIP_WIDTH,&photo_info);
    if(!photo_info.ok){print_rejected(PRINT_DARK,part+1,part==2?PST_POST_FEED_LINES:EX_GAP);return;}

    display_idle();capture_stop();flush_uart();
    struct apx_uart_info uart;apx_uart_get_info(&uart);
    if(uart.tx_queued||apx_display_status()!=APX_DISPLAY_READY||pst_supply_high()||pst_strobe_reads_high()||pst_phases_now()){
        pst_strobe_low();print_rejected(PRINT_BUSY,part+1,part==2?PST_POST_FEED_LINES:EX_GAP);return;
    }
    pst_job(&last,print_buffer,SLIP_WIDTH,part==2?PST_POST_FEED_LINES:EX_GAP);
    if(pst_supply_high()||pst_strobe_reads_high()||pst_phases_now()){
        pst_strobe_low();state=ABORTED;notice(LANG("ERREUR MAT@RIELLE","CHECK HARDWARE"));return;
    }
    printf("PD1000 print %s lines %u feed %u strobes %u heat %u%%\n",pst_outcome_name[last.outcome],
        last.lines_printed,last.lines_fed,last.strobes,photo_info.heated_percent);
    printf("PD1000 continuous ticks %lu supply %lu therm %u paper %u cap_ms %u\n",
        (unsigned long)(last.t_print_end-last.t_print_start),(unsigned long)(last.t_off-last.t_on),
        last.therm_line_reads,last.paper_halflines_checked,PST_PRINT_CAP_MS(SLIP_WIDTH));
    print_result(part+1,part==2?PST_POST_FEED_LINES:EX_GAP,SLIP_WIDTH);
}
