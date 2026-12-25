from edge import *
a=[a for a in SP if a[2]==0x3e][0]; n,s,i,mw,_,x,y=a[:7]; SAV=open(H+'/runs/base/app/saves/save1.sav','rb').read(); CFG=open(H+'/runs/base/app/config.ini').read().replace('WindowSize = Auto','WindowSize = 1280x800'); M=[]
for exe in ('sb_new6','../soulblazerecomp/build-rc/SoulBlazerSNESRecomp'):
    pp.EXE=H+'/old/'+exe
    L='turbo on\nloadstate 1\n'+script([(10,'poke',0x1b88,'28002800',1),(13,'poke',0x37c,le(11*16)+le(y*16)+'00',1),(16,'poke',0x318,'%02x%02x'%(s,n),1),(200,'press','left',60),(270,'press','right',50),(330,'dump','p'),(331,'press','left',80),(420,'dump','q')],2)+'quit\n'
    rc,o,t,d=pp.port('skymem',L,files={'saves/save1.sav':SAV,'config.ini':CFG,'sb_menu.ini':setini(0,0)},timeout=100); M.append([open(f'{d}/dump/{k}.wram.bin','rb').read() for k in 'pq'])
for k in (0,1): print('dump',k,'map',M[0][k][0x314],M[0][k][0x316],'bytes that differ',sum(a!=b for a,b in zip(M[0][k],M[1][k])),[hex(q) for q in range(0x20000) if M[0][k][q]!=M[1][k][q]][:8])
