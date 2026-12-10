import numpy as np, wave
from render import RUNS, STEPS, NF
sr=44100; T=30.0; n=int(sr*T); out=np.zeros(n); t=np.arange(n)/sr
def note(f): return 440*2**((f-69)/12)
ch=[[60,64,67],[55,59,62],[57,60,64],[53,57,60]]  # C G Am F
for i in range(8):
    s=int(i*4*sr)
    if s>=n: break
    e=min(n,s+int(4.4*sr)); tt=t[s:e]-t[s]; env=np.minimum(1,tt/0.5)*np.minimum(1,(4.4-tt)/0.8)
    for m in ch[i%4]:
        f=note(m-12); out[s:e]+=0.05*env*(np.sin(2*np.pi*f*tt)+0.3*np.sin(2*np.pi*2.003*f*tt))
for k in np.arange(0,24,60/104):
    s=int(k*sr); L=int(0.05*sr); tt=np.arange(L)/sr
    out[s:s+L]+=0.04*np.random.default_rng(int(k*100)).normal(0,1,L)*np.exp(-tt*90)
rng=np.random.default_rng(5)
leaves=np.convolve(rng.normal(0,1,n),np.ones(60)/60,'same')*(0.5+0.5*np.sin(2*np.pi*t/7))
out[:int(24*sr)]+=0.12*leaves[:int(24*sr)]
def blip(at,f,vol,dec=25,L=0.25):
    s=int(at*sr); L=int(L*sr)
    if s+L>n: return
    tt=np.arange(L)/sr; out[s:s+L]+=vol*np.sin(2*np.pi*f*tt*(1+2*tt))*np.exp(-tt*dec)
# bird pecks in the bird world: each time a bird reaches its bug
fr=RUNS[1][0]; last=-9
for f in range(1,NF):
    a=int(round((f-1)*(STEPS-1)/(NF-1))); b=int(round(f*(STEPS-1)/(NF-1)))
    if len(fr[b][3])<len(fr[a][3]) or any(x[1] not in [y[1] for y in fr[b][3]] for x in fr[a][3]):
        if f-last>=3: blip(f/30,1400,0.04,40,0.12); last=f
for fr_,f in ((8,523),(45,659),(100,784)): blip(24+fr_/30,f,0.22,6,0.6); blip(24+fr_/30,f*1.5,0.1,6,0.6)
out[:int(0.05*sr)]*=np.linspace(0,1,int(0.05*sr)); out[-int(1.5*sr):]*=np.linspace(1,0,int(1.5*sr))
out=out/np.abs(out).max()*0.85
pcm=(np.repeat(out[:,None],2,1)*32767).astype(np.int16)
w=wave.open("audio.wav","wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes()); w.close()
