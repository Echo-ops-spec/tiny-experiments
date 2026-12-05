import numpy as np, wave
from render import RUNS, STEPS, NF
sr=44100; T=30.0; n=int(sr*T); out=np.zeros(n); t=np.arange(n)/sr
def note(f): return 440*2**((f-69)/12)
ch=[[57,64,69],[53,60,65],[55,62,67],[52,59,64]]  # Am F G Em
for i in range(8):
    s=int(i*4*sr)
    if s>=n: break
    e=min(n,s+int(4.4*sr)); tt=t[s:e]-t[s]; env=np.minimum(1,tt/0.5)*np.minimum(1,(4.4-tt)/0.8)
    for m in ch[i%4]:
        f=note(m-12); out[s:e]+=0.05*env*(np.sin(2*np.pi*f*tt)+0.3*np.sin(2*np.pi*2.003*f*tt))
for k in np.arange(0,24,60/112):
    s=int(k*sr); L=int(0.06*sr); tt=np.arange(L)/sr
    out[s:s+L]+=0.05*np.random.default_rng(int(k*100)).normal(0,1,L)*np.exp(-tt*80)
def blip(at,f,vol,dec=25):
    s=int(at*sr); L=int(0.3*sr)
    if s+L>n: return
    tt=np.arange(L)/sr; out[s:s+L]+=vol*np.sin(2*np.pi*f*tt)*np.exp(-tt*dec)
H=RUNS[1][1]; last=-1; tot=0
for f in range(1,NF):
    a=int(round((f-1)*(STEPS-1)/(NF-1))); b=int(round(f*(STEPS-1)/(NF-1)))
    g=H[b]-H[a]
    if g and f-last>=3: blip(f/30,880+20*min(g,10),0.05,40); last=f
for fr,f in ((8,523),(45,659),(100,784)): blip(24+fr/30,f,0.22,6); blip(24+fr/30,f*1.5,0.1,6)
out[:int(0.05*sr)]*=np.linspace(0,1,int(0.05*sr)); out[-int(1.5*sr):]*=np.linspace(1,0,int(1.5*sr))
out=out/np.abs(out).max()*0.85
pcm=(np.repeat(out[:,None],2,1)*32767).astype(np.int16)
w=wave.open("audio.wav","wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes()); w.close()
