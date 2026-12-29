# the colours of the settings menu and the launcher, read from the sources: every text must stand out from what is behind it (4.5:1)
import os,re,sys
H=os.path.expanduser('~/quintet/'); M='/src/quintet_menu.c'
MENU={'default':'soulblazerecomp'+M,'sb':'soulblazerecomp/src/sb_menu.c','iog':'babel/src/iog_settings.c','tn':'tnrecomp/src/main.c'}
def lum(h): c=[int(h[k:k+2],16)/255 for k in(0,2,4)]; c=[v/12.92 if v<=.03928 else ((v+.055)/1.055)**2.4 for v in c]; return .2126*c[0]+.7152*c[1]+.0722*c[2]
def con(a,b): a,b=lum(a),lum(b); return (max(a,b)+.05)/(min(a,b)+.05)
def palette(t): t=t[t.index('static const QmPalette k'):]; return dict(re.findall(r'\.(\w+) = 0x([0-9A-F]{6})',t[:t.index('};')]))
def theme(t,name): t=t[t.index(name):]; return dict(re.findall(r't\.(\w+)\s*= lng_rgba\([^)]*\);\s*// #([0-9A-F]{6})',t[:t.index('return t;')]))
def faults(P):
    L=[(f,b) for b in('bg','stripe') for f in('text','mid','dim','title','value','on','alarm')]+[(f,'row') for f in('sel','sel_value','sel_off','on','alarm')]
    return [f'{f} on {b} {con(P[f],P[b]):.1f}' for f,b in L if con(P[f],P[b])<4.5]
def tfaults(T):
    L=[(f,b) for b in('background','background2','panel') for f in('text','text_muted','accent2','good','warn')]+[('text',b) for b in('control','control_hovered','panel_hovered')]+[('text_muted','control'),('accent_text','accent'),('accent_text','accent_dim')]
    return [f'{f} on {b} {con(T[f],T[b]):.1f}' for f,b in L if con(T[f],T[b])<4.5]
rd=lambda p:open(H+p,encoding='utf-8').read(); bad=0
for g,p in MENU.items():
    P=palette(rd(p)); assert len(P)==15,(g,len(P)); f=faults(P); print('menu    ',g,'ok' if not f else f); bad+=bool(f) and g!='default'      # (the default is the old look, kept as it was)
R='/recomp-ui/src/common/launcher_theme.h'
for g,T in (('sb',theme(rd('soulblazerecomp'+R),'LauncherTheme launcher_theme_gunman')),('iog',theme(rd('babel'+R),'LauncherTheme launcher_theme_gaia')),('tn',dict(re.findall(r'^(\w+) = #([0-9A-F]{6})',rd('tnrecomp/launcher_assets/theme_game.ini'),re.M)))):
    assert len(T)==16,(g,len(T)); f=tfaults(T); print('launcher',g,'ok' if not f else f); bad+=bool(f)
P=palette(rd(MENU['tn'])); assert faults(dict(P,sel_value=P['value'])) and tfaults(dict(T,accent_dim='AD6921',accent_text='291810')); print('faulty colours are noticed')
sys.exit(bad)
