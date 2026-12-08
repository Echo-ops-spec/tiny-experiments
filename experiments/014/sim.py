import numpy as np
W,H=900,560
START=np.array([70.,280.]); GOAL=np.array([830.,280.]); GR=40
def run(seed,flock=True,N=120,steps=1080,v=1.6,bias=0.45,noise=0.25,energy=700,rad=70):
    rng=np.random.default_rng(seed)
    P=START+rng.normal(0,18,(N,2)); B=rng.normal(0,bias,N)
    A=np.zeros(N); E=np.full(N,float(energy)); st=np.zeros(N,int)  # 0 flying,1 arrived,2 exhausted
    frames=[];hist=[]
    for t in range(steps):
        fl=st==0
        g=GOAL-P; want=np.arctan2(g[:,1],g[:,0])+B+rng.normal(0,noise,N)
        if flock:
            D=np.hypot(*(P[None]-P[:,None]).transpose(2,0,1)); nb=(D<rad)&fl[None,:]
            vx=(nb*np.cos(want)[None,:]).sum(1); vy=(nb*np.sin(want)[None,:]).sum(1)
            want=np.where(nb.sum(1)>0,np.arctan2(vy,vx),want)
            # gentle cohesion
            c=(nb[...,None]*(P[None]-P[:,None])).sum(1)/np.maximum(nb.sum(1),1)[:,None]
            want=np.arctan2(np.sin(want)+0.004*c[:,1],np.cos(want)+0.004*c[:,0])
        da=(want-A+np.pi)%(2*np.pi)-np.pi; A=np.where(fl,A+0.2*da,A)
        P[fl]+=v*np.stack([np.cos(A[fl]),np.sin(A[fl])],1)
        P[:,0]=np.clip(P[:,0],2,W-2); P[:,1]=np.clip(P[:,1],2,H-2)
        E[fl]-=1
        arr=fl&(np.hypot(*(P-GOAL).T)<GR); st[arr]=1
        st[(st==0)&(E<=0)]=2
        frames.append((P.copy(),A.copy(),st.copy()))
        hist.append(((st==1).sum(),(st==2).sum()))
    return frames,np.array(hist)
if __name__=="__main__":
    for s in (1,2,3):
        a=[int(run(s*100+k,False)[1][-1,0]) for k in range(10)]; b=[int(run(s*100+k,True)[1][-1,0]) for k in range(10)]
        print(s,min(a),max(a),sum(a)/10,'|',min(b),max(b),sum(b)/10)
