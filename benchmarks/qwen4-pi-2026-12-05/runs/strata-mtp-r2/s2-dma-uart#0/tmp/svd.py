import re,sys
fn='STM32F407.svd'
txt=open(fn,encoding='utf-8',errors='replace').read()
def section(per):
    i=txt.find('<device>')
    # find peripheral block
    m=re.search(r'<peripheral>\s*<name>%s</name>.*?</peripheral>'%per, txt, re.S)
    return m.group(0) if m else ''
def regs(per, names):
    b=section(per)
    for r in re.findall(r'<register>.*?</register>', b, re.S):
        n=re.search(r'<name>(\w+)</name>',r).group(1)
        if n in names:
            off=re.search(r'<addressOffset>(0x[0-9a-fA-F]+|\d+)</addressOffset>',r)
            print('==',per,n,off.group(1) if off else '?')
            for f in re.finditer(r'<register>.*?</register>|<field>.*?</field>',r,re.S):
                pass
            # fields may be nested; just list them
            for f in re.findall(r'<field>(.*?)</field>',r,re.S):
                fnm=re.search(r'<name>(\w+)</name>',f).group(1)
                bo=re.search(r'<bitOffset>(\d+)</bitOffset>',f)
                bs=re.search(r'<bitRange>\[(\d+):(\d+)\]</bitRange>',f)
                print('   %-10s bit %s' % (fnm, bo.group(1) if bo else bs.groups()))
regs('USART1',['SR','CR1'])
regs('DMA2',['LISR'])
regs('DMA2_Channel1',[])
# DMA stream registers live in the DMA peripheral
regs('DMA2',['LISR','LIFCR'])
