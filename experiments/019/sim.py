import numpy as np
W,H=900,560
def run(seed,ears=True,N=60,B=2,steps=1080,vm=1.6,vb=3.4,sonar=110,hear=220,eat=25):
    rng=np.random.default_rng(seed)
    M=rng.uniform([30,30],[W-30,H-30],(N,2)); MA=rng.uniform(0,2*np.pi,N); alive=np.ones(N,bool); evade=np.zeros(N,int)
    BP=np.array([[60.,80.],[840.,480.]])[:B].copy(); BA=rng.uniform(0,2*np.pi,B); busy=np.zeros(B,int)
    eaten=0; frames=[]; hist=[]
    for t in range(steps):
        # bats: search pattern, home in on the nearest moth inside sonar range
        tg=-np.ones(B,int)
        for b in range(B):
            if busy[b]>0: busy[b]-=1; BA[b]+=0.06
            else:
                idx=np.where(alive)[0]
                if len(idx):
                    d=np.hypot(*(M[idx]-BP[b]).T); j=d.argmin()
                    if d[j]<sonar:
                        tg[b]=idx[j]; v=M[idx[j]]-BP[b]; a=np.arctan2(v[1],v[0])
                        da=(a-BA[b]+np.pi)%(2*np.pi)-np.pi; BA[b]+=np.clip(da,-0.22,0.22)
                        if d[j]<8: alive[idx[j]]=False; eaten+=1; busy[b]=eat
                    else: BA[b]+=rng.normal(0,0.12)
            BP[b]+=vb*np.array([np.cos(BA[b]),np.sin(BA[b])])
            if not(20<BP[b,0]<W-20): BA[b]=np.pi-BA[b]
            if not(20<BP[b,1]<H-20): BA[b]=-BA[b]
            BP[b]=np.clip(BP[b],20,[W-20,H-20])
        # moths
        for i in np.where(alive)[0]:
            db=np.hypot(*(BP-M[i]).T)
            if ears and (db<hear).any() and evade[i]==0: evade[i]=rng.integers(25,45)
            if evade[i]>0:
                # erratic loops and power dives away from the bat they hear
                evade[i]-=1; k=db.argmin(); away=np.arctan2(*(M[i]-BP[k])[::-1])
                MA[i]=away+rng.normal(0,0.9); sp=vm*1.5
            else:
                MA[i]+=rng.normal(0,0.3); sp=vm
            M[i]+=sp*np.array([np.cos(MA[i]),np.sin(MA[i])])
            if not(10<M[i,0]<W-10): MA[i]=np.pi-MA[i]
            if not(10<M[i,1]<H-10): MA[i]=-MA[i]
            M[i]=np.clip(M[i],10,[W-10,H-10])
        frames.append((M.copy(),alive.copy(),evade.copy(),BP.copy(),BA.copy(),tg.copy(),busy.copy()))
        hist.append(eaten)
    return frames,np.array(hist)
if __name__=="__main__":
    for s in (1,2,3):
        a=[int(run(s*100+k,False)[1][-1]) for k in range(10)]; b=[int(run(s*100+k,True)[1][-1]) for k in range(10)]
        print(s,'deaf',a,'| ears',b)
