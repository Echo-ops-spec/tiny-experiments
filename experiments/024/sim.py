import numpy as np
W,H=900,560
def run(seed,stalk=True,N=24,steps=1080,vg=3.0,vs=4.6,vstalk=0.7,vwalk=1.2,sprint_max=55,rest=90,eat=120,notice_run=200,notice_stalk=70,start=90):
    rng=np.random.default_rng(seed)
    G=rng.uniform([60,40],[W-40,H-40],(N,2)); GA=rng.uniform(0,2*np.pi,N); alive=np.ones(N,bool); flee=np.zeros(N,int)
    C=np.array([30.,H/2]); CA=0.0; mode='search'; timer=0; tgt=-1; sp_t=0
    catches=0; tries=0; frames=[];hist=[]
    for t in range(steps):
        idx=np.where(alive)[0]
        d=np.hypot(*(G-C).T)
        # gazelles notice the cheetah: from far if it walks/runs in the open, only up close if it creeps low
        noticed_r = notice_stalk if mode=='stalk' else notice_run
        if mode=='rest' or mode=='eat': noticed_r=0
        for i in idx:
            if d[i]<noticed_r and flee[i]==0: flee[i]=80
        if mode=='search':
            j=idx[np.argmin(d[idx])]; tgt=j
            v=G[j]-C; CA=np.arctan2(v[1],v[0])
            if stalk:
                C+=vwalk*np.array([np.cos(CA),np.sin(CA)])
                if d[j]<220: mode='stalk'
            else:
                C+=vwalk*np.array([np.cos(CA),np.sin(CA)])
                if d[j]<230: mode='sprint'; sp_t=0; tries+=1
        elif mode=='stalk':
            j=tgt; v=G[j]-C; CA=np.arctan2(v[1],v[0])
            C+=vstalk*np.array([np.cos(CA),np.sin(CA)])
            if d[j]<start or flee[j]>0: mode='sprint'; sp_t=0; tries+=1
        elif mode=='sprint':
            j=tgt; sp_t+=1
            v=G[j]-C; CA=np.arctan2(v[1],v[0]); C+=vs*np.array([np.cos(CA),np.sin(CA)])
            if np.hypot(*v)<10: alive[j]=False; catches+=1; mode='eat'; timer=eat
            elif sp_t>sprint_max: mode='rest'; timer=rest
        else:
            timer-=1
            if timer<=0: mode='search'
        C=np.clip(C,10,[W-10,H-10])
        for i in idx:
            if flee[i]>0:
                flee[i]-=1; v=G[i]-C; a=np.arctan2(v[1],v[0])
                a+=(1/max(G[i,0],5)-1/max(W-G[i,0],5))*0+0
                GA[i]=a; s=vg
            else: GA[i]+=rng.normal(0,0.2); s=0.3
            G[i]+=s*np.array([np.cos(GA[i]),np.sin(GA[i])])
            if not(10<G[i,0]<W-10): GA[i]=np.pi-GA[i]
            if not(10<G[i,1]<H-10): GA[i]=-GA[i]
            G[i]=np.clip(G[i],10,[W-10,H-10])
        frames.append((G.copy(),alive.copy(),flee.copy(),C.copy(),CA,mode,tgt))
        hist.append((catches,tries))
    return frames,np.array(hist)
if __name__=="__main__":
    for s in (1,2,3):
        a=[run(s*100+k,False)[1][-1] for k in range(10)]; b=[run(s*100+k,True)[1][-1] for k in range(10)]
        print(s,'sprint early catches',[int(x[0]) for x in a],'tries',[int(x[1]) for x in a])
        print(s,'stalk catches',[int(x[0]) for x in b],'tries',[int(x[1]) for x in b])
