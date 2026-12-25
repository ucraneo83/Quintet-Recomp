from edge import *
import collections
pp.EXE=H+"/old/sb_dbg"
ids=[a[2] for a in sel(sys.argv[1])]
def f(i):
    a=[a for a in SP if a[2]==i][0]; go(a,"hd","left"); return i,[l.split() for l in open(f"{H}/runs/hd_{i:02x}l/log.txt",errors="replace") if l.startswith("HD ")]
with ThreadPoolExecutor(6) as p:
    for i,L in p.map(f,ids):
        if not L: continue
        print("%02x"%i,"hdma scroll writes",len(L)); by=collections.OrderedDict()
        for l in L: by.setdefault(l[7],[]).append((l[3],int(l[5])))
        for c in list(by)[-20::4]:
            v=by[c]; r=[]
            for x in v[:480]:
                if not r or r[-1]!=x: r.append(x)
            print("  cam",c,len(v),' '.join(f"{a}:{b}" for a,b in r[:24]))
