import numpy as np
W,H=900,560
HIVE=np.array([450.,300.])
SITES=np.array([[250.,200.],[640.,420.],[300.,470.],[700.,150.],[140.,110.]])
QUAL=np.array([0.35,0.5,0.25,0.45,1.0])   # best site is the farthest one
SR=26
def run(seed,debate=True,NS=70,NB=220,steps=1400,v=4.0,quorum=18):
    rng=np.random.default_rng(seed)
    P=np.repeat(HIVE[None],NS,0)+rng.normal(0,6,(NS,2)); A=rng.uniform(0,2*np.pi,NS)
    state=np.zeros(NS,int)   # 0 rest at swarm,1 explore,2 return,3 dance,4 go to site,5 at site
    site=-np.ones(NS,int); timer=np.zeros(NS,int); trips=np.zeros(NS,int)
    state[:]=0; timer[:]=rng.integers(0,200,NS)
    swarm=np.repeat(HIVE[None],NB,0)+rng.normal(0,14,(NB,2))
    chosen=-1; tgo=None; frames=[]
    OFF=np.random.default_rng(seed+999).normal(0,11,(NB+NS,2))
    for t in range(steps):
        counts=np.zeros(len(SITES),int)
        if chosen<0:
            for i in range(NS):
                s=state[i]
                if s==0:
                    timer[i]-=1
                    dancers=np.where(state==3)[0]
                    if debate and len(dancers) and rng.random()<0.004*len(dancers):
                        j=rng.choice(dancers); site[i]=site[j]; state[i]=4; trips[i]=0
                    elif timer[i]<=0: state[i]=1; A[i]=rng.uniform(0,2*np.pi); timer[i]=rng.integers(120,260)
                elif s==1:
                    A[i]+=rng.normal(0,0.15); P[i]+=v*np.array([np.cos(A[i]),np.sin(A[i])])
                    if not(0<P[i,0]<W and 0<P[i,1]<H): A[i]+=np.pi; P[i]=np.clip(P[i],1,[W-1,H-1])
                    d=np.hypot(*(SITES-P[i]).T); k=int(d.argmin())
                    timer[i]-=1
                    if d[k]<SR+10:
                        site[i]=k; state[i]=2; trips[i]=0
                    elif timer[i]<=0: state[i]=2; site[i]=-1
                elif s in (2,4):
                    tgt=HIVE if s==2 else SITES[site[i]]
                    dv=tgt-P[i]; dd=np.hypot(*dv)
                    P[i]+=dv/max(dd,1)*min(v,dd)+rng.normal(0,0.6,2)
                    if dd<8:
                        if s==2:
                            if site[i]>=0:
                                if not debate: chosen=site[i]; break
                                state[i]=3; timer[i]=max(0,int(240*QUAL[site[i]]**2-35*trips[i])); trips[i]+=1
                            else: state[i]=0; timer[i]=rng.integers(20,120)
                        else: state[i]=5; timer[i]=90
                elif s==3:
                    timer[i]-=1; P[i]=HIVE+rng.normal(0,10,2)
                    if timer[i]<=0:
                        # go back to re-check site (keeps loyalty), dance shorter next time
                        state[i]=4 if rng.random()<QUAL[site[i]]**2 else 0; timer[i]=rng.integers(30,100)
                elif s==5:
                    timer[i]-=1; P[i]=SITES[site[i]]+rng.normal(0,8,2)
                    if timer[i]<=0: state[i]=2
            if debate:
                for k in range(len(SITES)): counts[k]=int(((state==5)&(site==k)).sum())
                if counts.max()>=quorum: chosen=int(counts.argmax())
            if chosen>=0: tgo=t
        else:
            tgt=SITES[chosen]
            for X,O in ((swarm,OFF[:NB]),(P,OFF[NB:])):
                dv=tgt+O-X; dd=np.hypot(dv[:,0],dv[:,1])[:,None]
                X+=dv/np.maximum(dd,1)*np.minimum(3.0,dd)+rng.normal(0,0.8,X.shape)
        frames.append((P.copy(),state.copy(),site.copy(),swarm.copy(),chosen,counts.copy()))
    return frames,chosen,tgo
if __name__=="__main__":
    for s in (1,2,3):
        a=[run(s*100+r,False,steps=1400)[1] for r in range(10)]
        b=[run(s*100+r,True,steps=1400)[1:] for r in range(10)]
        print(s,a,b)
