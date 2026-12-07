import numpy as np
W,H=900,560
SEA=430   # y where the water starts
NEST=np.array([450.,60.])
def run(seed,sync=True,N=120,G=4,steps=1080,vt=1.1,vg=3.4,hold=70,spread=None):
    rng=np.random.default_rng(seed)
    if sync: emerge=np.sort(rng.integers(0,60,N))
    else: emerge=np.sort(rng.integers(0,680,N))
    P=np.repeat(NEST[None],N,0)+rng.normal(0,8,(N,2)); A=np.pi/2+rng.normal(0,0.35,N)
    st=np.zeros(N,int)   # 0 in nest,1 crawling,2 safe in sea,3 eaten
    GP=rng.uniform([100,80],[800,380],(G,2)); GA=rng.uniform(0,2*np.pi,G); busy=np.zeros(G,int); held=-np.ones(G,int)
    frames=[];hist=[]
    for t in range(steps):
        st[(st==0)&(emerge<=t)]=1
        c=st==1
        A[c]+=rng.normal(0,0.08,c.sum()); A[c]=0.85*A[c]+0.15*(np.pi/2)
        P[c]+=vt*np.stack([np.cos(A[c]),np.sin(A[c])],1)
        P[c,0]=np.clip(P[c,0],5,W-5)
        st[c&(P[:,1]>=SEA)]=2
        for g in range(G):
            if busy[g]>0:
                busy[g]-=1; GA[g]+=0.05; GP[g]+=1.2*np.array([np.cos(GA[g]),np.sin(GA[g])])
                GP[g]=np.clip(GP[g],[40,40],[W-40,H-40])
                if held[g]>=0: P[held[g]]=GP[g]+[0,6]
                continue
            held[g]=-1
            idx=np.where(st==1)[0]
            if len(idx):
                d=np.hypot(*(P[idx]-GP[g]).T); j=idx[d.argmin()]
                dv=P[j]-GP[g]; ang=np.arctan2(dv[1],dv[0]); da=(ang-GA[g]+np.pi)%(2*np.pi)-np.pi
                GA[g]+=np.clip(da,-0.15,0.15)
                if d.min()<8: st[j]=3; busy[g]=hold; held[g]=j
            else: GA[g]+=rng.normal(0,0.1)
            GP[g]+=vg*np.array([np.cos(GA[g]),np.sin(GA[g])])
            if not(40<GP[g,0]<W-40 and 40<GP[g,1]<H-40): GA[g]+=np.pi; GP[g]=np.clip(GP[g],[40,40],[W-40,H-40])
        frames.append((P.copy(),st.copy(),GP.copy(),GA.copy(),busy.copy()))
        hist.append(((st==2).sum(),(st==3).sum()))
    return frames,np.array(hist)
if __name__=="__main__":
    for s in (1,2,3):
        r=[]
        for k in range(10):
            a=run(s*100+k,False)[1][-1]; b=run(s*100+k,True)[1][-1]; r.append((int(a[0]),int(b[0])))
        A=[x for x,_ in r]; B=[y for _,y in r]
        print(s,'spread',min(A),max(A),np.mean(A),'sync',min(B),max(B),np.mean(B))
