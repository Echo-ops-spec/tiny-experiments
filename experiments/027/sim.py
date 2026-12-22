import numpy as np
W,H=900,560
RT,RB=200,370   # river band
def run(seed,together=True,N=24,C=3,steps=1080,vw=1.1,vland=1.6,vc=1.5,catch=13,rest=260,gap=30):
    rng=np.random.default_rng(seed)
    P=np.stack([rng.uniform(80,W-80,N),rng.uniform(40,170,N)],1)
    start=np.zeros(N,int) if together else rng.permutation(N)*gap
    alive=np.ones(N,bool); crossed=np.zeros(N,bool)
    CP=np.stack([rng.uniform(150,W-150,C),rng.uniform(RT+40,RB-40,C)],1); cr=np.zeros(C,int)
    lost=0; frames=[]; hist=[]; hc=[]
    for t in range(steps):
        for i in np.where(alive&~crossed)[0]:
            if t<start[i]: continue
            inw=RT-8<P[i,1]<RB+8
            P[i,1]+=(vw if inw else vland)+rng.normal(0,0.2); P[i,0]+=rng.normal(0,0.5)
            if P[i,1]>RB+40: crossed[i]=True
        for c in range(C):
            if cr[c]>0: cr[c]-=1; continue
            idx=np.where(alive&~crossed&(P[:,1]>RT)&(P[:,1]<RB))[0]
            if not len(idx): continue
            d=np.hypot(*(P[idx]-CP[c]).T); j=idx[d.argmin()]
            if d.min()<catch: alive[j]=False; lost+=1; cr[c]=rest; continue
            v=P[j]-CP[c]; CP[c]+=v/np.hypot(*v)*vc
            CP[c,1]=np.clip(CP[c,1],RT+10,RB-10)
        frames.append((P.copy(),alive.copy(),CP.copy(),cr.copy(),(t>=start)&alive&~crossed)); hist.append(lost); hc.append(int(crossed.sum()))
    return frames,(hist,hc)
if __name__=="__main__":
    for tg in (False,True):
        for g in range(3):
            r=[run(100+g*10+k,tg)[1] for k in range(10)]
            print(tg,[h[-1] for h,c in r],[c[-1] for h,c in r])
