import numpy as np
W,H=900,560
def run(seed,watch=True,N=20,steps=1080,v=2.4,see=45,watchr=260,ncarc=4,meat=40):
    rng=np.random.default_rng(seed)
    P=rng.uniform([30,30],[W-30,H-30],(N,2)); A=rng.uniform(0,2*np.pi,N)
    st=np.zeros(N,int)   # 0 soaring, 1 heading down to food, 2 eating
    goal=-np.ones(N,int); fed=np.zeros(N)
    appear=np.sort(rng.integers(0,700,ncarc)); CP=rng.uniform([60,60],[W-60,H-60],(ncarc,2)); M=np.full(ncarc,float(meat)); act=np.zeros(ncarc,bool)
    frames=[];hist=[]
    for t in range(steps):
        act|=(appear<=t); act&=M>0
        for i in range(N):
            if st[i]==2:
                g=goal[i]
                if act[g]: M[g]-=0.06; fed[i]+=1
                else: st[i]=0; goal[i]=-1
                continue
            if st[i]==0:
                d=np.hypot(*(CP-P[i]).T); seen=np.where(act&(d<see))[0]
                if len(seen): st[i]=1; goal[i]=seen[d[seen].argmin()]
                elif watch:
                    # watch other vultures: if one is dropping down to food, follow it
                    dn=np.where((st>=1)&(np.hypot(*(P-P[i]).T)<watchr))[0]
                    if len(dn): st[i]=1; goal[i]=goal[dn[0]]
            if st[i]==1:
                g=goal[i]
                if not act[g]: st[i]=0; goal[i]=-1
                else:
                    vv=CP[g]-P[i]; A[i]=np.arctan2(vv[1],vv[0])
                    if np.hypot(*vv)<12: st[i]=2
            if st[i]==0: A[i]+=0.05+rng.normal(0,0.08)   # soaring in wide circles
            if st[i]!=2:
                P[i]+=v*np.array([np.cos(A[i]),np.sin(A[i])])
                if not(20<P[i,0]<W-20): A[i]=np.pi-A[i]
                if not(20<P[i,1]<H-20): A[i]=-A[i]
                P[i]=np.clip(P[i],20,[W-20,H-20])
        frames.append((P.copy(),A.copy(),st.copy(),CP.copy(),act.copy(),M.copy(),fed>0))
        hist.append(((fed>0).sum(),fed.sum()))
    return frames,np.array(hist)
if __name__=="__main__":
    for s in (1,2,3):
        a=[run(s*100+k,False)[1][-1] for k in range(10)]; b=[run(s*100+k,True)[1][-1] for k in range(10)]
        print(s,'alone fed',[int(x[0]) for x in a],'| watching fed',[int(x[0]) for x in b])
