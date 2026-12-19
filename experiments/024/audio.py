import numpy as np, wave
from render import RUNS, STEPS, NF
sr=44100; T=30.0; n=int(sr*T); out=np.zeros(n); t=np.arange(n)/sr
def note(f): return 440*2**((f-69)/12)
ch=[[57,60,64],[53,57,60],[55,59,62],[52,55,59]]
for i in range(8):
    s=int(i*4*sr)
    if s>=n: break
    e=min(n,s+int(4.4*sr)); tt=t[s:e]-t[s]; env=np.minimum(1,tt/0.5)*np.minimum(1,(4.4-tt)/0.8)
    for m in ch[i%4]:
        f=note(m-12); out[s:e]+=0.05*env*(np.sin(2*np.pi*f*tt)+0.3*np.sin(2*np.pi*2.003*f*tt))
for k in np.arange(0,24,60/96):
    s=int(k*sr); L=int(0.12*sr); tt=np.arange(L)/sr
    out[s:s+L]+=0.12*np.sin(2*np.pi*60*tt)*np.exp(-tt*30)
rng=np.random.default_rng(3)
wind=np.convolve(rng.normal(0,1,n),np.ones(400)/400,'same')
out[:int(24*sr)]+=0.35*wind[:int(24*sr)]
for c0 in []:
    s0=int(c0*sr); L0=int(0.006*sr); tt0=np.arange(L0)/sr
    out[s0:s0+L0]+=0.03*np.sin(2*np.pi*4200*tt0)*np.exp(-tt0*600)
def blip(at,f,vol,dec=6,L=0.6,glide=0.0):
    s=int(at*sr); L=int(L*sr)
    if s+L>n: return
    tt=np.arange(L)/sr; out[s:s+L]+=vol*np.sin(2*np.pi*f*tt*(1+glide*tt))*np.exp(-tt*dec)
for k,(fr,H) in enumerate(RUNS):
    H=H.copy()
    for f in range(1,NF):
        a=int(round((f-1)*(STEPS-1)/(NF-1))); b=int(round(f*(STEPS-1)/(NF-1)))
        if H[b,0]>H[a,0]: blip(f/30,880,0.12,8,0.4,0.2)
        elif H[b,1]-H[b,0]>H[a,1]-H[a,0]: blip(f/30,160,0.12,8,0.4,-0.3)
for fr,f in ((8,440),(45,659),(100,784)): blip(24+fr/30,f,0.22,6); blip(24+fr/30,f*1.5,0.1,6)
out[:int(0.05*sr)]*=np.linspace(0,1,int(0.05*sr)); out[-int(1.5*sr):]*=np.linspace(1,0,int(1.5*sr))
out=out/np.abs(out).max()*0.85
pcm=(np.repeat(out[:,None],2,1)*32767).astype(np.int16)
w=wave.open("audio.wav","wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes()); w.close()
