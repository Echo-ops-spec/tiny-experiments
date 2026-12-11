import numpy as np
W,H=900,560; C=10; GW,GH=W//C,H//C
def run(seed,migrate=True,N=80,steps=1080,v=1.6,sense=70,meta=0.006,eat=0.03):
    rng=np.random.default_rng(seed)
    patch=np.clip(0.6+0.4*rng.normal(0,1,(GH,GW)),0.2,1.4)
    yy=(np.arange(GH)[:,None]+0.5)*C
    grass=np.zeros((GH,GW)); age=np.full((GH,GW),999.)
    P=np.array([[W/2,H-60.]])+rng.normal(0,25,(N,2)); E=np.full(N,1.0); alive=np.ones(N,bool); home=P.copy()
    frames=[];hist=[]
    for t in range(steps):
        front=H+40-t*(H+120)/steps        # spring line moves north (up) through the season
        sprout=(np.abs(yy-front)<14)&(grass<0.05)
        grass=np.where(sprout,patch,grass); age=np.where(sprout,0,age+1)
        qual=np.exp(-age/180)               # fresh grass is the most nutritious
        food=grass*qual
        gx=np.clip((P[:,0]//C).astype(int),0,GW-1); gy=np.clip((P[:,1]//C).astype(int),0,GH-1)
        for i in np.where(alive)[0]:
            if migrate:
                # look around, walk towards the richest grass you can see
                best=None;bv=food[gy[i],gx[i]]+0.02
                for k in range(8):
                    a=k*np.pi/4; q=P[i]+sense*np.array([np.cos(a),np.sin(a)])
                    qx=int(np.clip(q[0]//C,0,GW-1)); qy=int(np.clip(q[1]//C,0,GH-1))
                    if food[qy,qx]>bv: bv=food[qy,qx]; best=a
                if best is not None: P[i]+=v*np.array([np.cos(best),np.sin(best)])+rng.normal(0,0.6,2)
                else: P[i]+=rng.normal(0,0.8,2)
            else:
                d=home[i]-P[i]; P[i]+=0.02*d+rng.normal(0,0.8,2)
            P[i]=np.clip(P[i],5,[W-5,H-5])
            x,y=int(P[i,0]//C),int(P[i,1]//C)
            take=min(grass[y,x],eat); grass[y,x]-=take
            E[i]=min(1.5,E[i]+take*qual[y,x]*1.2-meta)
            if E[i]<=0: alive[i]=False
        frames.append((P.copy(),E.copy(),alive.copy(),food.copy(),front))
        hist.append((alive.sum(),E[alive].mean() if alive.any() else 0))
    return frames,np.array(hist)
if __name__=="__main__":
    for s in (1,2,3):
        a=[sim[-1] for sim in (run(s*100+k,False)[1] for k in range(10))]; b=[sim[-1] for sim in (run(s*100+k,True)[1] for k in range(10))]
        print(s,'stay',[int(x[0]) for x in a],'| migrate',[int(x[0]) for x in b])
