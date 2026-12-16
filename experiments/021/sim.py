import numpy as np
W,H=900,560
RY0,RY1=200,360          # river banks (river flows right->left, salmon swim right = upstream)
FALLS=600                # waterfall x
def run(seed,falls=True,N=150,B=3,steps=1080,vs=2.0,vb=1.6,eat=45,reach=26,pcatch=0.3):
    rng=np.random.default_rng(seed)
    S=np.zeros((N,2)); S[:,0]=-20; S[:,1]=rng.uniform(RY0+15,RY1-15,N)
    enter=np.sort(rng.integers(0,800,N)); st=np.zeros(N,int)  # 0 not yet,1 swim,2 wait below falls,3 jump,4 upstream safe,5 eaten
    wait=np.zeros(N,int); jt=np.zeros(N,int); jy=np.zeros(N)
    if falls: BP=np.array([[FALLS+8.,RY0+35],[FALLS+8.,(RY0+RY1)/2],[FALLS+8.,RY1-35]])[:B]
    else: BP=np.stack([rng.uniform(150,450,B),rng.uniform(RY0+20,RY1-20,B)],1)
    busy=np.zeros(B,int); caught=np.zeros(B,int); frames=[];hist=[]
    for t in range(steps):
        st[(st==0)&(enter<=t)]=1
        sw=st==1
        # swimming salmon dodge nearby bears in open water
        for i in np.where(sw)[0]:
            v=np.array([vs,rng.normal(0,0.6)])
            d=S[i]-BP; r=np.hypot(d[:,0],d[:,1]); k=r.argmin()
            if r[k]<60: v[1]+=2.0*np.sign(d[k,1] if d[k,1]!=0 else 1)
            S[i]+=v; S[i,1]=np.clip(S[i,1],RY0+8,RY1-8)
            if S[i,0]>=FALLS-14: st[i]=2; wait[i]=rng.integers(20,90); S[i,0]=FALLS-14+rng.uniform(-8,0)
        for i in np.where(st==2)[0]:
            wait[i]-=1; S[i,1]+=rng.normal(0,0.5)
            if wait[i]<=0: st[i]=3; jt[i]=0; jy[i]=S[i,1]
        for i in np.where(st==3)[0]:
            jt[i]+=1; S[i,0]+=1.6
            if jt[i]>=20: st[i]=4
        for i in np.where(st==4)[0]: S[i,0]+=vs
        # bears
        for b in range(B):
            if busy[b]>0: busy[b]-=1; continue
            if falls:
                jump=np.where(st==3)[0]
                if len(jump):
                    d=np.hypot(*(S[jump]-BP[b]).T); j=jump[d.argmin()]
                    if d.min()<reach and rng.random()<pcatch: st[j]=5; caught[b]+=1; busy[b]=eat
            else:
                live=np.where(sw)[0]
                if len(live):
                    d=np.hypot(*(S[live]-BP[b]).T); j=live[d.argmin()]
                    v=S[j]-BP[b]; BP[b]+=vb*v/max(np.hypot(*v),1)
                    if d.min()<12: st[j]=5; caught[b]+=1; busy[b]=eat
                BP[b,1]=np.clip(BP[b,1],RY0+10,RY1-10); BP[b,0]=np.clip(BP[b,0],20,FALLS-30)
        frames.append((S.copy(),st.copy(),BP.copy(),busy.copy(),jt.copy()))
        hist.append(caught.sum())
    return frames,np.array(hist)
if __name__=="__main__":
    for s in (1,2,3):
        a=[int(run(s*100+k,False)[1][-1]) for k in range(10)]; b=[int(run(s*100+k,True)[1][-1]) for k in range(10)]
        print(s,'open river',a,'| waterfall',b)
