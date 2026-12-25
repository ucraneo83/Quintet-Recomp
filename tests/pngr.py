import zlib,struct,numpy as np
def rd(p):
    b=open(p,'rb').read(); o=8; z=b''; 
    while o<len(b):
        n,t=struct.unpack('>I4s',b[o:o+8]); v=b[o+8:o+8+n]
        if t==b'IHDR': w,h,bd,ct=struct.unpack('>IIBB',v[:10])
        if t==b'IDAT': z+=v
        o+=12+n
    c={2:3,6:4,0:1}[ct]; r=np.frombuffer(zlib.decompress(z),np.uint8).reshape(h,1+w*c); out=np.zeros((h,w*c),np.uint8); prev=np.zeros(w*c,np.int32)
    for y in range(h):
        f=r[y,0]; x=r[y,1:].astype(np.int32)
        if f==0: cur=x
        elif f==2: cur=(x+prev)&255
        elif f==1: cur=(np.cumsum(x.reshape(-1,c),0)&255).reshape(-1)
        else:
            cur=x.copy()
            for i in range(w*c):
                a=cur[i-c] if i>=c else 0; u=prev[i]
                if f==3: cur[i]=(x[i]+((a+u)>>1))&255
                else:
                    q=prev[i-c] if i>=c else 0; pp=a+u-q; pa,pb,pc=abs(pp-a),abs(pp-u),abs(pp-q); cur[i]=(x[i]+(a if pa<=pb and pa<=pc else u if pb<=pc else q))&255
        out[y]=cur; prev=cur.astype(np.int32)
    return out.reshape(h,w,c)[:,:,:3]
