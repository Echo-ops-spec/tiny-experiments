import numpy as np
W,H=900,560
BURROWS=np.array([[300.,280.],[600.,280.],[450.,140.],[450.,420.]])
def run(seed,sentinel=True,N=14,steps=1080,vm=1.0,vrun=3.2,ve=4.0,near=60,far=260,look=0.15):
    rng=np.random.default_rng(seed)
    P=BURROWS[rng.integers(0,4,N)]+rng.normal(0,30,(N,2)); A=rng.uniform(0,2*np.pi,N)
    alive=np.ones(N,bool); hide=np.zeros(N,int); food=0.0
    sen=0 if sentinel else -1
    if sentinel: P[0]=np.array([450.,280.])   # the sentinel stands on a mound in the middle
    E=None; EA=0.0; nextatk=rng.integers(60,140); alarm=0
    kills=0; frames=[];hist=[]
    for t in range(steps):
        # eagle
        if E is None and t>=nextatk:
            side=rng.integers(4); E=[np.array([-30.,rng.uniform(0,H)]),np.array([W+30.,rng.uniform(0,H)]),np.array([rng.uniform(0,W),-30.]),np.array([rng.uniform(0,W),H+30.])][side]
        if E is not None:
            out=alive&(hide<=1)
            if sen>=0: out[sen]=False
            idx=np.where(out)[0]
            if len(idx)==0: E=None; nextatk=t+rng.integers(100,200)
            else:
                d=np.hypot(*(P[idx]-E).T); j=idx[d.argmin()]
                v=P[j]-E; EA=np.arctan2(v[1],v[0]); E=E+ve*np.array([np.cos(EA),np.sin(EA)])
                if d.min()<10: alive[j]=False; kills+=1; E=None; nextatk=t+rng.integers(100,200)
            # who spots the eagle
            if E is not None:
                de=np.hypot(*(P-E).T)
                if sentinel and de[sen]<far: alarm=1
                spot=alive&(de<near)&(rng.random(N)<look*4)
                if alarm: spot=alive.copy()
                for i in np.where(spot)[0]:
                    if i!=sen and hide[i]==0: hide[i]=1
        else: alarm=0
        # meerkats
        for i in np.where(alive)[0]:
            if i==sen: continue
            if hide[i]>0:
                b=BURROWS[np.argmin(np.hypot(*(BURROWS-P[i]).T))]; v=b-P[i]; dd=np.hypot(*v)
                if dd>6: P[i]+=v/dd*min(vrun,dd)
                else:
                    hide[i]+=1
                    if hide[i]>60 and E is None: hide[i]=0
            else:
                A[i]+=rng.normal(0,0.3); P[i]+=vm*np.array([np.cos(A[i]),np.sin(A[i])])
                P[i]=np.clip(P[i],20,[W-20,H-20]); food+=0.01
        frames.append((P.copy(),alive.copy(),hide.copy(),None if E is None else E.copy(),EA,alarm))
        hist.append((kills,food))
    return frames,np.array(hist)
if __name__=="__main__":
    for s in (1,2,3):
        a=[run(s*100+k,False)[1][-1] for k in range(10)]; b=[run(s*100+k,True)[1][-1] for k in range(10)]
        print(s,'no sentinel kills',[int(x[0]) for x in a],'food',round(np.mean([x[1] for x in a]),1),'| sentinel kills',[int(x[0]) for x in b],'food',round(np.mean([x[1] for x in b]),1))
