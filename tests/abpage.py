# the ORIGINAL game: a page of text is open; which button turns it?
from start import *
e=Retro(CORE,ROM,H+'/runs/s9x_abp'); h=held_at(new_game_inputs()); rows=[]; n=0
for stop in (2420,3000,3600,4200):
    while n<stop: e.held=h.get(n,set()); e.run(); n+=1
    e.save_state(H+'/runs/abpc.st'); e.held=set()
    for _ in range(300): e.run()
    e.save_state(H+'/runs/abp.st'); base=rfb(e).copy(); r=[base]; o=[]
    for b in ('a','b','x','y'):
        e.load_state(H+'/runs/abp.st')
        for f in range(90): e.held={BUTTONS[b]} if 5<=f<10 else set(); e.run()
        r.append(rfb(e).copy()); o.append((b,int((r[-1]!=base).any(2).sum())))
    print(stop,o); rows.append(r); e.load_state(H+'/runs/abpc.st')
sheet(rows,W+'abpage.png')
