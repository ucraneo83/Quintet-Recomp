"""Illusion of Gaia: the port's four cheats are gone. A cheat left on by an older version is ignored, with and without that version's
mods folder still there, and the game starts.   python3 oldcheats.py [an older program, which must fail]   (WSL, qt.py's saves)"""
import sys; from qt import *
M=subprocess.run(['git','-C',H+'/babel','show','HEAD:mods/preloaded/packages/iog.cheats/1.0.0/manifest.toml'],capture_output=True,check=True).stdout
S='format_version = 1\n\n[[package]]\nid = "iog.cheats"\nversion = "1.0.0"\n'+''.join(f'\n[[feature]]\npackage_id = "iog.cheats"\nid = "{k}"\nenabled = true\n' for k in ('dp','infinite_hp','stats'))
P='wait 30\nloadstate 2\nwait 80\npoke ace 0300\nwait 1\npoke ad6 0000\nwait 1\npoke ade 0100\nwait 1\npoke adc 0000\nwait 40\ndump a\nquit\n'
W=lambda m,a:int(m[a])|int(m[a+1])<<8; f=seed('iog'); bad=0; old=sys.argv[1:]
for tag,x in (('no setting',{}),('setting',{'mods/preloaded/state.toml':S}),('setting and old folder',{'mods/preloaded/state.toml':S,'mods/preloaded/packages/iog.cheats/1.0.0/manifest.toml':M})):
    rc,d,o=run('iog','oldcheats',P,files=dict(f,**x),env={'OLDEXE':old[0]} if old else None); p=d+'/dump/a.wram.bin'
    if not os.path.exists(p): print('FAULT',tag,'| exit',rc,'|',[l for l in o.splitlines() if 'mods' in l][-2:]); bad+=1; continue
    m=np.fromfile(p,np.uint8); v=[W(m,a) for a in (0xace,0xad6,0xade,0xadc)]; good=v==[3,0,1,0]; bad+=not good
    print('ok   ' if good else 'FAULT',tag,'| exit',rc,'| HP, DP, strength, defence',v,'of max HP',W(m,0xaca))
print('faults:',bad); sys.exit(bad>0)
