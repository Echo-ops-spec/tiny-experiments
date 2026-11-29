import numpy as np
W,H=900,560
K=700            # grass limits rabbits
def run(speed, seed, steps=1440, vision=None, breed=0.012, gain=20, alert=0, flee=2.4):
    rng=np.random.default_rng(seed)
    vision=vision or 60
    R=rng.uniform([0,0],[W,H],(350,2))
    Fp=rng.uniform([0,0],[W,H],(25,2)); Fe=np.full(25,60.0)
    hist=[]; frames=[]
    for t in range(steps):
        # rabbits wander + breed
        R=(R+rng.normal(0,2.0,R.shape))%[W,H]
        if alert and len(R) and len(Fp):
            dd=R[:,None,:]-Fp[None,:,:]; dd=(dd+[W/2,H/2])%[W,H]-[W/2,H/2]
            dist=np.hypot(dd[...,0],dd[...,1]); k=dist.argmin(1); dm=dist[np.arange(len(R)),k]
            sc=dm<alert
            if sc.any():
                away=dd[np.arange(len(R)),k][sc]/np.maximum(dm[sc],1e-6)[:,None]
                R[sc]=(R[sc]+away*flee)%[W,H]
        if len(R):
            nb=rng.random(len(R))<breed*(1-len(R)/K)
            R=np.vstack([R,(R[nb]+rng.normal(0,6,(nb.sum(),2)))%[W,H]])
        # foxes hunt
        if len(Fp):
            if len(R):
                d=Fp[:,None,:]-R[None,:,:]; d=(d+[W/2,H/2])%[W,H]-[W/2,H/2]
                dist=np.hypot(d[...,0],d[...,1]); j=dist.argmin(1); dm=dist[np.arange(len(Fp)),j]
                dirv=-d[np.arange(len(Fp)),j]/np.maximum(dm,1e-6)[:,None]
                see=dm<vision
            else:
                see=np.zeros(len(Fp),bool); dirv=np.zeros_like(Fp); dm=np.full(len(Fp),1e9); j=np.zeros(len(Fp),int)
            ang=rng.uniform(0,2*np.pi,len(Fp)); rnd=np.stack([np.cos(ang),np.sin(ang)],1)
            mv=np.where(see[:,None],dirv,rnd)*speed
            Fp=(Fp+mv)%[W,H]; Fe-=0.4+0.05*speed**2
            eaten=set()
            for i in np.where(see&(dm<speed+4))[0]:
                if j[i] not in eaten: eaten.add(j[i]); Fe[i]+=gain
            if eaten: R=np.delete(R,list(eaten),0)
            alive=Fe>0; Fp,Fe=Fp[alive],Fe[alive]
            br=Fe>110
            if br.any():
                Fe[br]/=2; Fp=np.vstack([Fp,Fp[br]+rng.normal(0,4,(br.sum(),2))]); Fe=np.concatenate([Fe,Fe[br]])
        hist.append((len(R),len(Fp)))
        frames.append((R.astype(np.float32).copy(),Fp.astype(np.float32).copy()))
    return frames,np.array(hist)
if __name__=="__main__":
    import sys
    for seed in (1,2,3):
        for sp in (2.0,3.6):
            _,h=run(sp,seed)
            print(seed,sp,"end",h[-1],"minR",h[:,0].min(),"maxF",h[:,1].max(),"foxdeath",np.argmax(h[:,1]==0) if (h[:,1]==0).any() else None)
