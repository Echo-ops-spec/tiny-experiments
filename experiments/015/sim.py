import numpy as np
W,H=900,560
def run(seed,nw=4,N=30,steps=1080,vd=3.0,vdt=1.7,vw=2.6,sight=110,eat=60):
    rng=np.random.default_rng(seed)
    D=rng.uniform([100,60],[W-60,H-60],(N,2)); DA=rng.uniform(0,2*np.pi,N); stam=np.full(N,100.); alive=np.ones(N,bool)
    WP=np.array([[40.,H/2]])+rng.normal(0,15,(nw,2)); WA=np.zeros(nw)
    busy=0; tgt=-1; caught=[]; frames=[];hist=[]
    for t in range(steps):
        idx=np.where(alive)[0]
        # wolves
        if busy>0:
            busy-=1
            if busy==0: tgt=-1
        else:
            if tgt<0 or not alive[tgt]:
                c=WP.mean(0); d=np.hypot(*(D[idx]-c).T)
                # pick the most tired visible-ish deer weighted by distance
                tgt=idx[np.argmin(d-0.8*(100-stam[idx]))]
            T=D[tgt]
            for i in range(nw):
                if nw>1:
                    # flank: each wolf aims at a point on a ring around the target, closing in
                    ang=np.arctan2(*(WP[i]-T)[::-1]); dd=np.hypot(*(WP[i]-T))
                    goal=T+np.array([np.cos(ang),np.sin(ang)])*max(0,dd-40)*0.0 if dd<60 else T+np.array([np.cos(ang+0.0),np.sin(ang)])*0
                    goal=T
                    # spread: repel from other wolves
                    rep=np.zeros(2)
                    for j in range(nw):
                        if j!=i:
                            v=WP[i]-WP[j]; r=np.hypot(*v)
                            if r<120: rep+=v/max(r,1)*(120-r)/120
                    v=(goal-WP[i]); v=v/max(np.hypot(*v),1)+0.9*rep
                else: v=T-WP[i]
                a=np.arctan2(v[1],v[0]); da=(a-WA[i]+np.pi)%(2*np.pi)-np.pi; WA[i]+=np.clip(da,-0.25,0.25)
                WP[i]+=vw*np.array([np.cos(WA[i]),np.sin(WA[i])])
            WP[:]=np.clip(WP,5,[W-5,H-5])
            dist=np.hypot(*(WP-D[tgt]).T)
            if dist.min()<9:
                alive[tgt]=False; caught.append(t); busy=eat
        # deer
        idx=np.where(alive)[0]
        for j in idx:
            v=D[j]-WP; r=np.hypot(v[:,0],v[:,1]); near=r<sight
            if near.any() and busy==0:
                f=(v[near]/r[near,None]**2).sum(0)
                # walls push back
                f+=np.array([1/max(D[j,0],5)-1/max(W-D[j,0],5),1/max(D[j,1],5)-1/max(H-D[j,1],5)])*0.8
                a=np.arctan2(f[1],f[0]); da=(a-DA[j]+np.pi)%(2*np.pi)-np.pi; DA[j]+=np.clip(da,-0.4,0.4)
                sp=vd if stam[j]>0 else vdt; stam[j]=max(0,stam[j]-1.2)
            else:
                DA[j]+=rng.normal(0,0.2); sp=0.4; stam[j]=min(100,stam[j]+0.25)
            D[j]+=sp*np.array([np.cos(DA[j]),np.sin(DA[j])])
            if not(5<D[j,0]<W-5): DA[j]=np.pi-DA[j]
            if not(5<D[j,1]<H-5): DA[j]=-DA[j]
            D[j]=np.clip(D[j],5,[W-5,H-5])
        frames.append((D.copy(),alive.copy(),stam.copy(),WP.copy(),WA.copy(),busy,tgt))
        hist.append(len(caught))
    return frames,np.array(hist)
if __name__=="__main__":
    for s in (1,2,3):
        a=[int(run(s*100+k,1)[1][-1]) for k in range(10)]; b=[int(run(s*100+k,4)[1][-1]) for k in range(10)]
        print(s,a,b)
