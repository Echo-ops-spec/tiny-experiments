import numpy as np
W,H=900,560
def run(seed,stot=True,N=40,steps=1080,vs=3.3,vw=2.5,vl=3.1,chase_max=110,rest=70,eat=60,sight=150):
    rng=np.random.default_rng(seed)
    P=rng.uniform([150,60],[W-60,H-60],(N,2)); A=rng.uniform(0,2*np.pi,N)
    strong=np.arange(N)<N//2; alive=np.ones(N,bool); stotting=np.zeros(N,bool)
    L=np.array([40.,H/2]); LA=0.0; mode='hunt'; timer=0; tgt=-1; chase_t=0
    kills=[];fails=0;frames=[];hist=[]
    for t in range(steps):
        d=np.hypot(*(P-L).T)
        # strong gazelles that see the lion coming jump high ("stotting") as a signal
        stotting[:]=stot & strong & alive & (d<sight) & (d>60)
        if mode=='hunt':
            cand=np.where(alive & ~stotting)[0] if stot else np.where(alive)[0]
            if len(cand)==0: cand=np.where(alive)[0]
            if len(cand):
                j=cand[np.argmin(d[cand])]
                if tgt!=j and d[j]<120: tgt=j; mode='chase'; chase_t=0
                v=P[j]-L; a=np.arctan2(v[1],v[0]); da=(a-LA+np.pi)%(2*np.pi)-np.pi; LA+=np.clip(da,-0.2,0.2)
                L+=1.4*np.array([np.cos(LA),np.sin(LA)])
        elif mode=='chase':
            chase_t+=1
            if not alive[tgt]: mode='hunt'
            else:
                v=P[tgt]-L; a=np.arctan2(v[1],v[0]); da=(a-LA+np.pi)%(2*np.pi)-np.pi; LA+=np.clip(da,-0.25,0.25)
                L+=vl*np.array([np.cos(LA),np.sin(LA)])
                if np.hypot(*v)<10:
                    alive[tgt]=False; kills.append((t,bool(strong[tgt]))); mode='eat'; timer=eat
                elif chase_t>chase_max: fails+=1; mode='rest'; timer=rest; tgt=-1
        else:
            timer-=1
            if timer<=0: mode='hunt'; tgt=-1
        L=np.clip(L,5,[W-5,H-5])
        # gazelles
        for i in np.where(alive)[0]:
            if d[i]<sight and mode in ('hunt','chase'):
                v=P[i]-L; f=v/max(d[i],1)
                f+=np.array([1/max(P[i,0],5)-1/max(W-P[i,0],5),1/max(P[i,1],5)-1/max(H-P[i,1],5)])*25
                a=np.arctan2(f[1],f[0]); da=(a-A[i]+np.pi)%(2*np.pi)-np.pi; A[i]+=np.clip(da,-0.35,0.35)
                sp=(vs if strong[i] else vw)*(0.75 if stotting[i] else 1.0) if (mode=='chase' and i==tgt) or d[i]<90 else 0.9
            else:
                A[i]+=rng.normal(0,0.2); sp=0.35
            P[i]+=sp*np.array([np.cos(A[i]),np.sin(A[i])])
            if not(5<P[i,0]<W-5): A[i]=np.pi-A[i]
            if not(5<P[i,1]<H-5): A[i]=-A[i]
            P[i]=np.clip(P[i],5,[W-5,H-5])
        frames.append((P.copy(),alive.copy(),stotting.copy(),L.copy(),LA,mode,tgt))
        hist.append((sum(1 for _,s in kills if s),sum(1 for _,s in kills if not s),fails))
    return frames,np.array(hist)
if __name__=="__main__":
    for s in (1,2,3):
        a=np.array([run(s*100+k,False)[1][-1] for k in range(10)]); b=np.array([run(s*100+k,True)[1][-1] for k in range(10)])
        print(s,'no signal strong',a[:,0].tolist(),'weak',a[:,1].tolist(),'fails',a[:,2].sum(),'| stot strong',b[:,0].tolist(),'weak',b[:,1].tolist(),'fails',b[:,2].sum())
