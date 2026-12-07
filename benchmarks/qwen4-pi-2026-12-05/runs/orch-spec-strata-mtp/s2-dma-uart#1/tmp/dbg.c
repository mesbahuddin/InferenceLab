#include <stdio.h>
#include "stm32f4xx.h"
#include "../answer.c"
#define BUF 256
int main(void){
    uart_rx_init(115200,5,6);
    /* replicate: align(3), 37 writes, then 5 laps */
    s_rd_pos=3; s_wr_pos=3; mock_dma1_stream5.NDTR=BUF-3; mock_dma1.HISR=0;
    for(int i=0;i<37;i++){ uint32_t n=mock_dma1_stream5.NDTR; s_rx_buf[BUF-n]=0; mock_dma1_stream5.NDTR=n?n-1:BUF; }
    printf("after37: wr=%u ndtr=%u\n", s_wr_pos, mock_dma1_stream5.NDTR);
    mock_usart2.SR|=USART_SR_IDLE_Msk; USART2_IRQHandler(); mock_usart2.SR=0;
    printf("after idle: wr=%u avail=%u\n", s_wr_pos, (unsigned)uart_rx_available());
    uint32_t rd=s_rd_pos;
    for(int lap=0; lap<5; lap++){
        for(int i=0;i<128;i++){ uint32_t n=mock_dma1_stream5.NDTR; uint32_t idx=BUF-n; s_rx_buf[idx]=0;
            if(n==1){mock_dma1_stream5.NDTR=BUF; mock_dma1.HISR|=DMA_HISR_TCIF5_Msk;} else {mock_dma1_stream5.NDTR=n-1; if(n-1==128) mock_dma1.HISR|=DMA_HISR_HTIF5_Msk;}
            if(mock_dma1.HISR&(DMA_HISR_TCIF5_Msk|DMA_HISR_HTIF5_Msk)){ DMA1_Stream5_IRQHandler(); mock_dma1.HISR&=~(DMA_HISR_TCIF5_Msk|DMA_HISR_HTIF5_Msk|DMA_HISR_TEIF5_Msk); }
        }
        size_t n1=uart_rx_read((uint8_t*)0==0? (uint8_t[1024]){0}:0, 150);
        printf("lap%d firsthalf: wr=%u consumed_before=%u avail=%u rd=%u\n", lap, s_wr_pos, rd, (unsigned)uart_rx_available(), s_rd_pos);
        rd += n1; s_rd_pos = rd;
        for(int i=0;i<128;i++){ uint32_t n=mock_dma1_stream5.NDTR; uint32_t idx=BUF-n; s_rx_buf[idx]=0;
            if(n==1){mock_dma1_stream5.NDTR=BUF; mock_dma1.HISR|=DMA_HISR_TCIF5_Msk;} else {mock_dma1_stream5.NDTR=n-1; if(n-1==128) mock_dma1.HISR|=DMA_HISR_HTIF5_Msk;}
            if(mock_dma1.HISR&(DMA_HISR_TCIF5_Msk|DMA_HISR_HTIF5_Msk)){ DMA1_Stream5_IRQHandler(); mock_dma1.HISR&=~(DMA_HISR_TCIF5_Msk|DMA_HISR_HTIF5_Msk|DMA_HISR_TEIF5_Msk); }
        }
        size_t n2=uart_rx_read((uint8_t*)0? 0:(uint8_t[1024]){0}, 150);
        printf("lap%d secondhalf: wr=%u avail=%u\n", lap, s_wr_pos, (unsigned)uart_rx_available());
        rd += n2; s_rd_pos = rd;
    }
    printf("final: wr=%u rd=%u avail=%u\n", s_wr_pos, s_rd_pos, (unsigned)uart_rx_available());
    return 0;
}
