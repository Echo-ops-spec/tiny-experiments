import numpy as np
W,H=900,560
def run(seed,memory=True,N=12,steps=1080,v=1.5,sight=110,K=7):
    rng=np.random.default_rng(seed)
    holes=rng.uniform([60,60],[W-60,H-60],(K,2))
    start=np.array([W/2,H/2])+rng.normal(0,40,2)
    # waterholes dry up one after another during the drought; the farthest one never dries
    d0=np.hypot(*(holes-start).T); order=np.argsort(d0)
    dry=np.full(K,1e9); far=order[-1]
    for r,k in enumerate(order[:-1]): dry[k]=rng.uniform(80,700)
    C=start.copy(); A=rng.uniform(0,2*np.pi); goal=-1; tried=set()
    tol=rng.uniform(260,420,N); thirst=np.zeros(N); alive=np.ones(N,bool)
    off=rng.normal(0,16,(N,2)); frames=[];hist=[]
    for t in range(steps):
        wet=dry>t
        dh=np.hypot(*(holes-C).T)
        drinking=(wet&(dh<28)).any()
        if drinking: thirst[:]=0; goal=-1; tried=set()
        else:
            thirst+=1
            if memory:
                # the old matriarch remembers from past droughts which waterhole never dries, and leads the herd there
                goal=far
                v_=holes[goal]-C; A=np.arctan2(v_[1],v_[0])
            else:
                seen=[k for k in range(K) if wet[k] and dh[k]<sight]
                if seen:
                    k=min(seen,key=lambda k:dh[k]); v_=holes[k]-C; A=np.arctan2(v_[1],v_[0])
                else: A+=rng.normal(0,0.12)
            C+=v*np.array([np.cos(A),np.sin(A)])
            if not(30<C[0]<W-30): A=np.pi-A
            if not(30<C[1]<H-30): A=-A
            C=np.clip(C,30,[W-30,H-30])
        alive&=thirst<tol
        frames.append((C.copy(),off.copy(),alive.copy(),wet.copy(),thirst.copy()/tol,goal if memory else -1))
        hist.append(alive.sum())
    return frames,np.array(hist),holes
if __name__=="__main__":
    for s in (1,2,3):
        a=[int(run(s*100+k,False)[1][-1]) for k in range(10)]; b=[int(run(s*100+k,True)[1][-1]) for k in range(10)]
        print(s,'young',a,'| matriarch',b)
