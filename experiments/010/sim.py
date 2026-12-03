import numpy as np
W,H=900,560; K=700
def wrapd(a,b):
    d=a[:,None,:]-b[None,:,:]; return (d+[W/2,H/2])%[W,H]-[W/2,H/2]
def hunt(P,E,prey,speed,vision,cost,gain,thr,rng,refuge=0):
    """Move predators toward nearest prey (or wander), eat on contact, starve, breed. Returns P,E,eaten_idx."""
    eaten=set()
    if len(P)==0: return P,E,eaten
    vis=prey[:,0]>=refuge if len(prey) else np.zeros(0,bool)
    if vis.any():
        idx=np.where(vis)[0]; prey_v=prey[idx]
        d=wrapd(P,prey_v); dist=np.hypot(d[...,0],d[...,1]); j=dist.argmin(1); dm=dist[np.arange(len(P)),j]
        dirv=-d[np.arange(len(P)),j]/np.maximum(dm,1e-6)[:,None]; see=dm<vision; j=idx[j]
    else:
        see=np.zeros(len(P),bool); dirv=np.zeros_like(P); dm=np.full(len(P),1e9); j=np.zeros(len(P),int)
    ang=rng.uniform(0,2*np.pi,len(P)); rnd=np.stack([np.cos(ang),np.sin(ang)],1)
    P=(P+np.where(see[:,None],dirv,rnd)*speed)%[W,H]; E=E-cost
    if refuge: P[:,0]=np.where(P[:,0]<refuge, refuge+(refuge-P[:,0]), P[:,0])
    for i in np.where(see&(dm<speed+4))[0]:
        if j[i] not in eaten: eaten.add(j[i]); E[i]+=gain
    al=E>0; P,E=P[al],E[al]
    br=E>thr
    if br.any(): E[br]/=2; P=np.vstack([P,P[br]+rng.normal(0,4,(br.sum(),2))]); E=np.concatenate([E,E[br]])
    return P,E,eaten
def run(seed, hawks=False, steps=1440, fox_speed=1.2, winter=None, refuge=0, gain=20):
    rng=np.random.default_rng(seed)
    R=rng.uniform([0,0],[W,H],(350,2)); Fp=rng.uniform([0,0],[W,H],(25,2)); Fe=np.full(25,60.0)
    Hp=rng.uniform([0,0],[W,H],(6 if hawks else 0,2)); He=np.full(len(Hp),80.0)
    hist=[]; frames=[]
    for t in range(steps):
        R=(R+rng.normal(0,2.0,R.shape))%[W,H]
        if len(R):
            Kt=K if (winter is None or t<winter[0]) else winter[1]
            nb=rng.random(len(R))<0.012*max(0,(1-len(R)/Kt)); R=np.vstack([R,(R[nb]+rng.normal(0,6,(nb.sum(),2)))%[W,H]])
        Fp,Fe,e=hunt(Fp,Fe,R,fox_speed,60,0.4+0.05*fox_speed**2,gain,110,rng,refuge)
        if e: R=np.delete(R,list(e),0)
        if hawks:
            Hp,He,e2=hunt(Hp,He,Fp,HAWK["speed"],HAWK["vision"],HAWK["cost"],HAWK["gain"],HAWK["thr"],rng)
            if e2: keep=np.setdiff1d(np.arange(len(Fp)),list(e2)); Fp,Fe=Fp[keep],Fe[keep]
        if winter is not None and t>=winter[0] and len(R)>winter[1]:
            # food runs out: rabbits above the new capacity slowly starve
            die=rng.random(len(R))<0.004
            R=R[~die]
        hist.append((len(R),len(Fp),len(Hp)))
        frames.append((R.astype(np.float32).copy(),Fp.astype(np.float32).copy(),Hp.astype(np.float32).copy()))
    return frames,np.array(hist)
HAWK=dict(speed=2.2,vision=110,cost=0.35,gain=45,thr=160)
if __name__=="__main__":
    for g in (10,14,20,40):
        out=[]
        for seed in (1,2,3):
            _,h=run(seed,gain=g)
            out.append((int(h[400:,0].mean()),round(h[400:,1].mean(),1),int(np.argmax(h[:,1]==0)) if (h[:,1]==0).any() else None))
        print(g,out)
