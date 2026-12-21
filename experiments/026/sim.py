import numpy as np
W,H=900,560
def run(seed,ring=True,NA=8,NC=4,L=3,steps=1080,va=1.9,vc=1.5,vl=2.6,guard=30,R=42):
    rng=np.random.default_rng(seed)
    cen=np.array([W/2,H/2])+rng.normal(0,30,2)
    A=cen+rng.normal(0,40,(NA,2)); Cv=cen+rng.normal(0,25,(NC,2)); calive=np.ones(NC,bool)
    LP=np.array([[60.,60.],[840.,80.],[450.,520.]])[:L]+rng.normal(0,15,(L,2)); stun=np.zeros(L,int); rest=np.zeros(L,int)
    kills=0; charges=0; frames=[];hist=[]
    for t in range(steps):
        hc=Cv[calive].mean(0) if calive.any() else A.mean(0)
        lc=LP.mean(0); away=hc-lc; away/=max(np.hypot(*away),1)
        if ring:
            # adults turn outward in a circle around the calves, calves stay in the middle
            ang=np.arange(NA)*2*np.pi/NA
            tgt=hc+R*np.stack([np.cos(ang),np.sin(ang)],1)
            for i in range(NA):
                v=tgt[i]-A[i]; d=np.hypot(*v); A[i]+=v/max(d,1)*min(va,d)
            for c in np.where(calive)[0]:
                v=hc-Cv[c]+rng.normal(0,3,2); d=np.hypot(*v); Cv[c]+=v/max(d,1)*min(vc,d)*0.6
        else:
            # everyone runs away from the lions; calves are slower and fall behind
            for i in range(NA): A[i]+=va*away+rng.normal(0,0.4,2)
            for c in np.where(calive)[0]: Cv[c]+=vc*away+rng.normal(0,0.4,2)
        A=np.clip(A,15,[W-15,H-15]); Cv=np.clip(Cv,15,[W-15,H-15])
        for l in range(L):
            if stun[l]>0:
                stun[l]-=1; v=LP[l]-A.mean(0); LP[l]+=1.5*v/max(np.hypot(*v),1); LP[l]=np.clip(LP[l],10,[W-10,H-10]); continue
            if rest[l]>0: rest[l]-=1; continue
            idx=np.where(calive)[0]
            if not len(idx): continue
            d=np.hypot(*(Cv[idx]-LP[l]).T); j=idx[d.argmin()]
            v=Cv[j]-LP[l]; LP[l]+=vl*v/max(np.hypot(*v),1)
            da=np.hypot(*(A-LP[l]).T)
            if da.min()<guard:
                charges+=1; stun[l]=70      # an adult elephant charges the lion away
            elif d.min()<10:
                calive[j]=False; kills+=1; rest[l]=200
        frames.append((A.copy(),Cv.copy(),calive.copy(),LP.copy(),stun.copy(),rest.copy()))
        hist.append(kills)
    return frames,np.array(hist)
if __name__=="__main__":
    for s in (1,2,3):
        a=[int(run(s*100+k,False)[1][-1]) for k in range(10)]; b=[int(run(s*100+k,True)[1][-1]) for k in range(10)]
        print(s,'scatter calves lost',a,'| ring',b)
