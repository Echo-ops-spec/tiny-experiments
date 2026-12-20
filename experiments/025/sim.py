import numpy as np
W,H=900,560
SHORE=300   # y of the waterline: land above, lake below
def run(seed,random_spot=True,N=20,steps=1080,vc=1.3,va=1.6,reach=26,pcatch=0.5,drink=40):
    rng=np.random.default_rng(seed)
    home=np.stack([rng.uniform(80,W-80,N),rng.uniform(40,150,N)],1)
    P=home.copy(); st=np.zeros(N,int); thirst=rng.integers(0,260,N); spot=np.zeros(N); timer=np.zeros(N,int); alive=np.ones(N,bool)
    C=np.array([W/2+rng.uniform(-300,300),SHORE+120.]); mem=None; cool=0; kills=0; frames=[];hist=[]
    for t in range(steps):
        for i in np.where(alive)[0]:
            if st[i]==0:
                thirst[i]+=1
                if thirst[i]>260: st[i]=1; thirst[i]=0; spot[i]=rng.uniform(60,W-60) if random_spot else 450+rng.normal(0,12)
                P[i]+=rng.normal(0,0.5,2); P[i]=np.clip(P[i],[20,20],[W-20,SHORE-60])
            elif st[i]==1:
                g=np.array([spot[i],SHORE-8.]); v=g-P[i]; d=np.hypot(*v)
                if d>2: P[i]+=v/d*min(va,d)
                else: st[i]=2; timer[i]=drink
            elif st[i]==2:
                timer[i]-=1; mem=P[i].copy() if mem is None or rng.random()<0.05 else mem
                if timer[i]<=0: st[i]=3
            elif st[i]==3:
                v=home[i]-P[i]; d=np.hypot(*v)
                if d>2: P[i]+=v/d*min(va,d)
                else: st[i]=0
        # crocodile: remembers where animals drank and waits there under water
        if cool>0: cool-=1
        else:
            drinkers=np.where(alive&(st==2))[0]
            if len(drinkers):
                d=np.hypot(*(P[drinkers]-C).T); j=drinkers[d.argmin()]
                if d.min()<60: tgt=P[j]+[0,14]
                elif mem is not None: tgt=mem+[0,24]
                else: tgt=C
                if d.min()<reach:
                    if rng.random()<pcatch: alive[j]=False; kills+=1
                    cool=90
            else: tgt=(mem+[0,24]) if mem is not None else C
            v=tgt-C; dd=np.hypot(*v)
            if dd>1: C+=v/dd*min(vc,dd)
            C[1]=max(C[1],SHORE+10)
        frames.append((P.copy(),st.copy(),alive.copy(),C.copy(),cool))
        hist.append(kills)
    return frames,np.array(hist)
if __name__=="__main__":
    for s in (1,2,3):
        a=[int(run(s*100+k,False)[1][-1]) for k in range(10)]; b=[int(run(s*100+k,True)[1][-1]) for k in range(10)]
        print(s,'same spot',a,'| random spots',b)
