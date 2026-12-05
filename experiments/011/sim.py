import numpy as np
W,H=900,560; C=5; GW,GH=W//C,H//C
NEST=np.array([450.,280.])
FOODS=np.array([[110.,90.],[800.,470.],[780.,100.]]); FR=34
def run(seed,pher=True,N=260,steps=1080,speed=3.0,dep=1.0,evap=0.995):
    rng=np.random.default_rng(seed)
    P=np.repeat(NEST[None],N,0)+rng.normal(0,4,(N,2)); A=rng.uniform(0,2*np.pi,N)
    carry=np.zeros(N,bool); stock=np.full(len(FOODS),300.); ph=np.zeros((GH,GW)); got=0
    frames=[];hist=[]
    for s in range(steps):
        # sensing
        if pher:
            best=np.zeros(N); 
            vals=[]
            for da in (-0.5,0,0.5):
                q=P+14*np.stack([np.cos(A+da),np.sin(A+da)],1)
                gx=np.clip((q[:,0]//C).astype(int),0,GW-1); gy=np.clip((q[:,1]//C).astype(int),0,GH-1)
                vals.append(ph[gy,gx])
            vals=np.array(vals); turn=np.array([-0.5,0,0.5])[vals.argmax(0)]
            strong=vals.max(0)>0.05
            A=np.where(~carry&strong,A+turn*0.9,A)
            A+=rng.normal(0,np.where(~carry&strong,0.12,0.35),N)
        else: A+=rng.normal(0,0.35,N)
        # carriers go home
        home=NEST-P; ha=np.arctan2(home[:,1],home[:,0])
        A=np.where(carry,ha+rng.normal(0,0.25,N),A)
        # food smell when close
        for i,f in enumerate(FOODS):
            if stock[i]<=0: continue
            v=f-P; d=np.hypot(v[:,0],v[:,1]); near=(~carry)&(d<FR+30)
            A=np.where(near,np.arctan2(v[:,1],v[:,0]),A)
            pick=(~carry)&(d<FR*0.6)
            k=min(int(pick.sum()),int(stock[i])); idx=np.where(pick)[0][:k]
            carry[idx]=True; stock[i]-=k
        P+=speed*np.stack([np.cos(A),np.sin(A)],1)
        # walls
        bx=(P[:,0]<2)|(P[:,0]>W-2); by=(P[:,1]<2)|(P[:,1]>H-2)
        A=np.where(bx,np.pi-A,A); A=np.where(by,-A,A); P[:,0]=np.clip(P[:,0],2,W-2); P[:,1]=np.clip(P[:,1],2,H-2)
        # deliver
        dn=np.hypot(*(P-NEST).T); dl=carry&(dn<18); got+=int(dl.sum()); carry[dl]=False; A[dl]+=np.pi
        if pher:
            gx=(P[carry,0]//C).astype(int); gy=(P[carry,1]//C).astype(int)
            np.add.at(ph,(gy,gx),dep); ph*=evap; np.minimum(ph,6,out=ph)
        frames.append((P.copy(),carry.copy(),stock.copy(),ph.copy() if pher else None))
        hist.append(got)
    return frames,np.array(hist)
if __name__=="__main__":
    for s in (1,2,3):
        a=run(s,False)[1]; b=run(s,True)[1]; print(s,a[-1],b[-1],a[540],b[540])
