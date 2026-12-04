import numpy as np, json, sys
from multiprocessing import Pool
from sim10 import run
SPEEDS=[1.0,1.25,1.5,1.75,2.0,2.25,2.5,2.75,3.0]; SEEDS=[1,2,3]
def one(a):
    v,s=a; _,h=run(s,fox_speed=v)
    ext=int(np.argmax(h[:,1]==0)) if (h[:,1]==0).any() else None
    return v,s,ext,int(h[:,0].min()),float(h[400:,0].mean())
if __name__=="__main__":
    with Pool(4) as p: res=p.map(one,[(v,s) for v in SPEEDS for s in SEEDS])
    json.dump(res,open("sweep.json","w")); [print(r) for r in res]
