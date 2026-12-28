# small 65816 disassembler for the user's own ROMs: dis.py rom bank:addr n [m x]
import sys,os
T="""BRK b|ORA (d,x)|COP b|ORA d,s|TSB d|ORA d|ASL d|ORA [d]|PHP|ORA #m|ASL|PHD|TSB a|ORA a|ASL a|ORA l|BPL r|ORA (d),y|ORA (d)|ORA (d,s),y|TRB d|ORA d,x|ASL d,x|ORA [d],y|CLC|ORA a,y|INC|TCS|TRB a|ORA a,x|ASL a,x|ORA l,x|JSR a|AND (d,x)|JSL l|AND d,s|BIT d|AND d|ROL d|AND [d]|PLP|AND #m|ROL|PLD|BIT a|AND a|ROL a|AND l|BMI r|AND (d),y|AND (d)|AND (d,s),y|BIT d,x|AND d,x|ROL d,x|AND [d],y|SEC|AND a,y|DEC|TSC|BIT a,x|AND a,x|ROL a,x|AND l,x|RTI|EOR (d,x)|WDM b|EOR d,s|MVP w|EOR d|LSR d|EOR [d]|PHA|EOR #m|LSR|PHK|JMP a|EOR a|LSR a|EOR l|BVC r|EOR (d),y|EOR (d)|EOR (d,s),y|MVN w|EOR d,x|LSR d,x|EOR [d],y|CLI|EOR a,y|PHY|TCD|JML l|EOR a,x|LSR a,x|EOR l,x|RTS|ADC (d,x)|PER R|ADC d,s|STZ d|ADC d|ROR d|ADC [d]|PLA|ADC #m|ROR|RTL|JMP (a)|ADC a|ROR a|ADC l|BVS r|ADC (d),y|ADC (d)|ADC (d,s),y|STZ d,x|ADC d,x|ROR d,x|ADC [d],y|SEI|ADC a,y|PLY|TDC|JMP (a,x)|ADC a,x|ROR a,x|ADC l,x|BRA r|STA (d,x)|BRL R|STA d,s|STY d|STA d|STX d|STA [d]|DEY|BIT #m|TXA|PHB|STY a|STA a|STX a|STA l|BCC r|STA (d),y|STA (d)|STA (d,s),y|STY d,x|STA d,x|STX d,y|STA [d],y|TYA|STA a,y|TXS|TXY|STZ a|STA a,x|STZ a,x|STA l,x|LDY #x|LDA (d,x)|LDX #x|LDA d,s|LDY d|LDA d|LDX d|LDA [d]|TAY|LDA #m|TAX|PLB|LDY a|LDA a|LDX a|LDA l|BCS r|LDA (d),y|LDA (d)|LDA (d,s),y|LDY d,x|LDA d,x|LDX d,y|LDA [d],y|CLV|LDA a,y|TSX|TYX|LDY a,x|LDA a,x|LDX a,y|LDA l,x|CPY #x|CMP (d,x)|REP b|CMP d,s|CPY d|CMP d|DEC d|CMP [d]|INY|CMP #m|DEX|WAI|CPY a|CMP a|DEC a|CMP l|BNE r|CMP (d),y|CMP (d)|CMP (d,s),y|PEI d|CMP d,x|DEC d,x|CMP [d],y|CLD|CMP a,y|PHX|STP|JML [a]|CMP a,x|DEC a,x|CMP l,x|CPX #x|SBC (d,x)|SEP b|SBC d,s|CPX d|SBC d|INC d|SBC [d]|INX|SBC #m|NOP|XBA|CPX a|SBC a|INC a|SBC l|BEQ r|SBC (d),y|SBC (d)|SBC (d,s),y|PEA a|SBC d,x|INC d,x|SBC [d],y|SED|SBC a,y|PLX|XCE|JSR (a,x)|SBC a,x|INC a,x|SBC l,x""".split('|')
def dis(R,off,n,m=1,x=1,hirom=False,bank=None,stop=False):
    o=[]; pc=off
    for _ in range(n):
        op=R[pc]; t=T[op].split(' ',1); a=t[1] if len(t)>1 else ''; k=a.strip('()[]').split(',')[0].strip(')]') if a else ''
        L={'':0,'b':1,'d':1,'r':1,'R':2,'a':2,'w':2,'l':3,'#m':2-m,'#x':2-x}[k]; v=int.from_bytes(R[pc+1:pc+1+L],'little')
        ad=(lambda q:(q//0x8000 if not hirom else q>>16)<<16|(0x8000+q%0x8000 if not hirom else q&0xffff))
        if k=='r': s='%04X'%((ad(pc)+2+(v-256 if v>127 else v))&0xffff)
        elif k=='R': s='%04X'%((ad(pc)+3+(v-65536 if v>32767 else v))&0xffff)
        else: s='%0*X'%(L*2,v) if L else ''
        txt=t[0]+(' '+(a.replace(k,('#$' if k[0]=='#' else '$')+s,1)) if a else '')
        o.append('%06X %-9s %s'%(ad(pc),R[pc:pc+1+L].hex(),txt))
        if t[0]=='REP': m,x=(0 if v&0x20 else m),(0 if v&0x10 else x)
        if t[0]=='SEP': m,x=(1 if v&0x20 else m),(1 if v&0x10 else x)
        pc+=1+L
        if stop and t[0] in('RTS','RTL','RTI'): break
    return o
if __name__=='__main__':
    R=open(os.path.expanduser(f'~/quintet/roms/{sys.argv[1]}.sfc'),'rb').read(); b,a=sys.argv[2].split(':'); b,a=int(b,16),int(a,16); hi=sys.argv[1].startswith(('tn','iog'))
    off=((b&0x3f)<<16|a) if hi else ((b&0x7f)*0x8000+(a&0x7fff)); f=[int(v) for v in sys.argv[4:6]] or [1,1]
    print('\n'.join(dis(R,off,int(sys.argv[3]),*f,hirom=hi)))
