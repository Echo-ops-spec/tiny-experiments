import numpy as np
from PIL import Image
W,H=900,560
def make_bg(seed=11):
    rng=np.random.default_rng(seed)
    a=np.zeros((H,W,3))
    for sc,amp in ((80,1.0),(30,0.6),(10,0.35)):
        n=rng.normal(0,1,(H//sc+2,W//sc+2,1))
        n=np.asarray(Image.fromarray(((n[...,0]*40)+128).clip(0,255).astype(np.uint8)).resize((W,H),Image.BICUBIC)).astype(float)-128
        a+=amp*n[...,None]
    base=np.array([78,118,52.]); tint=np.array([0.5,0.8,0.35])
    return np.clip(base+a*tint,0,255)
BG=make_bg()
def run(seed,birds=True,N=120,steps=1080,NB=6,fly=12,tau=22.,mut=14.):
    rng=np.random.default_rng(seed)
    P=rng.uniform([20,20],[W-20,H-20],(N,2)); G=rng.uniform(0,255,(N,3)); age=np.zeros(N)
    born=np.zeros(N)
    birds_s=[]  # [target, start_pos, t0]
    eaten=0; frames=[]; hist=[]
    def contrast(i):
        x,y=P[i].astype(int); loc=BG[max(0,y-8):y+8,max(0,x-8):x+8].reshape(-1,3).mean(0)
        return np.linalg.norm(G[i]-loc)
    def replace(i):
        j=rng.integers(N)
        while j==i: j=rng.integers(N)
        G[i]=np.clip(G[j]+rng.normal(0,mut,3),0,255); P[i]=rng.uniform([20,20],[W-20,H-20]); born[i]=t
    for t in range(steps):
        if birds:
            busy={b[0] for b in birds_s}
            while len(birds_s)<NB:
                C=np.array([contrast(i) for i in range(N)]); w=np.exp((C-C.max())/tau)
                for b in busy: w[b]=0
                tgt=int(rng.choice(N,p=w/w.sum())); busy.add(tgt)
                side=rng.integers(4); sp=[np.array([-40,rng.uniform(0,H)]),np.array([W+40,rng.uniform(0,H)]),np.array([rng.uniform(0,W),-40]),np.array([rng.uniform(0,W),H+40])][side]
                birds_s.append([tgt,sp,t])
            done=[b for b in birds_s if t-b[2]>=fly]
            for b in done:
                replace(b[0]); eaten+=1; birds_s.remove(b)
        else:
            if t%2==0:   # same turnover, random deaths (old age), no choice by colour
                replace(int(rng.integers(N))); eaten+=1
        bpos=[(b[1]+(P[b[0]]-b[1])*min(1,(t-b[2])/fly), b[0]) for b in birds_s]
        if t%3==0 or t==steps-1:
            C=np.array([contrast(i) for i in range(N)])
        frames.append((P.copy(),G.copy(),born.copy(),bpos,t))
        hist.append(C.mean())
    return frames,np.array(hist),eaten
if __name__=="__main__":
    for s in (1,2,3):
        a=[];b=[]
        for k in range(10):
            ha=run(s*100+k,False)[1]; hb=run(s*100+k,True)[1]; a.append((ha[0],ha[-1])); b.append((hb[0],hb[-1]))
        a=np.array(a);b=np.array(b)
        print(s,'no birds',a[:,0].mean().round(),a[:,1].min().round(),a[:,1].max().round(),'| birds',b[:,0].mean().round(),b[:,1].min().round(),b[:,1].max().round())
